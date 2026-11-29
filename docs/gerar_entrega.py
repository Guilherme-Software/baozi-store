"""Gera o documento de entrega no modelo oficial da atividade pratica (UNINTER).

Abre o modelo .docx da instituicao, preenche a capa e os cinco itens da
atividade usando os estilos do proprio modelo e salva o .docx final. Com o
LibreOffice instalado, tambem gera o PDF.

Uso:
    python gerar_entrega.py
    python gerar_entrega.py --curso "Outro curso" --cidade "Outra cidade"

O modelo e lido de docs/modelo/ATIVIDADE PRATICA - MODELO.docx (arquivo da
instituicao, mantido fora do repositorio).
"""

import argparse
import os
import shutil
import subprocess
from datetime import date

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from docx.table import Table
from docx.text.paragraph import Paragraph

AQUI = os.path.dirname(os.path.abspath(__file__))
MODELO = os.path.join(AQUI, "modelo", "ATIVIDADE PRATICA - MODELO.docx")
DIAGRAMA = os.path.join(AQUI, "diagrama-caso-de-uso.png")
PRINTS = os.path.join(AQUI, "prints")
NOME_BASE = "Trabalho-Desenvolvimento-Web-Back-End"
SOFFICE = r"C:\Program Files\LibreOffice\program\soffice.exe"

NOME_ALUNO = "GUILHERME DOS SANTOS LIMA"
RU = "5251108"
CURSO = "Engenharia de Software"
CIDADE = "Rio de Janeiro – RJ"  # mesmo separador usado pelo modelo
NOME_CLIENTE = "Guilherme5251108"
PRODUTO = "Baozi de Porco"
PRECO = "R$ 8,50"
QUANTIDADE = 6
DATA_CADASTRO = "29/11/2026"
LINK_REPO = "https://github.com/Guilherme-Software/baozi-store"
ANO = str(date.today().year)
FONTE_FIGURA = f"Fonte: o autor ({ANO})."

FONTE = "Arial"
FONTE_CODIGO = "Consolas"
LARGURA_UTIL_CM = 17.0


# ---------------------------------------------------------------- utilitarios
def fonte(run, nome=FONTE, tamanho=None, negrito=None):
    run.font.name = nome
    rfonts = run._r.get_or_add_rPr().find(qn("w:rFonts"))
    rfonts.set(qn("w:cs"), nome)
    rfonts.set(qn("w:eastAsia"), nome)
    if tamanho is not None:
        run.font.size = Pt(tamanho)
    if negrito is not None:
        run.bold = negrito
    return run


# Elementos que, pelo schema do Word, vem depois de w:shd / w:suppressAutoHyphens
# dentro de w:pPr. Inserir na ordem certa evita que o Word acuse arquivo corrompido.
_DEPOIS_DE_SUPPRESS = ("w:kinsoku", "w:wordWrap", "w:overflowPunct", "w:topLinePunct",
                       "w:autoSpaceDE", "w:autoSpaceDN", "w:bidi", "w:adjustRightInd",
                       "w:snapToGrid", "w:spacing", "w:ind", "w:contextualSpacing",
                       "w:mirrorIndents", "w:suppressOverlap", "w:jc", "w:textDirection",
                       "w:textAlignment", "w:textboxTightWrap", "w:outlineLvl", "w:divId",
                       "w:cnfStyle", "w:rPr", "w:sectPr", "w:pPrChange")
_DEPOIS_DE_SHD = ("w:tabs", "w:suppressAutoHyphens") + _DEPOIS_DE_SUPPRESS


def sombrear(elemento_pr, cor):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), cor)
    if elemento_pr.tag == qn("w:pPr"):
        elemento_pr.insert_element_before(shd, *_DEPOIS_DE_SHD)
    else:
        elemento_pr.append(shd)


