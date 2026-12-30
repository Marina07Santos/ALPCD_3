import re
from bs4 import BeautifulSoup
from sl_index import obter_pagina
import json
from pathlib import Path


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