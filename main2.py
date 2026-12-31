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
    if "<" in texto:
        return 0.0
    return float(re.sub(r",", "", texto))


def encontrar_tabela(soup, genero):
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
    lista = []
    for link in soup.find_all("a"):
        href = link.get("href", "")
        if "/strength-standards/" in href:
            info = re.sub(r"/strength-standards/", "", href)
            if info != slug and "/" not in info and info not in lista:
                lista.append(info)
    return lista


def scrape_exercise(slug):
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
        "records": {},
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

    res = re.split(" ", nome.strip())
    for i, item in enumerate(res):
        res[i] = re.sub(r"s$", "", item)          # tirar o plural

    # juntar o equipamento, se ainda não estiver no nome
    equip = ";".join(equipment).lower()
    equip = re.sub(r"pull-up bar", "bodyweight", equip)
    equip = re.sub(r"cable machine", "cable", equip)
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


if __name__ == "__main__":
    index = scrape_index()
    standards_cache = {}