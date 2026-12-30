import json
import os
import time

import requests
from bs4 import BeautifulSoup


def obter_pagina(url):
    """Devolve o HTML de uma pagina."""
    time.sleep(1)
    response = requests.get(url, headers={"User-Agent": "grupo3"}, timeout=10)
    response.raise_for_status()
    return response.text


def scrape_index():
    """Devolve a lista de exercicios (slug, name, equipment)."""
    # se ja existir a cache, usa a cache
    if os.path.exists("index.json"):
        with open("index.json", encoding="utf-8") as f:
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
        with open("index.json", "w", encoding="utf-8") as f:
            json.dump(exercicios, f, indent=2)

    return exercicios