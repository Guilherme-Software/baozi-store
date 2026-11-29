"""Preenche o nome do cliente na colecao do Postman e acrescenta, antes de cada
DELETE, uma requisicao que cria o registro de id 2 a ser excluido no print."""

import json
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
ARQUIVO = os.path.join(AQUI, "baozi-store.postman_collection.json")
NOME_CLIENTE = "Guilherme5251108"

with open(ARQUIVO, encoding="utf-8") as f:
    colecao = json.load(f)

bruto = json.dumps(colecao, ensure_ascii=False)
bruto = bruto.replace("NOME_RU_PLACEHOLDER", NOME_CLIENTE)
colecao = json.loads(bruto)


def requisicao(nome, metodo, rota, corpo=None):
    req = {
        "method": metodo,
        "header": [],
        "url": {
            "raw": "{{baseUrl}}/" + rota,
            "host": ["{{baseUrl}}"],
            "path": rota.split("/"),
        },
    }
    if corpo is not None:
        req["header"] = [{"key": "Content-Type", "value": "application/json"}]
        req["body"] = {
            "mode": "raw",
            "raw": json.dumps(corpo, indent=2, ensure_ascii=False),
            "options": {"raw": {"language": "json"}},
        }
    return {"name": nome, "request": req}


extras = {
    "1. Cliente": requisicao(
        "POST - Criar segundo cliente (para o DELETE)",
        "POST",
        "clientes",
        {"nome": "Cliente Temporario", "clienteDesde": "2026-11-29"},
    ),
    "2. Produto": requisicao(
        "POST - Criar segundo produto (para o DELETE)",
        "POST",
        "produtos",
        {"nome": "Baozi Temporario", "preco": 5.00, "estoque": False},
    ),
    "3. Pedido": requisicao(
        "POST - Criar segundo pedido (para o DELETE)",
        "POST",
        "pedidos",
        {"clienteId": 1, "produtoId": 1, "quantidade": 2},
    ),
}

for grupo in colecao["item"]:
    extra = extras.get(grupo["name"])
    if extra is None:
        continue
    indice = next(
        (i for i, req in enumerate(grupo["item"]) if req["name"].startswith("DELETE")),
        len(grupo["item"]),
    )
    grupo["item"].insert(indice, extra)

with open(ARQUIVO, "w", encoding="utf-8") as f:
    json.dump(colecao, f, indent=2, ensure_ascii=False)
    f.write("\n")

print("Colecao atualizada.")
for grupo in colecao["item"]:
    print(" ", grupo["name"])
    for req in grupo["item"]:
        print("    -", req["name"])
