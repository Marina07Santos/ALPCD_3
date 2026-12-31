import json
import re
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

from main import get_treino


# ---------- alínea a) lista de exercícios do site ----------

index_file = Path("index.json")


def obter_pagina(url):
    """Devolve o HTML de uma pagina."""
    time.sleep(1)
    response = requests.get(url, headers={"User-Agent": "grupo3"}, timeout=10)
    response.raise_for_status()
    return response.text


def scrape_index():
    """Devolve a lista de exercicios (slug, name, equipment)."""
    # se ja existir a cache, usa a cache
    if index_file.exists():
        with index_file.open(encoding="utf-8") as f:
            return json.load(f)

    html = obter_pagina("https://strengthlevel.com/strength-standards")
    soup = BeautifulSoup(html, "lxml")
    exercicios = []

    for titulo in soup.find_all("h3"):
        equipamento = titulo.text.strip()
        if equipamento in ["Barbell", "Bodyweight", "Dumbbell", "Machine", "Cable"]:
            lista = titulo.find_next("ul")
            for link in lista.find_all("a"):
                slug = link["href"].split("/")[-1]
                exercicios.append({"slug": slug, "name": link.text.strip(), "equipment": equipamento})

    # guardar na cache (so se encontrou exercicios)
    if exercicios:
        with index_file.open("w", encoding="utf-8") as f:
            json.dump(exercicios, f, indent=2)

    return exercicios


# ---------- alínea b) tabelas de força de um exercício ----------

cache_standards = Path("standards_cache.json")


def para_numero(texto):
    """Converte o texto de uma celula em numero ('< 1' passa a 0)."""
    if "<" in texto:
        return 0.0
    return float(re.sub(r",", "", texto))


def encontrar_tabela(soup, genero):
    """Devolve a tabela por peso corporal de um genero (Male ou Female), ou None."""
    lista = []
    caixas = soup.find_all(class_ = "section-box")
    for caixa in caixas:
        titulo = caixa.find("h2")
        if titulo is None or genero not in titulo.text:
            continue
        else:
            for tabela in caixa.find_all("table"):
                primeira = tabela.find("th").text.strip()
                if primeira.startswith(("BW", "Bodyweight")):
                    linhas = tabela.find_all("tr")
                    for linha in linhas[1:]:
                        celulas = linha.find_all("td")
                        lista.append({
                            "bodyweight_lb": para_numero(celulas[0].text),
                            "Beginner": para_numero(celulas[1].text),
                            "Novice": para_numero(celulas[2].text),
                            "Intermediate": para_numero(celulas[3].text),
                            "Advanced": para_numero(celulas[4].text),
                            "Elite": para_numero(celulas[5].text)
                        })
                    return lista
    return None


def encontrar_related(soup, slug):
    """Devolve os slugs dos exercicios relacionados."""
    lista = []
    for link in soup.find_all("a"):
        href = link.get("href", "")
        if "/strength-standards/" in href:
            info = href.split("/strength-standards/")[-1]
            if info != slug and "/" not in info and info not in lista:
                lista.append(info)
    return lista


def scrape_exercise(slug):
    """Devolve os strength standards de um exercicio, dado o seu slug."""
    cache = {}
    if cache_standards.exists():
        with cache_standards.open(encoding="utf-8") as file:
            cache = json.load(file)
    if slug in cache:
        return cache[slug]
    url = f"https://strengthlevel.com/strength-standards/{slug}/lb"
    html = obter_pagina(url)
    soup = BeautifulSoup(html, "lxml")
    titulo = soup.find("h1").text.strip()
    nome = re.sub(r" Standards.*", "", titulo)
    exercicio = {
        "name": nome,
        "slug":slug,
        "standards_male": encontrar_tabela(soup, "Male"),
        "standards_female": encontrar_tabela(soup, "Female"),
        "records": {},  # o site nao publica recordes nas paginas de exercicio
        "related": encontrar_related(soup, slug)
        }
    if exercicio["standards_male"] is not None and exercicio["standards_female"] is not None:
        cache[slug] = exercicio
        with cache_standards.open("w", encoding="utf-8") as file:
            json.dump(cache, file, ensure_ascii=False, indent=2)
    return exercicio


# ---------- alínea c) ligar os exercícios da wger aos do site ----------

# atleta de referência: homem de 180 lb que levanta o seu próprio peso
PESO_REF = 180
CARGA_REF = 180


