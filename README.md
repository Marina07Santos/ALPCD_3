# ALPCD_3

CLI em Python desenvolvida com `typer` e `requests` para consultar exercícios da API pública **wger** (`https://wger.de/api/v2/`), classificar o esforço e gerar planos de treino. Os exercícios são guardados em cache.json quando são descarregados todos com sucesso, e a cache só é usada se os parâmetros do pedido forem os mesmos. Para forçar uma nova consulta à API, basta remover o ficheiro `cache.json`. Os pedidos HTTP à API incluem o cabeçalho `User-Agent` identificado por `grupo3`.

No TP2, o programa passa também a extrair dados do site **strengthlevel.com** (`https://strengthlevel.com/strength-standards`) por web scraping, com `beautifulsoup4` e `re`, e a ligá-los aos exercícios da wger. Os pedidos ao site usam o mesmo `User-Agent`, verificam os erros HTTP com `raise_for_status()` e fazem uma pausa de 1 segundo. O índice fica guardado em `index.json` e os standards em `standards_cache.json`; para voltar a consultar o site, basta remover esses ficheiros.



## Grupo
| Nome | Número |
|------|--------|
| Leonor Costa  | A113681 |
| Luísa Meneses | A113976 |
| Marina Santos | A114844 |



## Organização dos ficheiros
| Ficheiro | Conteúdo |
|----------|----------|
| main.py | Lógica: pedidos à API, cache, filtros, classificação e contagens |
| main2.py | TP2: scraping do strengthlevel.com e ligação aos exercícios da wger |
| fitcli.py | Interface: comandos do typer, validação dos argumentos e saída em JSON/CSV |
| requirements.txt | Bibliotecas externas (requests, typer, beautifulsoup4, lxml) |
| partes_individuais/ | Versões de cada elemento do grupo antes de juntarmos tudo no main.py (o programa não as usa) |



## Instalação
```bash
pip install -r requirements.txt
```



## Comando top
Lista os N exercícios mais recentes com nome, categoria e equipamento.

### Exemplo do top
```bash
python fitcli.py top 10
```
```json
[
  {
    "name": "Single-Arm Backpack Row",
    "category": "Back",
    "equipment": [
      "none (bodyweight exercise)"
    ]
  },
  {
    "name": "Lateral Bound to Stick",
    "category": "Legs",
    "equipment": [
      "none (bodyweight exercise)"
    ]
  },
  {
    "name": "Standing Broad Jump",
    "category": "Legs",
    "equipment": [
      "none (bodyweight exercise)"
    ]
  },
  {
    "name": "Approach Jump",
    "category": "Legs",
    "equipment": [
      "none (bodyweight exercise)"
    ]
  },
  {
    "name": "Countermovement Jump (CMJ)",
    "category": "Legs",
    "equipment": [
      "none (bodyweight exercise)"
    ]
  },
  {
    "name": "Pogo jumps",
    "category": "Calves",
    "equipment": [
      "none (bodyweight exercise)"
    ]
  },
  {
    "name": "TRX/Rings Dip",
    "category": "Chest",
    "equipment": []
  },
  {
    "name": "TRX/Rings Face Pull",
    "category": "Shoulders",
    "equipment": [
      "none (bodyweight exercise)"
    ]
  },
  {
    "name": "TRX/Rings Y Raise",
    "category": "Shoulders",
    "equipment": [
      "none (bodyweight exercise)"
    ]
  },
  {
    "name": "TRX/Rings Push-Up",
    "category": "Chest",
    "equipment": [
      "none (bodyweight exercise)"
    ]
  }
]
```



## Comando search
Procura exercícios correspondentes ao termo indicado (com suporte a correspondência parcial e múltiplas palavras).

