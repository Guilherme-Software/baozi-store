"""Monta o PDF de entrega do trabalho da Baozi Store.

Os prints do Postman sao lidos da pasta docs/prints. Cada print que ainda nao
existir aparece como uma moldura vazia, e basta salvar a imagem com o nome
esperado e rodar este script de novo para o PDF sair completo.

Uso:
    python gerar_pdf.py
    python gerar_pdf.py "https://github.com/usuario/baozi-store"
"""

import os
import sys
from datetime import date

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    PageBreak,
    PageTemplate,
    KeepTogether,
    Paragraph,
    Preformatted,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.lib.utils import ImageReader
from reportlab.platypus.tableofcontents import TableOfContents

# ------------------------------------------------------------------ dados
NOME_ALUNO = "GUILHERME DOS SANTOS LIMA"
RU = "5251108"
NOME_CLIENTE = "Guilherme5251108"
PRODUTO = "Baozi de Porco"
PRECO = "R$ 8,50"
QUANTIDADE = 6
DATA_CADASTRO = "29/11/2026"
LINK_REPO = sys.argv[1] if len(sys.argv) > 1 else "https://github.com/Guilherme-Software/baozi-store"

AQUI = os.path.dirname(os.path.abspath(__file__))
DIAGRAMA = os.path.join(AQUI, "diagrama-caso-de-uso.png")
PASTA_PRINTS = os.path.join(AQUI, "prints")
SAIDA = os.path.join(AQUI, "Trabalho-Desenvolvimento-Web-Back-End.pdf")

AZUL = colors.HexColor("#1F4E79")
CINZA = colors.HexColor("#606060")
CINZA_CLARO = colors.HexColor("#D9D9D9")
VERMELHO = colors.HexColor("#C00000")

LARGURA_UTIL = A4[0] - 3 * cm - 2 * cm

# ------------------------------------------------------------------ estilos
base = getSampleStyleSheet()

est_corpo = ParagraphStyle(
    "corpo", parent=base["Normal"], fontName="Helvetica", fontSize=11,
    leading=16, alignment=TA_JUSTIFY, spaceAfter=8,
)
est_centro = ParagraphStyle("centro", parent=est_corpo, alignment=TA_CENTER)
est_capa_inst = ParagraphStyle(
    "capaInst", parent=est_centro, fontName="Helvetica-Bold", fontSize=13, leading=18,
)
est_capa_sub = ParagraphStyle("capaSub", parent=est_centro, fontSize=12, leading=17)
est_capa_titulo = ParagraphStyle(
    "capaTitulo", parent=est_centro, fontName="Helvetica-Bold", fontSize=24,
    leading=30, textColor=AZUL, spaceAfter=4,
)
est_capa_titulo2 = ParagraphStyle(
    "capaTitulo2", parent=est_centro, fontName="Helvetica-Bold", fontSize=16,
    leading=22, textColor=AZUL,
)
est_secao = ParagraphStyle(
    "secao", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=15,
    leading=20, textColor=AZUL, spaceBefore=14, spaceAfter=10,
)
est_sub = ParagraphStyle(
    "sub", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=12,
    leading=17, spaceBefore=12, spaceAfter=5,
)
est_legenda = ParagraphStyle(
    "legenda", parent=est_centro, fontSize=9, leading=12, textColor=CINZA, spaceBefore=4,
)
est_celula = ParagraphStyle(
    "celula", parent=base["Normal"], fontName="Helvetica", fontSize=9.5, leading=13,
)
est_celula_neg = ParagraphStyle("celulaNeg", parent=est_celula, fontName="Helvetica-Bold")
est_codigo = ParagraphStyle(
    "codigo", parent=base["Code"], fontName="Courier", fontSize=9.5, leading=13,
    leftIndent=10, spaceAfter=8,
)
est_falta = ParagraphStyle(
    "falta", parent=est_centro, fontName="Helvetica-Bold", fontSize=10,
    textColor=VERMELHO, leading=14,
)
est_corpo_esq = ParagraphStyle("corpoEsq", parent=est_corpo, alignment=TA_LEFT)
# Mesmo visual de "secao", mas com outro nome para nao entrar no proprio sumario
est_sumario = ParagraphStyle("sumarioTitulo", parent=est_secao)
est_toc0 = ParagraphStyle(
    "toc0", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=11.5,
    leading=19, spaceBefore=5,
)
est_toc1 = ParagraphStyle(
    "toc1", parent=base["Normal"], fontName="Helvetica", fontSize=10.5,
    leading=15, leftIndent=18,
)