def nivel_atleta(standards, peso_corporal, carga):
    """Devolve o nível do atleta para uma carga em lb"""
    # escolher a linha da tabela com o peso do atleta
    linha = standards[0]
    for item in standards:
        if peso_corporal >= item["bodyweight_lb"]:
            linha = item

    
    resultado = "Beginner"
    for nivel in ["Beginner", "Novice", "Intermediate", "Advanced", "Elite"]:
        if carga >= linha[nivel]:
            resultado = nivel
    return resultado


def get_palavras(name, equipment):
    """Devolve as palavras do nome de um exercício mais o equipamento."""
    nome = name.lower()
    nome = re.sub(r"[^a-z0-9]", " ", nome)        # tirar hífenes e símbolos
    nome = re.sub(r"  +", " ", nome)              # tirar espaços a mais
    nome = re.sub(r" with | on ", " ", nome)
    nome = re.sub(r"biceps curl", "curl", nome)   # sinónimos
    nome = re.sub(r"benchpress", "bench press", nome)
    nome = re.sub(r"sz bar", "ez bar", nome)      # a wger chama SZ-bar a EZ bar
   
    res = re.split(" ", nome.strip())
    for i, item in enumerate(res):
        res[i] = re.sub(r"s$", "", item)          # tirar o plural

    # juntar o equipamento, se ainda não estiver no nome
    equip = ";".join(equipment).lower()
    equip = re.sub(r"pull-up bar", "bodyweight", equip)
    equip = re.sub(r"cable machine", "cable", equip)
    equip = re.sub(r"sz-bar", "barbell", equip)   # o site poe a EZ bar em Barbell
    for palavra in ["barbell", "dumbbell", "cable", "machine", "bodyweight"]:
        if re.search(palavra, equip) and palavra not in res:
            res.append(palavra)

    # a wger não tem o equipamento "Machine": deixa a lista vazia
    if equipment == [] and not re.search("barbell|dumbbell|cable|machine|bodyweight", nome):
        res.append("machine")
    return res


def get_strengthlevel(ex, index):
    """Devolve o slug do exercício no strengthlevel, ou None se não existir."""
    palavras_ex = sorted(get_palavras(ex["name"], ex["equipment"]))

    # se as palavras forem todas iguais, é o mesmo exercício
    for item in index:
        palavras_item = sorted(get_palavras(item["name"], [item["equipment"]]))
        if palavras_ex == palavras_item:
            return item["slug"]
    return None


def get_coverage(ex, index):
    """Marca o exercicio com o coverage e, se existir no site, com o slug."""
    resultado = ex.copy()
    slug = get_strengthlevel(ex, index)
    if slug is None:
        resultado["coverage"] = False
    else:
        resultado["coverage"] = True
        resultado["strengthlevel_slug"] = slug
    return resultado


def enrich_exercise(ex, index, standards_cache):
    """Enriquece um exercicio da wger com os dados do StrengthLevel."""
    resultado = get_coverage(ex, index)

    if resultado["coverage"]:
        slug = resultado["strengthlevel_slug"]
        # ir buscar a tabela, se ainda nao estiver na cache
        if slug not in standards_cache:
            standards_cache[slug] = scrape_exercise(slug)
        resultado["standards_male"] = standards_cache[slug]["standards_male"]
        resultado["standards_female"] = standards_cache[slug]["standards_female"]
    return resultado


def get_nivel(resultado, index, peso_corporal=PESO_REF, carga=CARGA_REF):
    """Devolve o nivel do atleta de referencia, ou None se nao der para calcular."""
    if not resultado["coverage"] or resultado["standards_male"] is None:
        return None
    # peso corporal: a tabela esta em repeticoes, nao em lb
    for item in index:
        if item["slug"] == resultado["strengthlevel_slug"] and item["equipment"] == "Bodyweight":
            return None
    return nivel_atleta(resultado["standards_male"], peso_corporal, carga)


if __name__ == "__main__":
    index = scrape_index()
    standards_cache = {}
    treino = get_treino("biceps, chest, legs", "any", 3)

    for musculo in treino:
        for ex in treino[musculo]:
            resultado = enrich_exercise(ex, index, standards_cache)
            print(resultado["name"], "| coverage:", resultado["coverage"], "| nivel:", get_nivel(resultado, index))