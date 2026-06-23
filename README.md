# Agent Playground

Plataforma web para teste e execucao parametrizada de agentes de IA baseados em Python. Cadastre agentes informando um arquivo `.py`, faca upload de um CSV com dados de entrada e execute o agente por numero de linha.

## Como funciona

1. **Cadastro** — Informe o caminho de um arquivo `.py`. O sistema analisa o codigo via AST, detecta a funcao principal e extrai os parametros (nome, tipo, valor padrao).
2. **CSV** — Faca upload de um CSV cujas colunas correspondam aos parametros detectados. O sistema valida o esquema e exibe uma previa.
3. **Execucao** — Informe o numero da linha do CSV. O sistema converte os valores, executa o agente em subprocesso isolado (timeout 60s) e exibe stdout, stderr e o valor de retorno.

## Stack

| Camada | Tecnologia |
|--------|------------|
| Frontend | Next.js 15 (App Router), TypeScript, Tailwind CSS 4 |
| Backend | Python 3.12+, FastAPI, Pydantic 2 |
| Persistencia | Filesystem local (JSON + arquivos) |

## Quickstart

### Backend

```bash
cd backend
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Acesse `http://localhost:3000`. O frontend faz proxy das chamadas `/api/*` para o backend em `localhost:8000`.

### CLI

Todas as funcionalidades tambem estao disponiveis via linha de comando:

```bash
cd backend

# Cadastrar agente
python -m app.cli register --name "Meu Agente" --file /caminho/agente.py

# Listar agentes
python -m app.cli list-agents

# Validar CSV
python -m app.cli validate-csv --agent-id <uuid> --file /caminho/dados.csv

# Executar por linha
python -m app.cli execute --agent-id <uuid> --row 1

# Historico
python -m app.cli history --agent-id <uuid>
```

Saida sempre em JSON.

## Testes

```bash
cd backend
pip install pytest httpx
python -m pytest tests/ -v
```

47 testes cobrindo:
- Schemas Pydantic (15 testes)
- Parser AST de parametros (11 testes)
- Leitor de arquivo .py (5 testes)
- Validador de CSV (7 testes)
- Fluxo completo de integracao (9 testes)

## API

Base URL: `http://localhost:8000/api/v1`

| Metodo | Endpoint | Descricao |
|--------|----------|-----------|
| POST | `/agents` | Cadastrar agente (name + file_path) |
| GET | `/agents` | Listar agentes |
| GET | `/agents/{id}` | Detalhes do agente |
| PATCH | `/agents/{id}` | Atualizar agente |
| DELETE | `/agents/{id}` | Excluir agente |
| POST | `/agents/{id}/csv` | Upload de CSV (multipart) |
| GET | `/agents/{id}/csv/preview` | Previa do CSV (5 linhas) |
| POST | `/agents/{id}/execute` | Executar por linha `{"row": N}` |
| GET | `/executions/{id}` | Status/resultado da execucao |
| GET | `/agents/{id}/executions` | Historico de execucoes |

Documentacao completa em [specs/001-agent-playground/contracts/api.md](specs/001-agent-playground/contracts/api.md).

## Estrutura do Projeto

```
agent-playground/
├── backend/
│   ├── app/
│   │   ├── api/          # Endpoints FastAPI
│   │   ├── core/         # Parser, executor, validador
│   │   ├── models/       # Schemas Pydantic
│   │   ├── storage/      # Persistencia local (JSON)
│   │   └── cli/          # Interface de linha de comando
│   └── tests/
├── frontend/
│   └── src/
│       ├── app/          # Pages (App Router)
│       ├── components/   # Componentes React
│       └── lib/          # API client + tipos
└── specs/                # Especificacoes e design
```

## Licenca

MIT