historia = []


def secao(texto):
    historia.append(Paragraph(texto, est_secao))


def sub(texto):
    historia.append(Paragraph(texto, est_sub))


def corpo(texto):
    historia.append(Paragraph(texto, est_corpo))


def codigo(texto):
    historia.append(Preformatted(texto, est_codigo))


def tabela(cabecalho, linhas, proporcoes):
    historia.append(montar_tabela(cabecalho, linhas, proporcoes))
    historia.append(Spacer(1, 10))


def montar_tabela(cabecalho, linhas, proporcoes):
    larguras = [LARGURA_UTIL * p for p in proporcoes]
    dados = [[Paragraph(c, est_celula_neg) for c in cabecalho]]
    for linha in linhas:
        dados.append([Paragraph(str(c), est_celula) for c in linha])
    t = Table(dados, colWidths=larguras, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), CINZA_CLARO),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#9A9A9A")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def imagem_ajustada(caminho, largura_max=LARGURA_UTIL, altura_max=20 * cm):
    leitor = ImageReader(caminho)
    largura_px, altura_px = leitor.getSize()
    escala = min(largura_max / largura_px, altura_max / altura_px)
    return Image(caminho, width=largura_px * escala, height=altura_px * escala)


# ------------------------------------------------------------------ capa
historia.append(Spacer(1, 2.5 * cm))
historia.append(Paragraph("CENTRO UNIVERSITÁRIO INTERNACIONAL UNINTER", est_capa_inst))
historia.append(Paragraph("Desenvolvimento Web Back-End", est_capa_sub))
historia.append(Spacer(1, 3.5 * cm))
historia.append(Paragraph("TRABALHO PRÁTICO", est_capa_titulo))
historia.append(Paragraph("API REST da Baozi Store", est_capa_titulo2))
historia.append(Spacer(1, 3.5 * cm))
historia.append(Paragraph(f"Aluno: {NOME_ALUNO}", est_capa_sub))
historia.append(Paragraph(f"RU: {RU}", est_capa_sub))
historia.append(Spacer(1, 0.6 * cm))
historia.append(Paragraph("Professora: Luciane Kanashiro, Me.", est_capa_sub))
historia.append(Spacer(1, 3 * cm))
historia.append(Paragraph(date.today().strftime("%d/%m/%Y"), est_legenda))
historia.append(PageBreak())

# ------------------------------------------------------------------ sumario
historia.append(Paragraph("Sumário", est_sumario))
sumario = TableOfContents()
sumario.levelStyles = [est_toc0, est_toc1]
historia.append(sumario)
historia.append(PageBreak())

# ------------------------------------------------------------------ 1
secao("1. Descrição da situação fictícia")
corpo(
    "A Baozi Store é uma pequena loja que vende pão chinês. Para melhorar a "
    "organização do negócio, foi criado um sistema simples para controlar "
    "clientes, produtos e pedidos."
)
corpo(
    f"Um cliente chamado <b>{NOME_CLIENTE}</b> realizou seu cadastro no sistema "
    f"em {DATA_CADASTRO}. O produto vendido pela loja chama-se <b>{PRODUTO}</b> "
    f"e é vendido por unidade, ao preço de {PRECO}."
)
corpo(
    f"Em um determinado momento, o cliente realizou um pedido de "
    f"<b>{QUANTIDADE} unidades</b> do produto. O sistema registra o cliente, o "
    f"produto comprado e a quantidade solicitada, facilitando o controle da loja."
)
sub("Dados utilizados nos testes")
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
    [0.4, 0.6],
)

# ------------------------------------------------------------------ 2
historia.append(PageBreak())
secao("2. Diagrama de Caso de Uso")
corpo(
    "O diagrama abaixo representa, em notação UML, as funcionalidades "
    "implementadas na API REST. O ator principal é o Usuário da API, que "
    "interage com o sistema por meio de requisições HTTP e executa as "
    "operações de CRUD sobre as entidades Cliente, Produto e Pedido."
)
if os.path.exists(DIAGRAMA):
    historia.append(imagem_ajustada(DIAGRAMA, largura_max=15 * cm, altura_max=18.5 * cm))