def sem_hifenizacao(paragrafo):
    """O modelo liga a hifenizacao automatica; aqui ela e desligada so neste
    paragrafo, para nao quebrar nomes e identificadores (ex.: Guilherme5251108)."""
    ppr = paragrafo._p.get_or_add_pPr()
    if ppr.find(qn("w:suppressAutoHyphens")) is None:
        ppr.insert_element_before(OxmlElement("w:suppressAutoHyphens"), *_DEPOIS_DE_SUPPRESS)


def trocar_texto(paragrafo, novo, remover_destaque=True):
    """Troca o texto mantendo a formatacao do primeiro trecho do modelo.
    No modelo, os campos a preencher vem marcados em amarelo; ao preencher,
    o marcador sai."""
    runs = paragrafo.runs
    runs[0].text = novo
    for r in runs[1:]:
        r._r.getparent().remove(r._r)
    if remover_destaque:
        for hl in paragrafo._p.iter(qn("w:highlight")):
            hl.getparent().remove(hl)


class Escritor:
    """Insere conteudo em sequencia logo depois de um paragrafo do modelo."""

    def __init__(self, doc, ancora):
        self.doc = doc
        self.ancora = ancora._p if isinstance(ancora, Paragraph) else ancora

    def _novo_paragrafo(self, estilo=None):
        p = OxmlElement("w:p")
        self.ancora.addnext(p)
        self.ancora = p
        par = Paragraph(p, self.doc._body)
        if estilo:
            par.style = self.doc.styles[estilo]
        sem_hifenizacao(par)
        return par

    def texto(self, conteudo, estilo="01 - Texto"):
        """Paragrafo de corpo; trechos entre ** saem em negrito."""
        par = self._novo_paragrafo(estilo)
        partes = conteudo.split("**")
        for i, trecho in enumerate(partes):
            if trecho:
                fonte(par.add_run(trecho), negrito=(i % 2 == 1) or None)
        return par

    def subtitulo(self, conteudo, antes=12, depois=6):
        par = self._novo_paragrafo("Normal")
        par.alignment = WD_ALIGN_PARAGRAPH.LEFT
        fmt = par.paragraph_format
        fmt.space_before = Pt(antes)
        fmt.space_after = Pt(depois)
        fmt.keep_with_next = True
        fonte(par.add_run(conteudo), negrito=True)
        return par

    def rotulo(self, conteudo):
        return self.subtitulo(conteudo, antes=6, depois=3)

    def codigo(self, linhas):
        par = self._novo_paragrafo("Normal")
        par.alignment = WD_ALIGN_PARAGRAPH.LEFT
        fmt = par.paragraph_format
        fmt.left_indent = Cm(0.5)
        fmt.space_before = Pt(3)
        fmt.space_after = Pt(8)
        sombrear(par._p.get_or_add_pPr(), "F2F2F2")
        for i, linha in enumerate(linhas.split("\n")):
            run = fonte(par.add_run(linha), nome=FONTE_CODIGO, tamanho=9.5)
            if i < len(linhas.split("\n")) - 1:
                run.add_break()
        return par

    def figura(self, numero, titulo, caminho, largura_cm, altura_max_cm=None):
        legenda = self._novo_paragrafo("Caption")
        legenda.alignment = WD_ALIGN_PARAGRAPH.CENTER
        legenda.paragraph_format.keep_with_next = True
        legenda.paragraph_format.space_after = Pt(4)
        fonte(legenda.add_run(f"Figura {numero}: {titulo}"))

        imagem = self._novo_paragrafo("Normal")
        imagem.alignment = WD_ALIGN_PARAGRAPH.CENTER
        imagem.paragraph_format.keep_with_next = True
        if altura_max_cm:
            from PIL import Image as Img
            with Img.open(caminho) as im:
                w, h = im.size
            largura_cm = min(largura_cm, altura_max_cm * w / h)
        imagem.add_run().add_picture(caminho, width=Cm(largura_cm))

        fonte_fig = self._novo_paragrafo("05 - Tabela fonte")
        fonte_fig.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fonte_fig.paragraph_format.space_after = Pt(10)
        fonte(fonte_fig.add_run(FONTE_FIGURA))

    def tabela(self, cabecalho, linhas, larguras_cm):
        t = self.doc.add_table(rows=1 + len(linhas), cols=len(cabecalho))
        t.style = self.doc.styles["Table Grid"]
        t.autofit = False
        self.ancora.addnext(t._tbl)
        self.ancora = t._tbl
        # largura total e grade de colunas (o LibreOffice usa a grade, nao a celula)
        tbl_w = t._tbl.tblPr.find(qn("w:tblW"))
        if tbl_w is None:
            tbl_w = OxmlElement("w:tblW")
            t._tbl.tblPr.append(tbl_w)
        tbl_w.set(qn("w:type"), "dxa")
        tbl_w.set(qn("w:w"), str(int(sum(larguras_cm) / 2.54 * 1440)))
        for j, largura in enumerate(larguras_cm):
            t.columns[j].width = Cm(largura)
        pequena = len(linhas) <= 10
        total = 1 + len(linhas)
        for i, dados in enumerate([cabecalho] + [list(map(str, l)) for l in linhas]):
            linha = t.rows[i]
            tr_pr = linha._tr.get_or_add_trPr()
            tr_pr.append(OxmlElement("w:cantSplit"))
            if i == 0:
                tr_pr.append(OxmlElement("w:tblHeader"))
            for j, valor in enumerate(dados):
                celula = linha.cells[j]
                celula.width = Cm(larguras_cm[j])
                par = celula.paragraphs[0]
                par.style = self.doc.styles["05 - Tabela à esquerda"]
                sem_hifenizacao(par)
                if pequena and i < total - 1:
                    par.paragraph_format.keep_with_next = True
                fonte(par.add_run(valor), negrito=True if i == 0 else None)
                if i == 0:
                    sombrear(celula._tc.get_or_add_tcPr(), "D9D9D9")
        # espaco depois da tabela
        self._novo_paragrafo("Normal").paragraph_format.space_after = Pt(4)
        return t


