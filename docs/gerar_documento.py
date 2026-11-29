"""Gera o documento de entrega (.docx) do trabalho da Baozi Store.

Uso:
    python gerar_documento.py "Guilherme" "1234567" "https://github.com/usuario/baozi-store"
"""

import os
import sys
from datetime import date

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

NOME_ALUNO = sys.argv[1] if len(sys.argv) > 1 else "NOME DO ALUNO"
RU = sys.argv[2] if len(sys.argv) > 2 else "000000"
LINK_REPO = sys.argv[3] if len(sys.argv) > 3 else "https://github.com/SEU-USUARIO/baozi-store"

# A professora pede o cliente no formato PrimeiroNome + RU (ex.: Luciane123456)
PRIMEIRO_NOME = NOME_ALUNO.split()[0].capitalize()
NOME_CLIENTE = f"{PRIMEIRO_NOME}{RU}"
PRODUTO = "Baozi de Porco"
PRECO = "R$ 8,50"
QUANTIDADE = 6
DATA_CADASTRO = "29/11/2026"

AQUI = os.path.dirname(os.path.abspath(__file__))
DIAGRAMA = os.path.join(AQUI, "diagrama-caso-de-uso.png")
SAIDA = os.path.join(AQUI, "Trabalho-Desenvolvimento-Web-Back-End.docx")

AZUL = RGBColor(0x1F, 0x4E, 0x79)
CINZA = RGBColor(0x60, 0x60, 0x60)

doc = Document()

# ------------------------------------------------------------------ estilos
normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(11)

for secao in doc.sections:
    secao.top_margin = Cm(2.5)
    secao.bottom_margin = Cm(2.5)
    secao.left_margin = Cm(3)
    secao.right_margin = Cm(2)


def paragrafo(texto="", tamanho=11, negrito=False, alinhamento=None, cor=None, espaco_depois=6):
    p = doc.add_paragraph()
    run = p.add_run(texto)
    run.font.size = Pt(tamanho)
    run.bold = negrito
    if cor is not None:
        run.font.color.rgb = cor
    if alinhamento is not None:
        p.alignment = alinhamento
    p.paragraph_format.space_after = Pt(espaco_depois)
    return p


def titulo_secao(numero, texto):
    p = doc.add_paragraph()
    run = p.add_run(f"{numero}. {texto}")
    run.bold = True
    run.font.size = Pt(14)
    run.font.color.rgb = AZUL
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after = Pt(8)
    return p


def subtitulo(texto):
    p = doc.add_paragraph()
    run = p.add_run(texto)
    run.bold = True
    run.font.size = Pt(12)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    return p


def tabela(cabecalho, linhas, larguras=None):
    t = doc.add_table(rows=1, cols=len(cabecalho))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, titulo in enumerate(cabecalho):
        celula = t.rows[0].cells[i]
        celula.text = ""
        run = celula.paragraphs[0].add_run(titulo)
        run.bold = True
        run.font.size = Pt(10)
    for linha in linhas:
        celulas = t.add_row().cells
        for i, valor in enumerate(linha):
            celulas[i].text = ""
            run = celulas[i].paragraphs[0].add_run(str(valor))
            run.font.size = Pt(10)
    if larguras:
        for linha in t.rows:
            for i, largura in enumerate(larguras):
                linha.cells[i].width = Cm(largura)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t


# ------------------------------------------------------------------ capa
for _ in range(5):
    doc.add_paragraph()

paragrafo("CENTRO UNIVERSITÁRIO INTERNACIONAL UNINTER", 13, True, WD_ALIGN_PARAGRAPH.CENTER)
paragrafo("Desenvolvimento Web Back-End", 12, False, WD_ALIGN_PARAGRAPH.CENTER)

for _ in range(3):
    doc.add_paragraph()

