# ===========================
# STRIKECORE - Análise de Jogos
# ===========================

# Importa bibliotecas necessárias
from pymongo import MongoClient, errors
import certifi
import os
from dotenv import load_dotenv

# Carrega arquivo .env com configurações
load_dotenv()

# Pega a URL do banco de dados
url = os.environ.get("MONGO_URL")

# Valida se a URL foi configurada
if not url:
    raise ValueError("A variável MONGO_URL nao foi configurada")

# Conecta no MongoDB
client = MongoClient(url, tlsCAFile=certifi.where())
client.admin.command("ping")

# Seleciona o banco de dados
db = client["strikecore"]

# Seleciona as coleções
jogadores = db["jogadores"]
mapas = db["mapas"]
partidas = db["partidas"]

print("Banco conectado")


# Função para criar índices únicos sem dar erro se já existir
def safe_index(collection, field):
    try:
        collection.create_index(field, unique=True)
    except errors.OperationFailure:
        pass


# Cria índices nas coleções
safe_index(jogadores, "nick")
safe_index(mapas, "nome")
safe_index(partidas, "match_id")


# ===========================
# Insere dados de jogadores
# ===========================

# Jogador Sonic
jogadores.update_one(
    {"nick": "Sonic"},
    {
        "$set": {
            "rank": "Silver",
            "pais": "Brasil",
            "nivel": 20
        }
    },
    upsert=True
)

# Jogador Knucles
jogadores.update_one(
    {"nick": "Knucles"},
    {
        "$set": {
            "rank": "Gold",
            "pais": "Brasil",
            "nivel": 28
        }
    },
    upsert=True
)


# ===========================
# Insere dados de mapas
# ===========================

mapas.update_one(
    {"nome": "Terminal"},
    {"$set": {"modo_principal": "Ranqueada"}},
    upsert=True
)

mapas.update_one(
    {"nome": "Rust"},
    {"$set": {"modo_principal": "Casual"}},
    upsert=True
)

mapas.update_one(
    {"nome": "Shipment"},
    {"$set": {"modo_principal": "Mata-Mata"}},
    upsert=True
)


# ===========================
# Insere dados de partidas
# ===========================

# Partida 1: Terminal - Ranqueada
partidas.update_one(
    {"match_id": "20260525_TERMINAL_001"},
    {
        "$set": {
            "mapa": "Terminal",
            "data": "2026-05-25",
            "modo": "Ranqueada",
            "resultado": "Vitoria",
            "qtd_jogadores": 20,
            "times": {
                "equipe_alpha": 10,
                "equipe_bravo": 10
            },
            "players": [
                {
                    "nick": "Knucles",
                    "kills": 22,
                    "deaths": 11,
                    "mvp": 3
                },
                {
                    "nick": "Sonic",
                    "kills": 15,
                    "deaths": 14,
                    "mvp": 1
                }
            ]
        }
    },
    upsert=True
)

# Partida 2: Rust - Casual
partidas.update_one(
    {"match_id": "20260526_RUST_001"},
    {
        "$set": {
            "mapa": "Rust",
            "data": "2026-05-26",
            "modo": "Casual",
            "resultado": "Derrota",
            "qtd_jogadores": 20,
            "times": {
                "equipe_alpha": 10,
                "equipe_bravo": 10
            },
            "players": [
                {
                    "nick": "Knucles",
                    "kills": 14,
                    "deaths": 16,
                    "mvp": 1
                },
                {
                    "nick": "Sonic",
                    "kills": 18,
                    "deaths": 12,
                    "mvp": 2
                }
            ]
        }
    },
    upsert=True
)

# Partida 3: Shipment - Mata-Mata
partidas.update_one(
    {"match_id": "20260527_SHIPMENT_001"},
    {
        "$set": {
            "mapa": "Shipment",
            "data": "2026-05-27",
            "modo": "Mata-Mata",
            "resultado": "Vitoria",
            "qtd_jogadores": 20,
            "times": {
                "equipe_terroristas": 10,
                "equipe_contraTerrorista": 10
            },
            "players": [
                {
                    "nick": "Knucles",
                    "kills": 25,
                    "deaths": 20,
                    "mvp": 2
                },
                {
                    "nick": "Sonic",
                    "kills": 32,
                    "deaths": 18,
                    "mvp": 4
                }
            ]
        }
    },
    upsert=True
)