else:
    historia.append(Paragraph("[diagrama-caso-de-uso.png não encontrado]", est_falta))
historia.append(Paragraph(
    "Figura 1: Diagrama de Caso de Uso da API REST da Baozi Store", est_legenda))

# ------------------------------------------------------------------ 3
historia.append(PageBreak())
secao("3. Especificação da API desenvolvida")

sub("3.1 Tecnologias utilizadas")
tabela(
    ["Item", "Tecnologia"],
    [
        ("Linguagem", "Java 17 ou superior"),
        ("Framework", "Spring Boot 3.4.1"),
        ("Camada web", "Spring Web, seguindo o padrão MVC do Spring"),
        ("Persistência", "Spring Data JPA com Hibernate"),
        ("Banco de dados", "H2, banco relacional em arquivo"),
        ("Formato de dados", "JSON"),
        ("Build", "Maven, com Maven Wrapper incluído no projeto"),
        ("Testes de API", "Postman"),
    ],
    [0.3, 0.7],
)

sub("3.2 Arquitetura do projeto")
corpo(
    "O projeto segue o padrão MVC do Spring, com a separação mínima exigida "
    "em pacotes:"
)
tabela(
    ["Pacote", "Responsabilidade"],
    [
        ("com.baozistore.model", "Entidades JPA mapeadas para as tabelas do banco relacional."),
        ("com.baozistore.repository", "Interfaces que estendem JpaRepository e fornecem o acesso a dados."),
        ("com.baozistore.controller", "Controladores REST que recebem as requisições HTTP e devolvem JSON."),
        ("com.baozistore.config", "Configuração de CORS, que permite testar a API a partir de clientes web como o Postman web."),
    ],
    [0.35, 0.65],
)

historia.append(PageBreak())
sub("3.3 Banco de dados")
corpo(
    "O enunciado permite MySQL, MariaDB ou H2. Foi utilizado o H2, um banco de "
    "dados relacional que roda embutido na aplicação, em modo arquivo: os dados "
    "ficam gravados em <b>./data/baozidb</b> e são mantidos entre uma execução e "
    "outra. As principais linhas da configuração, no arquivo "
    "<b>src/main/resources/application.properties</b>, são:"
)
codigo(
    "spring.datasource.url=jdbc:h2:file:./data/baozidb;DB_CLOSE_ON_EXIT=FALSE\n"
    "spring.datasource.driver-class-name=org.h2.Driver\n"
    "spring.datasource.username=sa\n"
    "spring.datasource.password=\n"
    "spring.jpa.hibernate.ddl-auto=update\n"
    "spring.jpa.open-in-view=false\n"
    "spring.h2.console.enabled=true"
)
corpo(
    "Com <b>ddl-auto=update</b>, o Hibernate cria e atualiza as tabelas "
    "automaticamente a partir das entidades JPA. As tabelas geradas no banco são:"
)
tabela(
    ["Tabela", "Colunas e tipos SQL"],
    [
        ("cliente", "id bigint (chave primária), nome varchar(255), cliente_desde date"),
        ("produto", "id bigint (chave primária), nome varchar(255), preco numeric(38,2), estoque boolean"),
        ("pedido", "id bigint (chave primária), cliente_id bigint, produto_id bigint, quantidade integer"),
    ],
    [0.2, 0.8],
)
historia.append(Paragraph(
    "O banco também pode ser consultado pelo console web do H2, em "
    "http://localhost:8080/h2-console, com a URL JDBC acima, o usuário sa e a "
    "senha em branco.",
    est_corpo_esq,
))

