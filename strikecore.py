from pymongo import MongoClient, errors
import certifi
import os
from dotenv import load_dotenv

load_dotenv()

url = os.environ.get("MONGO_URL")

if not url:
    raise ValueError("A variável MONGO_URL nao foi configurada")

client = MongoClient(url, tlsCAFile=certifi.where())
client.admin.command("ping")

db = client["strikecore"]

jogadores = db["jogadores"]
mapas = db["mapas"]
partidas = db["partidas"]

print("Banco conectado")


def safe_index(collection, field):
    try:
        collection.create_index(field, unique=True)
    except errors.OperationFailure:
        pass


safe_index(jogadores, "nick")
safe_index(mapas, "nome")
safe_index(partidas, "match_id")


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


mapas.update_one(
    {"nome": "Terminal"},
    {
        "$set": {
            "modo_principal": "Ranqueada"
        }
    },
    upsert=True
)

mapas.update_one(
    {"nome": "Rust"},
    {
        "$set": {
            "modo_principal": "Casual"
        }
    },
    upsert=True
)

mapas.update_one(
    {"nome": "Shipment"},
    {
        "$set": {
            "modo_principal": "Mata-Mata"
        }
    },
    upsert=True
)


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


print("\nJogadores:")
for j in jogadores.find():
    print(j)


print("\nJogadores Gold:")
for j in jogadores.find({"rank": "Gold"}):
    print(j)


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


print("\nGold acima do nivel 15:")
for j in jogadores.find(
    {
        "rank": "Gold",
        "nivel": {"$gt": 15}
    }
):
    print(j)


print("\nJogadores ordenados por nivel:")
for j in jogadores.find().sort("nivel", -1):
    print(j)


print("\nPrimeiro jogador cadastrado:")
for j in jogadores.find().limit(1):
    print(j)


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


jogadores.update_one(
    {"nick": "Sonic"},
    {
        "$set": {
            "rank": "Gold"
        }
    }
)

print("Rank do Sonic atualizado!")


mapas.delete_one({"nome": "Rust"})


print("\nKills totais por jogador:")

pipeline1 = [
    {"$unwind": "$players"},
    {
        "$group": {
            "_id": "$players.nick",
            "kills_totais": {
                "$sum": "$players.kills"
            }
        }
    },
    {
        "$sort": {
            "kills_totais": -1
        }
    }
]

for r in partidas.aggregate(pipeline1):
    print(r)


print("\nQuantidade de jogadores por rank:")

pipeline2 = [
    {
        "$group": {
            "_id": "$rank",
            "quantidade": {
                "$sum": 1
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


print("\nMapa mais jogado:")

pipeline3 = [
    {
        "$group": {
            "_id": "$mapa",
            "partidas": {
                "$sum": 1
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


print("\nJogadores:")
for j in jogadores.find():
    print(j)