paragrafo("TRABALHO PRÁTICO", 20, True, WD_ALIGN_PARAGRAPH.CENTER, AZUL, 2)
paragrafo("API REST - Baozi Store", 16, True, WD_ALIGN_PARAGRAPH.CENTER, AZUL)

for _ in range(4):
    doc.add_paragraph()

paragrafo(f"Aluno: {NOME_ALUNO}", 12, False, WD_ALIGN_PARAGRAPH.CENTER)
paragrafo(f"RU: {RU}", 12, False, WD_ALIGN_PARAGRAPH.CENTER)
paragrafo("Professora: Luciane Kanashiro, Me.", 12, False, WD_ALIGN_PARAGRAPH.CENTER)

for _ in range(5):
    doc.add_paragraph()

paragrafo(date.today().strftime("%d/%m/%Y"), 11, False, WD_ALIGN_PARAGRAPH.CENTER, CINZA)
doc.add_page_break()

# ------------------------------------------------------------------ 1
titulo_secao(1, "Descrição da situação fictícia")

paragrafo(
    "A Baozi Store é uma pequena loja que vende pão chinês. Para melhorar a "
    "organização do negócio, foi criado um sistema simples para controlar "
    "clientes, produtos e pedidos."
)
paragrafo(
    f"Um cliente chamado {NOME_CLIENTE} realizou seu cadastro no sistema em "
    f"{DATA_CADASTRO}. O produto vendido pela loja chama-se {PRODUTO} e é "
    f"vendido por unidade, ao preço de {PRECO}."
)
paragrafo(
    f"Em um determinado momento, o cliente realizou um pedido de {QUANTIDADE} "
    f"unidades do produto. O sistema registra o cliente, o produto comprado e a "
    f"quantidade solicitada, facilitando o controle da loja."
)

subtitulo("Dados utilizados nos testes")
tabela(
    ["Informação", "Valor"],
    [
        ("Nome do cliente", NOME_CLIENTE),
        ("Cliente desde", "2026-11-29"),
        ("Produto", PRODUTO),
        ("Preço unitário", PRECO),
        ("Produto em estoque", "true"),
        ("Quantidade do pedido", QUANTIDADE),
    ],
    larguras=[6, 9],
)

# ------------------------------------------------------------------ 2
doc.add_page_break()
titulo_secao(2, "Diagrama de Caso de Uso")

paragrafo(
    "O diagrama abaixo representa, em notação UML, as funcionalidades "
    "implementadas na API REST. O ator principal é o Usuário da API, que "
    "interage com o sistema por meio de requisições HTTP e executa as operações "
    "de CRUD sobre as entidades Cliente, Produto e Pedido."
)

if os.path.exists(DIAGRAMA):
    doc.add_picture(DIAGRAMA, width=Cm(14))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
else:
    paragrafo("[diagrama-caso-de-uso.png nao encontrado]", 11, True)

paragrafo("Figura 1 - Diagrama de Caso de Uso da API REST da Baozi Store",
          9, False, WD_ALIGN_PARAGRAPH.CENTER, CINZA)

# ------------------------------------------------------------------ 3
doc.add_page_break()
titulo_secao(3, "Especificação da API desenvolvida")

subtitulo("3.1 Tecnologias utilizadas")
tabela(
    ["Item", "Tecnologia"],
    [
        ("Linguagem", "Java 21"),
        ("Framework", "Spring Boot 3.4.1"),
        ("Camada web", "Spring Web (padrão MVC do Spring)"),
        ("Persistência", "Spring Data JPA / Hibernate"),
        ("Banco de dados", "H2 (banco relacional em arquivo)"),
        ("Formato de dados", "JSON"),
        ("Gerenciador de build", "Maven"),
        ("Testes de API", "Postman"),
    ],
    larguras=[5, 10],
)

