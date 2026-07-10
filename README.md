# Sistema de Controle de Vendas e Estoque

Sistema **web** de controle de vendas e estoque para o **Bar Acústico Motor / Espaço
Daniela**, desenvolvido em **Django** como projeto do curso complementar de
Desenvolvimento Back-end (CEPEDI / IFMG).

**Objetivo do MVP:** saber o que há em estoque, o que foi vendido e quanto o bar está
vendendo.

## Stack

| Camada | Tecnologia | Observação |
|--------|-----------|------------|
| Frontend | **Django Templates** (HTML + CSS) | renderizado no servidor, responsivo (celular e desktop) |
| Backend | **Django (Python 3.9+)** | mesma aplicação — monólito MVT |
| Banco | **SQLite** | arquivo único |

Arquitetura **monolítica** no padrão **MVT** (Model–View–Template): as *views*
processam a requisição, aplicam as regras de negócio, consultam os *models* (ORM) e
devolvem HTML renderizado por *templates*. Não há API REST nem SPA separada.

```mermaid
flowchart LR
    Nav[Navegador<br/>celular / desktop]
    subgraph App["Aplicação Django (monólito MVT)"]
        URLs[URLconf] --> Views
        Views --> Forms[Forms / validação]
        Views --> ORM[Models / ORM]
        Views --> Tpl[Templates HTML]
    end
    DB[(SQLite)]

    Nav -- HTTP --> URLs
    ORM --> DB
    Tpl -- HTML renderizado --> Nav
```

## Estrutura dos apps

O código dos domínios fica dentro do pacote `apps/`:

| App | Responsabilidade |
|-----|------------------|
| `contas` | usuários e autenticação (model customizado com o campo *papel*) |
| `catalogo` | cadastro de produtos e categorias |
| `estoque` | movimentações de estoque (entradas, saídas, ajustes) |
| `vendas` | registro de vendas e itens de venda |
| `relatorios` | relatórios de vendas por período |

As configurações do projeto ficam em `config/` (`settings.py`, `urls.py`, etc.).

## Modelo de dados (resumo)

```mermaid
erDiagram
    USUARIO ||--o{ VENDA : registra
    USUARIO ||--o{ MOVIMENTACAO_ESTOQUE : realiza
    CATEGORIA ||--o{ PRODUTO : classifica
    PRODUTO ||--o{ ITEM_VENDA : aparece_em
    PRODUTO ||--o{ MOVIMENTACAO_ESTOQUE : afeta
    VENDA ||--|{ ITEM_VENDA : contem

    USUARIO {
        int id PK
        string nome
        string email
        string senha_hash
        string papel "ADMIN | FUNCIONARIO"
        bool ativo
    }
    CATEGORIA {
        int id PK
        string nome
    }
    PRODUTO {
        int id PK
        string nome
        int categoria_id FK
        decimal preco_venda
        decimal custo_medio
        int quantidade_estoque
        int estoque_minimo
        bool ativo
    }
    VENDA {
        int id PK
        datetime data_hora
        int usuario_id FK
        string forma_pagamento "CARTAO | PIX | DINHEIRO"
        decimal total
    }
    ITEM_VENDA {
        int id PK
        int venda_id FK
        int produto_id FK
        int quantidade
        decimal preco_unitario
        decimal subtotal
    }
    MOVIMENTACAO_ESTOQUE {
        int id PK
        int produto_id FK
        int usuario_id FK
        string tipo "ENTRADA | SAIDA | AJUSTE"
        int quantidade
        datetime data_hora
        string origem "VENDA | REPOSICAO | CONTAGEM"
    }
```

- **Usuario** — estende o usuário do Django; o campo `papel` (`ADMIN` / `FUNCIONARIO`) define as permissões.
- **Categoria** / **Produto** — catálogo, com `preco_venda`, `custo_medio`, `quantidade_estoque` e `estoque_minimo`.
- **Venda** / **ItemVenda** — cabeçalho e itens; `preco_unitario` e `subtotal` são "fotografados" no momento da venda.
- **MovimentacaoEstoque** — *livro-razão* do estoque: toda alteração de quantidade passa por aqui (`ENTRADA` / `SAIDA` / `AJUSTE`), garantindo rastreabilidade.

## Papéis e permissões

- **Administrador/sócio**: faz tudo (cadastra produtos, repõe estoque, vê relatórios).
- **Funcionário**: apenas registra vendas e consulta estoque.

## Regras de negócio centrais

- Toda venda **diminui o estoque automaticamente** (finalizar a venda é uma transação atômica: cria a venda, os itens e as `MovimentacaoEstoque` do tipo `SAIDA`).
- O sistema **não permite estoque negativo** (não vende mais do que tem).
- **Apenas o Administrador** cadastra ou altera produtos.
- A `quantidade_estoque` é sempre derivada das movimentações — nunca editada solta.

## Telas do sistema

1. Login
2. Dashboard (vendas do dia + produtos com pouco estoque)
3. Registrar Venda (tela mais usada)
4. Produtos (cadastro e gestão)
5. Estoque (ver, repor, ajustar)
6. Relatórios (vendas por período)

## Como rodar o projeto

```bash
# 1. Criar e ativar o ambiente virtual
python3 -m venv .venv

# macOS/Linux
source .venv/bin/activate        
# Windows 
 .venv\Scripts\activate        

# 2. Instalar as dependências
pip install -r requirements.txt

# 3. Configurar as variáveis de ambiente
cp .env.example .env
# Edite o .env e gere uma SECRET_KEY nova com:
#   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

# 4. Aplicar as migrations (cria o banco db.sqlite3)
python manage.py migrate

# 5. (Opcional) Criar um usuário administrador
python manage.py createsuperuser

# 6. Rodar o servidor de desenvolvimento
python manage.py runserver
```

Acesse `http://127.0.0.1:8000/`.

## Variáveis de ambiente (`.env`)

O `.env` **não** é versionado (contém segredos). Use o `.env.example` como modelo.

| Variável | Descrição |
|----------|-----------|
| `SECRET_KEY` | chave secreta do Django (obrigatória) |
| `DEBUG` | `True` em desenvolvimento, `False` em produção |

## Fora do escopo do MVP

Leitor de código de barras, QR Code para pagamento, controle por evento/ensaio,
exportar PDF/Excel, gráficos avançados e fechamento de caixa completo.

## Observações

- O banco `db.sqlite3` **não** é versionado — cada ambiente gera o seu com `migrate`.
- O ambiente virtual `.venv/` também não é versionado; recrie-o com os passos acima.