def remover_vazio_seguinte(paragrafo):
    seguinte = paragrafo._p.getnext()
    if seguinte is not None and seguinte.tag == qn("w:p"):
        if not "".join(t.text or "" for t in seguinte.iter(qn("w:t"))).strip():
            seguinte.getparent().remove(seguinte)


# ---------------------------------------------------------------- montagem
def montar(curso, cidade, saida_docx):
    doc = Document(MODELO)
    pars = doc.paragraphs

    def achar(condicao):
        return next(p for p in pars if condicao(p.text.strip()))

    # capa
    if curso:
        trocar_texto(achar(lambda t: t == "NOME DO CURSO"), curso)
    trocar_texto(achar(lambda t: t == "MODELO"), "API REST DA BAOZI STORE")
    p_aluno = achar(lambda t: t.lower().startswith("nome aluno"))
    trocar_texto(p_aluno, p_aluno.text.replace("nome aluno", NOME_ALUNO).replace("1234567", RU))
    if cidade:
        trocar_texto(achar(lambda t: t.lower().startswith("sua cidade")), cidade)
    trocar_texto(achar(lambda t: t == "2025"), ANO)

    itens = [p for p in pars if p.style.name == "List Paragraph" and p.text.strip()]
    assert len(itens) == 5, f"esperava 5 itens no modelo, achei {len(itens)}"
    for item in itens[:4]:
        remover_vazio_seguinte(item)
    for item in itens:
        item.paragraph_format.space_after = Pt(10)
        item.paragraph_format.keep_with_next = True
    for item in itens[1:]:
        item.paragraph_format.page_break_before = True
    for run in itens[4].runs:
        for hl in run._r.findall(qn("w:rPr") + "/" + qn("w:highlight")):
            hl.getparent().remove(hl)

    # 1. situacao ficticia
    e = Escritor(doc, itens[0])
    e.texto("A Baozi Store é uma pequena loja que vende pão chinês. Para melhorar a "
            "organização do negócio, foi criado um sistema simples para controlar "
            "clientes, produtos e pedidos.")
    e.texto(f"Um cliente chamado **{NOME_CLIENTE}** realizou seu cadastro no sistema em "
            f"{DATA_CADASTRO}. O produto vendido pela loja chama-se **{PRODUTO}** e é "
            f"vendido por unidade, ao preço de {PRECO}.")
    e.texto(f"Em um determinado momento, o cliente realizou um pedido de **{QUANTIDADE} "
            f"unidades** do produto. O sistema registra o cliente, o produto comprado e a "
            f"quantidade solicitada, facilitando o controle da loja.")
    e.rotulo("Dados utilizados nos testes")
    e.tabela(["Informação", "Valor"], [
        ("Nome do cliente", NOME_CLIENTE),
        ("Cliente desde", "2026-11-29"),
        ("Produto", PRODUTO),
        ("Preço unitário", PRECO),
        ("Produto em estoque", "true"),
        ("Quantidade do pedido", QUANTIDADE),
    ], [6.5, 10.5])

    # 2. diagrama de caso de uso
    e = Escritor(doc, itens[1])
    e.texto("O diagrama a seguir representa, em notação UML, as funcionalidades "
            "implementadas na API REST. O ator principal é o Usuário da API, que interage "
            "com o sistema por meio de requisições HTTP e executa as operações de CRUD "
            "sobre as entidades Cliente, Produto e Pedido.")
    e.figura(1, "Diagrama de Caso de Uso da API REST da Baozi Store", DIAGRAMA, 12.5,
             altura_max_cm=17.5)

    # 3. especificacao
    e = Escritor(doc, itens[2])
    e.subtitulo("3.1 Tecnologias utilizadas", antes=6)
    e.tabela(["Item", "Tecnologia"], [
        ("Linguagem", "Java 17 ou superior"),
        ("Framework", "Spring Boot 3.4.1"),
        ("Camada web", "Spring Web, seguindo o padrão MVC do Spring"),
        ("Persistência", "Spring Data JPA com Hibernate"),
        ("Banco de dados", "H2, banco relacional em arquivo"),
        ("Formato de dados", "JSON"),
        ("Build", "Maven, com Maven Wrapper incluído no projeto"),
        ("Testes de API", "Postman"),
    ], [5.0, 12.0])

    e.subtitulo("3.2 Arquitetura do projeto")
    e.texto("O projeto segue o padrão MVC do Spring, com a separação mínima exigida em "
            "pacotes:")
    e.tabela(["Pacote", "Responsabilidade"], [
        ("com.baozistore.model", "Entidades JPA mapeadas para as tabelas do banco relacional."),
        ("com.baozistore.repository", "Interfaces que estendem JpaRepository e fornecem o acesso a dados."),
        ("com.baozistore.controller", "Controladores REST que recebem as requisições HTTP e devolvem JSON."),
        ("com.baozistore.config", "Configuração de CORS, que permite testar a API a partir de clientes web como o Postman web."),
    ], [6.0, 11.0])

    e.subtitulo("3.3 Banco de dados")
    e.texto("O enunciado permite MySQL, MariaDB ou H2. Foi utilizado o H2, um banco de "
            "dados relacional que roda embutido na aplicação, em modo arquivo: os dados "
            "ficam gravados em **./data/baozidb** e são mantidos entre uma execução e outra. "
            "As principais linhas da configuração, no arquivo "
            "**src/main/resources/application.properties**, são:")
    e.codigo("spring.datasource.url=jdbc:h2:file:./data/baozidb;DB_CLOSE_ON_EXIT=FALSE\n"
             "spring.datasource.driver-class-name=org.h2.Driver\n"
             "spring.datasource.username=sa\n"
             "spring.datasource.password=\n"
             "spring.jpa.hibernate.ddl-auto=update\n"
             "spring.jpa.open-in-view=false\n"
             "spring.h2.console.enabled=true")
    e.texto("Com **ddl-auto=update**, o Hibernate cria e atualiza as tabelas "
            "automaticamente a partir das entidades JPA. As tabelas geradas no banco são:")
    e.tabela(["Tabela", "Colunas e tipos SQL"], [
        ("cliente", "id bigint (chave primária), nome varchar(255), cliente_desde date"),
        ("produto", "id bigint (chave primária), nome varchar(255), preco numeric(38,2), estoque boolean"),
        ("pedido", "id bigint (chave primária), cliente_id bigint, produto_id bigint, quantidade integer"),
    ], [3.0, 14.0])
    e.texto("O banco também pode ser consultado pelo console web do H2, em "
            "http://localhost:8080/h2-console, com a URL JDBC acima, o usuário sa e a "
            "senha em branco.")

    e.subtitulo("3.4 Entidades criadas e seus campos")
    e.texto("As três entidades seguem o DER do enunciado. Um cliente **faz** zero ou mais "
            "pedidos, e um produto é **vendido em** zero ou mais pedidos (relacionamentos "
            "1:N). O pedido guarda essas referências nos campos clienteId e produtoId, e a "
            "API só registra um pedido quando o cliente e o produto informados existem.")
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
    for titulo, campos in entidades:
        e.rotulo(titulo)
        e.tabela(["Campo", "Tipo Java", "Descrição"], campos, [3.5, 3.3, 10.2])

    e.subtitulo("3.5 Endpoints implementados")
    e.texto("URL base da aplicação: **http://localhost:8080**")
    rotas = []
    for recurso, singular, artigo, verbo_post in [
        ("clientes", "cliente", "um", "Cadastra"),
        ("produtos", "produto", "um", "Cadastra"),
        ("pedidos", "pedido", "um", "Registra"),
    ]:
        rotas += [
            ("POST", f"/{recurso}", f"{verbo_post} {artigo} {singular}", "201 Created"),
            ("GET", f"/{recurso}", f"Lista todos os {recurso}", "200 OK"),
            ("GET", f"/{recurso}/{{id}}", f"Consulta {artigo} {singular} por ID", "200 OK / 404"),
            ("PUT", f"/{recurso}/{{id}}", f"Atualiza {artigo} {singular}", "200 OK / 404"),
            ("DELETE", f"/{recurso}/{{id}}", f"Remove {artigo} {singular}", "204 / 404"),
        ]
    e.tabela(["Método", "Rota", "Descrição", "Retorno"], rotas, [2.4, 4.0, 7.1, 3.5])
    e.texto("A criação de um pedido valida se o cliente e o produto informados existem e "
            "se a quantidade é maior que zero. Quando a regra não é atendida, a API responde "
            "com 400 Bad Request e uma mensagem explicando o motivo. Consultas e remoções "
            "com um id inexistente retornam 404 Not Found.")

    e.subtitulo("3.6 Exemplos de corpo das requisições")
    e.rotulo("POST /clientes")
    e.codigo('{\n  "nome": "' + NOME_CLIENTE + '",\n  "clienteDesde": "2026-11-29"\n}')
    e.rotulo("POST /produtos")
    e.codigo('{\n  "nome": "' + PRODUTO + '",\n  "preco": 8.50,\n  "estoque": true\n}')
    e.rotulo("POST /pedidos")
    e.codigo('{\n  "clienteId": 1,\n  "produtoId": 1,\n  "quantidade": ' + str(QUANTIDADE) + "\n}")

    # 4. prints do postman
    e = Escritor(doc, itens[3])
    e.texto("As capturas de tela a seguir comprovam o funcionamento da API no Postman. Os "
            f"dados exibidos são os mesmos descritos na situação fictícia, com o cliente "
            f"{NOME_CLIENTE} e o produto {PRODUTO}.")
    e.texto("Para os prints de exclusão (DELETE), foram criados registros temporários de "
            "id 2, removidos em seguida. Assim, os dados da situação fictícia permanecem "
            "intactos no banco.")
    prints = [
        ("01-post-cliente.png", f"cadastro do cliente {NOME_CLIENTE} (POST /clientes)"),
        ("02-post-produto.png", f"cadastro do produto {PRODUTO} (POST /produtos)"),
        ("03-post-pedido.png", f"registro do pedido de {QUANTIDADE} unidades (POST /pedidos)"),
        ("04-get-clientes.png", "listagem geral de clientes (GET /clientes)"),
        ("05-get-produtos.png", "listagem geral de produtos (GET /produtos)"),
        ("06-get-pedidos.png", "listagem geral de pedidos (GET /pedidos)"),
        ("07-get-cliente-id.png", "consulta de cliente por ID (GET /clientes/1)"),
        ("08-get-produto-id.png", "consulta de produto por ID (GET /produtos/1)"),
        ("09-get-pedido-id.png", "consulta de pedido por ID (GET /pedidos/1)"),
        ("10-delete-cliente.png", "exclusão de um cliente temporário (DELETE /clientes/2)"),
        ("11-delete-produto.png", "exclusão de um produto temporário (DELETE /produtos/2)"),
        ("12-delete-pedido.png", "exclusão de um pedido temporário (DELETE /pedidos/2)"),
    ]
    for n, (arquivo, titulo) in enumerate(prints, start=2):
        caminho = os.path.join(PRINTS, arquivo)
        if not os.path.exists(caminho):
            raise SystemExit(f"print nao encontrado: {caminho}")
        e.figura(n, titulo, caminho, 16.0)

    # 5. repositorio
    e = Escritor(doc, itens[4])
    e.texto("O código-fonte completo do projeto está disponível em:")
    e.texto(f"**{LINK_REPO}**")
    e.texto("O repositório contém o projeto Maven completo, com os pacotes model, "
            "repository, controller e config, o arquivo de configuração do banco de dados, "
            "a coleção do Postman utilizada nos testes e o diagrama de caso de uso.")
    e.subtitulo("Como executar o projeto")
    e.texto("Requisito: JDK 17 ou superior. O Maven não precisa estar instalado, porque o "
            "projeto inclui o Maven Wrapper. Na pasta do projeto, no Windows (PowerShell ou "
            "Prompt de Comando):")
    e.codigo(r".\mvnw.cmd spring-boot:run")
    e.texto("No Linux ou macOS:")
    e.codigo("./mvnw spring-boot:run")
    e.texto("A aplicação sobe em http://localhost:8080 e cria automaticamente as tabelas "
            "no banco H2 na primeira execução. O projeto também pode ser aberto diretamente "
            "no IntelliJ IDEA ou no Eclipse como projeto Maven.")

    doc.core_properties.title = "Atividade Prática: API REST da Baozi Store"
    doc.core_properties.author = NOME_ALUNO
    doc.save(saida_docx)
    return saida_docx


def converter_pdf(caminho_docx):
    if not os.path.exists(SOFFICE):
        print("LibreOffice nao encontrado: so o .docx foi gerado.")
        return None
    pasta = os.path.dirname(caminho_docx)
    subprocess.run([SOFFICE, "--headless", "--convert-to", "pdf", "--outdir", pasta, caminho_docx],
                   check=True, capture_output=True, timeout=300)
    return os.path.splitext(caminho_docx)[0] + ".pdf"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--curso", default=CURSO, help='nome do curso (substitui "NOME DO CURSO")')
    ap.add_argument("--cidade", default=CIDADE, help='cidade e estado (substitui "sua cidade")')
    ap.add_argument("--sem-pdf", action="store_true")
    args = ap.parse_args()

    docx_saida = montar(args.curso, args.cidade, os.path.join(AQUI, NOME_BASE + ".docx"))
    print("DOCX gerado em:", docx_saida)
    if not args.sem_pdf:
        pdf = converter_pdf(docx_saida)
        if pdf:
            print("PDF gerado em:", pdf)
    if not args.curso or not args.cidade:
        print("Atencao: curso e/ou cidade nao informados; a capa mantem o texto do modelo.")
