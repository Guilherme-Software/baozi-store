# Baozi Store - API REST

Trabalho da disciplina **Desenvolvimento Web Back-End**.

API REST para o controle básico de clientes, produtos e pedidos de uma pequena
loja de pão chinês, construída com Java e Spring Boot seguindo o padrão MVC do
Spring.

## Tecnologias

| Item | Versão |
|---|---|
| Java | 21 |
| Spring Boot | 3.4.1 |
| Spring Web | starter-web |
| Spring Data JPA | starter-data-jpa |
| Banco de dados | H2 (arquivo local) |
| Build | Maven |
| Testes de API | Postman |

## Estrutura do projeto

```
baozi-store
├── pom.xml
├── docs
│   ├── gerar_diagrama.py
│   ├── diagrama-caso-de-uso.png
│   └── baozi-store.postman_collection.json
└── src/main
    ├── java/com/baozistore
    │   ├── BaoziStoreApplication.java
    │   ├── model          → entidades JPA (Cliente, Produto, Pedido)
    │   ├── repository     → interfaces JpaRepository
    │   └── controller     → endpoints REST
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
| estoque | Boolean | indica se há o produto disponível |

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
  "nome": "Nome do cliente",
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

Pré-requisitos: JDK 21 e Maven instalados.

```bash
mvn clean package
java -jar target/baozi-store-1.0.0.jar
```

Ou, durante o desenvolvimento:

```bash
mvn spring-boot:run
```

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
| `gerar_pdf.py` | Monta o PDF completo da entrega, encaixando os prints salvos em `docs/prints`. |
| `gerar_documento.py` | Versão em `.docx` do mesmo documento, caso seja preciso editar à mão. |
| `ajustar_colecao.py` | Preenche o nome do cliente na coleção do Postman. |

Para gerar o PDF:

```bash
cd docs
python gerar_pdf.py "https://github.com/SEU-USUARIO/baozi-store"
```

Os prints que ainda não existirem aparecem no PDF como uma moldura vermelha
indicando qual arquivo falta. Os nomes esperados estão em `docs/prints/LEIA-ME.txt`.