### Exemplos do search
#### Exemplo 1
```bash
python fitcli.py search biceps 5
```
```json
[
  {
    "name": "Biceps Curls With Barbell",
    "category": "Arms",
    "equipment": [
      "Barbell"
    ]
  },
  {
    "name": "Biceps Curls With Dumbbell",
    "category": "Arms",
    "equipment": [
      "Dumbbell"
    ]
  },
  {
    "name": "Biceps Curls With SZ-bar",
    "category": "Arms",
    "equipment": [
      "SZ-Bar"
    ]
  },
  {
    "name": "Biceps Curl With Cable",
    "category": "Arms",
    "equipment": [
      "Cable machine"
    ]
  },
  {
    "name": "Chin Up",
    "category": "Back",
    "equipment": [
      "Pull-up bar"
    ]
  }
]
```


#### Exemplo 2
```bash
python fitcli.py search legs 2
```
```json
[
  {
    "name": "Seated Hip Adduction",
    "category": "Legs",
    "equipment": []
  },
  {
    "name": "Barbell Hack Squats",
    "category": "Legs",
    "equipment": [
      "Barbell"
    ]
  }
]
```


#### Exemplo 3
```bash
python fitcli.py search "abs back" 3
```
```json
[
  {
    "name": "2 Handed Kettlebell Swing",
    "category": "Abs",
    "equipment": [
      "Kettlebell"
    ]
  },
  {
    "name": "Barbell Ab Rollout",
    "category": "Abs",
    "equipment": [
      "Barbell"
    ]
  },
  {
    "name": "Abdominal Stabilization",
    "category": "Abs",
    "equipment": [
      "Gym mat"
    ]
  }
]
```


#### Exemplo 4
```bash
python fitcli.py search bicep 2
```
```json
[
  {
    "name": "Biceps Curls With Barbell",
    "category": "Arms",
    "equipment": [
      "Barbell"
    ]
  },
  {
    "name": "Biceps Curls With Dumbbell",
    "category": "Arms",
    "equipment": [
      "Dumbbell"
    ]
  }
]
```



## Comando type
Classifica um exercício pelo seu ID (compound, isolated, cardio ou other). A API não indica o tipo de esforço, por isso é inferido com expressões regulares, por esta ordem:
1. *other* – o nome indica alongamento, mobilidade ou respiração (stretch, foam roll, breathing, balance, circles, yoga)
2. *cardio* – o exercício está na categoria Cardio
3. *palavras-chave*, procuradas primeiro no nome e, se o nome não decidir, na descrição:
   - cardio: run, jog, sprint, bike, cycling, burpee, jumping jack
   - isolated: curl, extension, raise, fly, butterfly, crunch, kickback, pushdown, adduction…
   - compound: squat, deadlift, press, row, pull, lunge, dip, snatch, thruster…
4. *número de músculos* – 2 ou mais → compound; 1 → isolated; nenhum → other
O nome vem antes da descrição porque é mais fiável: num "Deficit Deadlift", a descrição fala em "hip extension", mas o exercício é composto.

### Exemplos do type
#### Exemplo 1
```bash
python fitcli.py type 999
```
```text
compound
```


#### Exemplo 2
```bash
python fitcli.py type 688
```
```text
isolated
```


#### Exemplo 3
```bash
python fitcli.py type 2761
```
```text
other
```


#### Exemplo 4
```bash
python fitcli.py type 2480
```
```text
cardio
```



## Comando equipment
Analisa as descrições dos exercícios de uma categoria e devolve a contagem ordenada de equipamentos. A contagem considera formas no plural e avalia expressões compostas antes das simples (por exemplo, "incline bench" não é contado também como "bench").

### Exemplos do equipment
#### Exemplo 1
```bash
python fitcli.py equipment chest
```
```json
[
  {
    "bench": 37
  },
  {
    "dumbbell": 25
  },
  {
    "cable": 20
  },
  {
    "machine": 12
  },
  {
    "bodyweight": 3
  },
  {
    "incline bench": 1
  },
  {
    "barbell": 1
  }
]
```