print("Dados criados/atualizados sem duplicacao")


# ===========================
# Consultas e análises
# ===========================

# Lista todos os jogadores
print("\nJogadores:")
for j in jogadores.find():
    print(j)


# Mostra só jogadores Gold
print("\nJogadores Gold:")
for j in jogadores.find({"rank": "Gold"}):
    print(j)


# Mostra só nick e rank
print("\nNick e Rank:")
for j in jogadores.find(
    {},
    {
        "_id": 0,
        "nick": 1,
        "rank": 1
    }
):
    print(j)


# Jogadores Gold com nível acima de 15
print("\nGold acima do nivel 15:")
for j in jogadores.find(
    {
        "rank": "Gold",
        "nivel": {"$gt": 15}
    }
):
    print(j)


# Ordena jogadores por nível (maior para menor)
print("\nJogadores ordenados por nivel:")
for j in jogadores.find().sort("nivel", -1):
    print(j)


# Pega só o primeiro jogador
print("\nPrimeiro jogador cadastrado:")
for j in jogadores.find().limit(1):
    print(j)


# ===========================
# Atualiza dados
# ===========================

# Aumenta 1 kill do Sonic na partida de Shipment
partidas.update_one(
    {
        "match_id": "20260527_SHIPMENT_001",
        "players.nick": "Sonic"
    },
    {
        "$inc": {
            "players.$.kills": 1
        }
    }
)

print("\nKills do Sonic atualizadas!")


# Muda o rank do Sonic para Gold
jogadores.update_one(
    {"nick": "Sonic"},
    {
        "$set": {
            "rank": "Gold"
        }
    }
)

print("Rank do Sonic atualizado!")


# Remove o mapa Rust
mapas.delete_one({"nome": "Rust"})


# ===========================
# Relatórios (Agregações)
# ===========================

# Kills totais por jogador
print("\nKills totais por jogador:")

pipeline1 = [
    {"$unwind": "$players"},  # Separa cada jogador em uma linha
    {
        "$group": {
            "_id": "$players.nick",  # Agrupa por nick
            "kills_totais": {
                "$sum": "$players.kills"  # Soma os kills
            }
        }
    },
    {
        "$sort": {
            "kills_totais": -1  # Ordena de maior para menor
        }
    }
]

for r in partidas.aggregate(pipeline1):
    print(r)


# Quantos jogadores tem cada rank
print("\nQuantidade de jogadores por rank:")

pipeline2 = [
    {
        "$group": {
            "_id": "$rank",
            "quantidade": {
                "$sum": 1  # Conta quantos tem
            }
        }
    },
    {
        "$sort": {
            "quantidade": -1
        }
    }
]

for r in jogadores.aggregate(pipeline2):
    print(r)


# Qual mapa foi mais jogado
print("\nMapa mais jogado:")

pipeline3 = [
    {
        "$group": {
            "_id": "$mapa",
            "partidas": {
                "$sum": 1  # Conta partidas por mapa
            }
        }
    },
    {
        "$sort": {
            "partidas": -1
        }
    }
]

for r in partidas.aggregate(pipeline3):
    print(r)


# Desempenho de cada jogador por tipo de jogo
print("\nDesempenho por jogador e modo:")

pipeline4 = [
    {"$unwind": "$players"},
    {
        "$group": {
            "_id": {
                "jogador": "$players.nick",
                "modo": "$modo"
            },
            "kills_totais": {
                "$sum": "$players.kills"
            },
            "mortes_totais": {
                "$sum": "$players.deaths"
            },
            "mvps_totais": {
                "$sum": "$players.mvp"
            },
            "partidas_jogadas": {
                "$sum": 1
            }
        }
    },
    {
        "$sort": {
            "_id.jogador": 1,
            "kills_totais": -1
        }
    }
]

for r in partidas.aggregate(pipeline4):
    print(r)


# Exibe todos os jogadores novamente
print("\nJogadores:")
for j in jogadores.find():
    print(j)