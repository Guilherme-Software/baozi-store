# Baozi Store - API REST

Trabalho da disciplina **Desenvolvimento Web Back-End**.

API REST para o controle básico de clientes, produtos e pedidos de uma pequena
loja de pão chinês, construída com Java e Spring Boot seguindo o padrão MVC do
Spring.

## Tecnologias

| Item | Versão |
|---|---|
| Java | 17 ou superior |
| Spring Boot | 3.4.1 |
| Spring Web | starter-web |
| Spring Data JPA | starter-data-jpa |
| Banco de dados | H2 (arquivo local) |
| Build | Maven (Maven Wrapper incluído) |
| Testes de API | Postman |

## Estrutura do projeto

```
baozi-store
├── pom.xml
├── mvnw, mvnw.cmd, .mvn/   → Maven Wrapper
├── docs
│   ├── diagrama-caso-de-uso.png
│   ├── baozi-store.postman_collection.json
│   └── scripts que geram o diagrama e o PDF de entrega
└── src/main
    ├── java/com/baozistore
    │   ├── BaoziStoreApplication.java
    │   ├── model          → entidades JPA (Cliente, Produto, Pedido)
    │   ├── repository     → interfaces JpaRepository
    │   ├── controller     → endpoints REST
    │   └── config         → configuração de CORS
    └── resources
        └── application.properties
```

## Entidades

### Cliente
| Campo | Tipo | Observação |
|---|---|---|
| id | Long | chave primária, autoincremento |
| nome | String | nome do cliente |
| clienteDesde | LocalDate | data de cadastro, formato `yyyy-MM-dd` |

### Produto
| Campo | Tipo | Observação |
|---|---|---|
| id | Long | chave primária, autoincremento |
| nome | String | nome do produto |
| preco | BigDecimal | preço unitário |
| estoque | Boolean | indica se o produto está disponível |

### Pedido
| Campo | Tipo | Observação |
|---|---|---|
| id | Long | chave primária, autoincremento |
| clienteId | Long | id do cliente que comprou |
| produtoId | Long | id do produto comprado |
| quantidade | Integer | quantidade comprada |

## Endpoints

Base: `http://localhost:8080`

| Método | Rota | Descrição | Status de sucesso |
|---|---|---|---|
| POST | `/clientes` | Cadastra um cliente | 201 Created |
| GET | `/clientes` | Lista todos os clientes | 200 OK |
| GET | `/clientes/{id}` | Consulta um cliente por ID | 200 OK |
| PUT | `/clientes/{id}` | Atualiza um cliente | 200 OK |
| DELETE | `/clientes/{id}` | Remove um cliente | 204 No Content |
| POST | `/produtos` | Cadastra um produto | 201 Created |
| GET | `/produtos` | Lista todos os produtos | 200 OK |
| GET | `/produtos/{id}` | Consulta um produto por ID | 200 OK |
| PUT | `/produtos/{id}` | Atualiza um produto | 200 OK |
| DELETE | `/produtos/{id}` | Remove um produto | 204 No Content |
| POST | `/pedidos` | Registra um pedido | 201 Created |
| GET | `/pedidos` | Lista todos os pedidos | 200 OK |
| GET | `/pedidos/{id}` | Consulta um pedido por ID | 200 OK |
| PUT | `/pedidos/{id}` | Atualiza um pedido | 200 OK |
| DELETE | `/pedidos/{id}` | Remove um pedido | 204 No Content |

Consultas e remoções com um id inexistente retornam **404 Not Found**. A criação
de um pedido valida se o cliente e o produto existem e se a quantidade é maior
que zero, retornando **400 Bad Request** quando a regra não é satisfeita.

A classe `config/CorsConfig` libera CORS, o que permite testar a API também a
partir de clientes que rodam no navegador, como o Postman web.

## Exemplos de requisição

Criar cliente:
```json
POST /clientes
{
  "nome": "Guilherme5251108",
  "clienteDesde": "2026-11-29"
}
```

Criar produto:
```json
POST /produtos
{
  "nome": "Baozi de Porco",
  "preco": 8.50,
  "estoque": true
}
```

Registrar pedido:
```json
POST /pedidos
{
  "clienteId": 1,
  "produtoId": 1,
  "quantidade": 6
}
```

## Como executar

Pré-requisito: JDK 17 ou superior. O Maven não precisa estar instalado, porque
o projeto inclui o Maven Wrapper (`mvnw` / `mvnw.cmd`), que baixa a versão
certa na primeira execução.

Windows (PowerShell ou Prompt de Comando), na pasta do projeto:

```powershell
.\mvnw.cmd spring-boot:run
```

Linux ou macOS:

```bash
./mvnw spring-boot:run
```

Para gerar o `.jar` e executá-lo (no Linux ou macOS, troque `.\mvnw.cmd` por `./mvnw`):

```powershell
.\mvnw.cmd clean package
java -jar target/baozi-store-1.0.0.jar
```

O projeto também pode ser aberto diretamente no IntelliJ IDEA ou no Eclipse
como projeto Maven.

A aplicação sobe em `http://localhost:8080`.

O console do banco H2 fica disponível em `http://localhost:8080/h2-console`,
usando a URL JDBC `jdbc:h2:file:./data/baozidb`, usuário `sa` e senha em branco.

## Testes no Postman

A coleção pronta está em `docs/baozi-store.postman_collection.json`. No Postman,
use **Import** e selecione esse arquivo para carregar todas as requisições já
configuradas.

## Documento de entrega

A pasta `docs` contém os scripts que montam o material entregue:

| Script | O que faz |
|---|---|
| `gerar_diagrama.py` | Desenha o diagrama de caso de uso em UML (`diagrama-caso-de-uso.png`). |
| `gerar_entrega.py` | Preenche o modelo oficial da atividade prática com o conteúdo do trabalho e gera o `.docx` e o PDF. |
| `capturar-prints.ps1` | Salva automaticamente os prints tirados com Win + Shift + S, com os nomes esperados. |

O modelo da instituição (`ATIVIDADE PRATICA - MODELO.docx`) fica em `docs/modelo/`,
fora do repositório. A conversão para PDF usa o LibreOffice:

```bash
cd docs
python gerar_entrega.py
```

Os prints são lidos de `docs/prints`, com os nomes listados em `docs/prints/LEIA-ME.txt`.