#### Exemplo 2
```bash
python fitcli.py equipment abs
```
```json
[
  {
    "dumbbell": 11
  },
  {
    "bench": 9
  },
  {
    "barbell": 7
  },
  {
    "mat": 7
  },
  {
    "cable": 6
  },
  {
    "kettlebell": 5
  },
  {
    "machine": 4
  },
  {
    "band": 4
  },
  {
    "pull-up": 4
  },
  {
    "bodyweight": 2
  }
]
```



## Comando workout
Gera um plano com até N exercícios por músculo/categoria separados por vírgula, filtrando por esforço (compound, isolated ou any), com exportação CSV opcional. Passa os músculos/categorias separados por vírgula sem espaços (ex.: biceps,back) ou entre aspas caso inclua espaços.

### Exemplos do workout
#### Exemplo 1
```bash
python fitcli.py workout biceps,back compound 5
```
```json
{
  "biceps": [
    {
      "name": "Chin Up",
      "type": "compound",
      "equipment": [
        "Pull-up bar"
      ]
    },
    {
      "name": "Hercules Pillars",
      "type": "compound",
      "equipment": [
        "Cable machine"
      ]
    },
    {
      "name": "Muscle up",
      "type": "compound",
      "equipment": [
        "Pull-up bar"
      ]
    },
    {
      "name": "Wall Slides",
      "type": "compound",
      "equipment": [
        "none (bodyweight exercise)"
      ]
    },
    {
      "name": "Pullup on fingerboard",
      "type": "compound",
      "equipment": [
        "none (bodyweight exercise)"
      ]
    }
  ],
  "back": [
    {
      "name": "Bent Over Dumbbell Rows (Single Arm)",
      "type": "compound",
      "equipment": [
        "Bench",
        "Dumbbell"
      ]
    },
    {
      "name": "Bent Over Rowing",
      "type": "compound",
      "equipment": [
        "Barbell"
      ]
    },
    {
      "name": "Bent Over Rowing Reverse",
      "type": "compound",
      "equipment": [
        "Barbell"
      ]
    },
    {
      "name": "Chin Up",
      "type": "compound",
      "equipment": [
        "Pull-up bar"
      ]
    },
    {
      "name": "Close-grip Lat Pull Down",
      "type": "compound",
      "equipment": []
    }
  ]
}
```


#### Exemplo 2
```bash
python fitcli.py workout biceps isolated 3
```
```json
{
  "biceps": [
    {
      "name": "Biceps Curls With Barbell",
      "type": "isolated",
      "equipment": [
        "Barbell"
      ]
    },
    {
      "name": "Biceps Curls With Dumbbell",
      "type": "isolated",
      "equipment": [
        "Dumbbell"
      ]
    },
    {
      "name": "Biceps Curls With SZ-bar",
      "type": "isolated",
      "equipment": [
        "SZ-Bar"
      ]
    }
  ]
}
```


#### Exemplo 3
```bash
python fitcli.py workout abs,legs any 3
```
```json
{
  "abs": [
    {
      "name": "2 Handed Kettlebell Swing",
      "type": "compound",
      "equipment": [
        "Kettlebell"
      ]
    },
    {
      "name": "Barbell Ab Rollout",
      "type": "isolated",
      "equipment": [
        "Barbell"
      ]
    },
    {
      "name": "Abdominal Stabilization",
      "type": "compound",
      "equipment": [
        "Gym mat"
      ]
    }
  ],
  "legs": [
    {
      "name": "Seated Hip Adduction",
      "type": "isolated",
      "equipment": []
    },
    {
      "name": "Barbell Hack Squats",
      "type": "compound",
      "equipment": [
        "Barbell"
      ]
    },
    {
      "name": "Barbell Lunges Standing",
      "type": "compound",
      "equipment": [
        "Barbell"
      ]
    }
  ]
}
```


#### Exemplo 4
```bash
python fitcli.py workout bicep,xpto any 2
```
```text
Sem exercicios para: xpto
```
```json
{
  "bicep": [
    {
      "name": "Biceps Curls With Barbell",
      "type": "isolated",
      "equipment": [
        "Barbell"
      ]
    },
    {
      "name": "Biceps Curls With Dumbbell",
      "type": "isolated",
      "equipment": [
        "Dumbbell"
      ]
    }
  ],
  "xpto": []
}
```