subtitulo("3.2 Arquitetura do projeto")
paragrafo(
    "O projeto segue o padrão MVC do Spring, com a separação mínima exigida em "
    "pacotes:"
)
tabela(
    ["Pacote", "Responsabilidade"],
    [
        ("com.baozistore.model", "Entidades JPA mapeadas para as tabelas do banco relacional."),
        ("com.baozistore.repository", "Interfaces que estendem JpaRepository e fornecem o acesso a dados."),
        ("com.baozistore.controller", "Controladores REST que recebem as requisições HTTP e devolvem JSON."),
    ],
    larguras=[5.5, 9.5],
)

subtitulo("3.3 Entidades criadas e seus campos")

paragrafo("Entidade Cliente", 11, True, espaco_depois=2)
tabela(
    ["Campo", "Tipo Java", "Descrição"],
    [
        ("id", "Long", "Chave primária, gerada automaticamente."),
        ("nome", "String", "Nome do cliente."),
        ("clienteDesde", "LocalDate", "Data de cadastro, no formato yyyy-MM-dd."),
    ],
    larguras=[3.5, 3, 8.5],
)

paragrafo("Entidade Produto", 11, True, espaco_depois=2)
tabela(
    ["Campo", "Tipo Java", "Descrição"],
    [
        ("id", "Long", "Chave primária, gerada automaticamente."),
        ("nome", "String", "Nome do produto."),
        ("preco", "BigDecimal", "Preço unitário do produto."),
        ("estoque", "Boolean", "Indica se o produto está disponível."),
    ],
    larguras=[3.5, 3, 8.5],
)

paragrafo("Entidade Pedido", 11, True, espaco_depois=2)
tabela(
    ["Campo", "Tipo Java", "Descrição"],
    [
        ("id", "Long", "Chave primária, gerada automaticamente."),
        ("clienteId", "Long", "Identificador do cliente que realizou a compra."),
        ("produtoId", "Long", "Identificador do produto comprado."),
        ("quantidade", "Integer", "Quantidade de unidades compradas."),
    ],
    larguras=[3.5, 3, 8.5],
)

subtitulo("3.4 Endpoints implementados")
paragrafo("URL base da aplicação: http://localhost:8080", 11, False, espaco_depois=6)

tabela(
    ["Método", "Rota", "Descrição", "Retorno"],
    [
        ("POST", "/clientes", "Cadastra um cliente", "201 Created"),
        ("GET", "/clientes", "Lista todos os clientes", "200 OK"),
        ("GET", "/clientes/{id}", "Consulta um cliente por ID", "200 OK / 404"),
        ("PUT", "/clientes/{id}", "Atualiza um cliente", "200 OK / 404"),
        ("DELETE", "/clientes/{id}", "Remove um cliente", "204 / 404"),
        ("POST", "/produtos", "Cadastra um produto", "201 Created"),
        ("GET", "/produtos", "Lista todos os produtos", "200 OK"),
        ("GET", "/produtos/{id}", "Consulta um produto por ID", "200 OK / 404"),
        ("PUT", "/produtos/{id}", "Atualiza um produto", "200 OK / 404"),
        ("DELETE", "/produtos/{id}", "Remove um produto", "204 / 404"),
        ("POST", "/pedidos", "Registra um pedido", "201 Created"),
        ("GET", "/pedidos", "Lista todos os pedidos", "200 OK"),
        ("GET", "/pedidos/{id}", "Consulta um pedido por ID", "200 OK / 404"),
        ("PUT", "/pedidos/{id}", "Atualiza um pedido", "200 OK / 404"),
        ("DELETE", "/pedidos/{id}", "Remove um pedido", "204 / 404"),
    ],
    larguras=[2, 3.6, 6.4, 3],
)

paragrafo(
    "A criação de um pedido valida se o cliente e o produto informados existem "
    "e se a quantidade é maior que zero. Quando a regra não é atendida, a API "
    "responde com 400 Bad Request e uma mensagem explicando o motivo.",
    espaco_depois=6,
)