sub("3.4 Entidades criadas e seus campos")
corpo(
    "As três entidades seguem o DER do enunciado. Um cliente <b>faz</b> zero ou "
    "mais pedidos, e um produto é <b>vendido em</b> zero ou mais pedidos "
    "(relacionamentos 1:N). O pedido guarda essas referências nos campos "
    "clienteId e produtoId, e a API só registra um pedido quando o cliente e o "
    "produto informados existem."
)
entidades = [
    ("Entidade Cliente", [
        ("id", "Long", "Chave primária, gerada automaticamente."),
        ("nome", "String", "Nome do cliente."),
        ("clienteDesde", "LocalDate", "Data de cadastro, no formato yyyy-MM-dd."),
    ]),
    ("Entidade Produto", [
        ("id", "Long", "Chave primária, gerada automaticamente."),
        ("nome", "String", "Nome do produto."),
        ("preco", "BigDecimal", "Preço unitário do produto."),
        ("estoque", "Boolean", "Indica se o produto está disponível."),
    ]),
    ("Entidade Pedido", [
        ("id", "Long", "Chave primária, gerada automaticamente."),
        ("clienteId", "Long", "Identificador do cliente que realizou a compra."),
        ("produtoId", "Long", "Identificador do produto comprado."),
        ("quantidade", "Integer", "Quantidade de unidades compradas."),
    ]),
]
for titulo_entidade, campos in entidades:
    historia.append(KeepTogether([
        Paragraph(f"<b>{titulo_entidade}</b>", est_corpo),
        montar_tabela(["Campo", "Tipo Java", "Descrição"], campos, [0.22, 0.2, 0.58]),
        Spacer(1, 10),
    ]))

historia.append(PageBreak())
sub("3.5 Endpoints implementados")
corpo("URL base da aplicação: <b>http://localhost:8080</b>")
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
    [0.14, 0.24, 0.42, 0.2],
)
corpo(
    "A criação de um pedido valida se o cliente e o produto informados existem "
    "e se a quantidade é maior que zero. Quando a regra não é atendida, a API "
    "responde com 400 Bad Request e uma mensagem explicando o motivo. Consultas "
    "e remoções com um id inexistente retornam 404 Not Found."
)

historia.append(KeepTogether([
    Paragraph("3.6 Exemplos de corpo das requisições", est_sub),
    Paragraph("<b>POST /clientes</b>", est_corpo),
    Preformatted('{\n  "nome": "' + NOME_CLIENTE + '",\n  "clienteDesde": "2026-11-29"\n}', est_codigo),
    Paragraph("<b>POST /produtos</b>", est_corpo),
    Preformatted('{\n  "nome": "' + PRODUTO + '",\n  "preco": 8.50,\n  "estoque": true\n}', est_codigo),
    Paragraph("<b>POST /pedidos</b>", est_corpo),
    Preformatted('{\n  "clienteId": 1,\n  "produtoId": 1,\n  "quantidade": ' + str(QUANTIDADE) + '\n}', est_codigo),
]))

# ------------------------------------------------------------------ 4
historia.append(PageBreak())
secao("4. Prints do Postman")
corpo(
    "As capturas de tela a seguir comprovam o funcionamento da API. Os dados "
    f"exibidos são os mesmos descritos na situação fictícia, com o cliente "
    f"{NOME_CLIENTE} e o produto {PRODUTO}."
)
corpo(
    "Para os prints de exclusão (DELETE), foram criados registros temporários de "
    "id 2, removidos em seguida. Assim, os dados da situação fictícia permanecem "
    "intactos no banco."
)

prints = [
    ("01-post-cliente.png", "4.1", "POST /clientes: cadastro do cliente " + NOME_CLIENTE),
    ("02-post-produto.png", "4.2", "POST /produtos: cadastro do produto " + PRODUTO),
    ("03-post-pedido.png", "4.3", f"POST /pedidos: pedido de {QUANTIDADE} unidades"),
    ("04-get-clientes.png", "4.4", "GET /clientes: listagem geral de clientes"),
    ("05-get-produtos.png", "4.5", "GET /produtos: listagem geral de produtos"),
    ("06-get-pedidos.png", "4.6", "GET /pedidos: listagem geral de pedidos"),
    ("07-get-cliente-id.png", "4.7", "GET /clientes/1: consulta de cliente por ID"),
    ("08-get-produto-id.png", "4.8", "GET /produtos/1: consulta de produto por ID"),
    ("09-get-pedido-id.png", "4.9", "GET /pedidos/1: consulta de pedido por ID"),
    ("10-delete-cliente.png", "4.10", "DELETE /clientes/2: exclusão de um cliente temporário"),
    ("11-delete-produto.png", "4.11", "DELETE /produtos/2: exclusão de um produto temporário"),
    ("12-delete-pedido.png", "4.12", "DELETE /pedidos/2: exclusão de um pedido temporário"),
]

