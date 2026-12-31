import re

from main import get_treino
from sl_index import scrape_index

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

    # exemplos do enunciado
    print(get_strengthlevel({"name": "Barbell Biceps Curl", "equipment": ["Barbell"]}, index))
    print(get_strengthlevel({"name": "Cable Fly", "equipment": ["Cable"]}, index))

    standards = [{"bodyweight_lb": 110.0, "Beginner": 60.0, "Novice": 90.0,
                  "Intermediate": 128.0, "Advanced": 172.0, "Elite": 221.0}]
    print(nivel_atleta(standards, 110, 150))

    # treino da API wger (TP1)
    treino = get_treino("biceps, chest, legs", "any", 3)
    for musculo in treino:
        for ex in treino[musculo]:
            print(ex["name"], "->", get_strengthlevel(ex, index))