subtitulo("3.5 Exemplos de corpo das requisições")
paragrafo("POST /clientes", 10, True, espaco_depois=2)
exemplo = doc.add_paragraph()
exemplo_run = exemplo.add_run(
    '{\n  "nome": "' + NOME_CLIENTE + '",\n  "clienteDesde": "2026-11-29"\n}'
)
exemplo_run.font.name = "Consolas"
exemplo_run.font.size = Pt(10)

paragrafo("POST /produtos", 10, True, espaco_depois=2)
exemplo = doc.add_paragraph()
exemplo_run = exemplo.add_run(
    '{\n  "nome": "' + PRODUTO + '",\n  "preco": 8.50,\n  "estoque": true\n}'
)
exemplo_run.font.name = "Consolas"
exemplo_run.font.size = Pt(10)

paragrafo("POST /pedidos", 10, True, espaco_depois=2)
exemplo = doc.add_paragraph()
exemplo_run = exemplo.add_run(
    '{\n  "clienteId": 1,\n  "produtoId": 1,\n  "quantidade": ' + str(QUANTIDADE) + '\n}'
)
exemplo_run.font.name = "Consolas"
exemplo_run.font.size = Pt(10)

# ------------------------------------------------------------------ 4
doc.add_page_break()
titulo_secao(4, "Prints do Postman")

paragrafo(
    "As capturas de tela a seguir comprovam o funcionamento da API. Os dados "
    f"exibidos são os mesmos descritos na situação fictícia, com o cliente "
    f"{NOME_CLIENTE} e o produto {PRODUTO}."
)

prints = [
    ("4.1", "POST /clientes - cadastro do cliente " + NOME_CLIENTE),
    ("4.2", "POST /produtos - cadastro do produto " + PRODUTO),
    ("4.3", "POST /pedidos - registro do pedido de " + str(QUANTIDADE) + " unidades"),
    ("4.4", "GET /clientes - listagem geral de clientes"),
    ("4.5", "GET /produtos - listagem geral de produtos"),
    ("4.6", "GET /pedidos - listagem geral de pedidos"),
    ("4.7", "GET /clientes/1 - consulta de cliente por ID"),
    ("4.8", "GET /produtos/1 - consulta de produto por ID"),
    ("4.9", "GET /pedidos/1 - consulta de pedido por ID"),
    ("4.10", "DELETE /clientes/{id} - exclusão de registro"),
]

for numero, descricao in prints:
    subtitulo(f"{numero} {descricao}")
    marcador = doc.add_paragraph()
    marcador_run = marcador.add_run(
        "[ INSIRA AQUI O PRINT DO POSTMAN ]"
    )
    marcador_run.bold = True
    marcador_run.font.size = Pt(11)
    marcador_run.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)
    marcador.alignment = WD_ALIGN_PARAGRAPH.CENTER
    marcador.paragraph_format.space_after = Pt(14)

# ------------------------------------------------------------------ 5
doc.add_page_break()
titulo_secao(5, "Link do repositório")

paragrafo("O código-fonte completo do projeto está disponível em:")
link = doc.add_paragraph()
link_run = link.add_run(LINK_REPO)
link_run.bold = True
link_run.font.size = Pt(12)
link_run.font.color.rgb = AZUL

paragrafo(
    "O repositório contém o projeto Maven completo, com os pacotes model, "
    "repository e controller, o arquivo de configuração do banco de dados, a "
    "coleção do Postman utilizada nos testes e o diagrama de caso de uso.",
    espaco_depois=6,
)

subtitulo("Como executar o projeto")
passos = doc.add_paragraph()
passos_run = passos.add_run(
    "mvn clean package\n"
    "java -jar target/baozi-store-1.0.0.jar"
)
passos_run.font.name = "Consolas"
passos_run.font.size = Pt(10)

paragrafo(
    "A aplicação sobe em http://localhost:8080 e cria automaticamente as "
    "tabelas no banco H2 na primeira execução."
)

doc.save(SAIDA)
print("Documento gerado em:", SAIDA)