faltando = []
for arquivo, numero, descricao in prints:
    bloco = [Paragraph(f"{numero} {descricao}", est_sub)]
    caminho = os.path.join(PASTA_PRINTS, arquivo)
    if os.path.exists(caminho):
        bloco.append(imagem_ajustada(caminho, largura_max=LARGURA_UTIL, altura_max=10.5 * cm))
    else:
        faltando.append(arquivo)
        moldura = Table(
            [[Paragraph(f"PRINT PENDENTE<br/>salve a imagem como docs/prints/{arquivo}", est_falta)]],
            colWidths=[LARGURA_UTIL], rowHeights=[3.2 * cm],
        )
        moldura.setStyle(TableStyle([
            ("BOX", (0, 0), (-1, -1), 1, VERMELHO),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        bloco.append(moldura)
    bloco.append(Spacer(1, 10))
    historia.append(KeepTogether(bloco))

# ------------------------------------------------------------------ 5
historia.append(PageBreak())
secao("5. Link do repositório")
corpo("O código-fonte completo do projeto está disponível em:")
historia.append(Paragraph(
    f'<b><font color="#1F4E79">{LINK_REPO}</font></b>', est_corpo))
corpo(
    "O repositório contém o projeto Maven completo, com os pacotes model, "
    "repository, controller e config, o arquivo de configuração do banco de "
    "dados, a coleção do Postman utilizada nos testes e o diagrama de caso de uso."
)
sub("Como executar o projeto")
corpo(
    "Requisito: JDK 17 ou superior. O Maven não precisa estar instalado, porque "
    "o projeto inclui o Maven Wrapper. Na pasta do projeto, no Windows (PowerShell "
    "ou Prompt de Comando):"
)
codigo(r".\mvnw.cmd spring-boot:run")
corpo("No Linux ou macOS:")
codigo("./mvnw spring-boot:run")
historia.append(Paragraph(
    "A aplicação sobe em http://localhost:8080 e cria automaticamente as "
    "tabelas no banco H2 na primeira execução. O projeto também pode ser "
    "aberto diretamente no IntelliJ IDEA ou no Eclipse como projeto Maven.",
    est_corpo_esq,
))


# ------------------------------------------------------------------ rodape
def rodape(canvas, doc):
    canvas.saveState()
    if doc.page > 1:
        canvas.setFont("Helvetica", 8.5)
        canvas.setFillColor(CINZA)
        canvas.drawString(3 * cm, 1.4 * cm, f"{NOME_ALUNO} - RU {RU}")
        canvas.drawRightString(A4[0] - 2 * cm, 1.4 * cm, str(doc.page))
        canvas.setStrokeColor(CINZA_CLARO)
        canvas.line(3 * cm, 1.75 * cm, A4[0] - 2 * cm, 1.75 * cm)
    canvas.restoreState()


class DocumentoEntrega(BaseDocTemplate):
    """Registra as secoes e subsecoes numeradas no sumario."""

    def afterFlowable(self, flowable):
        if not isinstance(flowable, Paragraph):
            return
        texto = flowable.getPlainText()
        if flowable.style.name == "secao":
            self.notify("TOCEntry", (0, texto, self.page))
        elif flowable.style.name == "sub" and texto[:1].isdigit():
            self.notify("TOCEntry", (1, texto, self.page))


doc = DocumentoEntrega(
    SAIDA, pagesize=A4,
    leftMargin=3 * cm, rightMargin=2 * cm, topMargin=2.5 * cm, bottomMargin=2.5 * cm,
    title="Trabalho - API REST Baozi Store", author=NOME_ALUNO,
)
quadro = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="corpo")
doc.addPageTemplates([PageTemplate(id="padrao", frames=[quadro], onPage=rodape)])
doc.multiBuild(historia)

print("PDF gerado em:", SAIDA)
if faltando:
    print(f"\nPrints ainda pendentes ({len(faltando)}):")
    for arquivo in faltando:
        print("  -", os.path.join(PASTA_PRINTS, arquivo))
else:
    print("Todos os prints foram incluidos.")