#### Exemplo 5
```bash
python fitcli.py workout chest,shoulders isolated 3 --csv treino.csv
```
```text
Ficheiro exportado: treino.csv (6 registos)
```



## Comando sl-index
Lista os exercícios disponíveis no strengthlevel.com, com o slug, o nome e o equipamento (Barbell, Bodyweight, Dumbbell, Machine ou Cable). São 64 exercícios no total.

### Exemplo do sl-index
```bash
python fitcli.py sl-index
```
Resultado (só os dois primeiros exercícios):
```json
[
  {
    "slug": "bench-press",
    "name": "Bench Press",
    "equipment": "Barbell"
  },
  {
    "slug": "squat",
    "name": "Squat",
    "equipment": "Barbell"
  }
]
```



## Comando sl-exercise
Mostra os strength standards de um exercício, dado o seu slug: as tabelas masculina e feminina, com a carga em libras de cada nível (Beginner, Novice, Intermediate, Advanced e Elite) por peso corporal, e os exercícios relacionados. O campo `records` fica vazio porque o site não publica recordes nas páginas de exercício. Nos exercícios de peso corporal (por exemplo, pull-ups), os valores são repetições e não libras.

### Exemplos do sl-exercise
#### Exemplo 1
```bash
python fitcli.py sl-exercise bench-press
```
Resultado (só a primeira linha de cada tabela e os três primeiros relacionados):
```json
{
  "name": "Bench Press",
  "slug": "bench-press",
  "standards_male": [
    {
      "bodyweight_lb": 110.0,
      "Beginner": 60.0,
      "Novice": 90.0,
      "Intermediate": 128.0,
      "Advanced": 172.0,
      "Elite": 221.0
    }
  ],
  "standards_female": [
    {
      "bodyweight_lb": 90.0,
      "Beginner": 23.0,
      "Novice": 44.0,
      "Intermediate": 73.0,
      "Advanced": 110.0,
      "Elite": 152.0
    }
  ],
  "records": {},
  "related": [
    "squat",
    "deadlift",
    "shoulder-press"
  ]
}
```


#### Exemplo 2
```bash
python fitcli.py sl-exercise nao-existe
```
```text
O exercicio nao existe: nao-existe
```



## Treino enriquecido (main2.py)
Gera um treino com a API wger e junta a cada exercício os dados do strengthlevel.com, com a função `enrich_exercise`. O exercício correspondente é encontrado por esta ordem:
1. *limpeza do nome* – minúsculas, sem símbolos nem plurais, e com sinónimos uniformizados (por exemplo, "Biceps Curls With Barbell" passa a "curl barbell")
2. *equipamento* – é acrescentado às palavras do nome, se ainda não estiver lá
3. *comparação* – só são o mesmo exercício se todas as palavras coincidirem

O campo `coverage` fica `True` se o exercício existir no strengthlevel.com e `False` se não existir. Para cada exercício é apresentado o nível de um atleta de referência: um homem de 180 lb que levanta 180 lb (constantes `PESO_REF` e `CARGA_REF`). O nível é `None` quando não há correspondência ou quando o exercício é de peso corporal.

### Exemplo do treino enriquecido
```bash
python main2.py
```
```text
Biceps Curls With Barbell | coverage: True | nivel: Elite
Biceps Curls With Dumbbell | coverage: True | nivel: Elite
Biceps Curls With SZ-bar | coverage: True | nivel: Elite
Bear Walk 2 | coverage: False | nivel: None
Bench Press | coverage: True | nivel: Novice
Benchpress Dumbbells | coverage: True | nivel: Elite
Seated Hip Adduction | coverage: False | nivel: None
Barbell Hack Squats | coverage: False | nivel: None
Barbell Lunges Standing | coverage: False | nivel: None
```