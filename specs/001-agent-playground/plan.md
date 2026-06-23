# Implementation Plan: Agent Playground

**Branch**: `001-agent-playground` | **Date**: 2026-06-23 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/001-agent-playground/spec.md`

## Summary

Plataforma web para teste de agentes de IA que permite cadastrar agentes
via caminho de arquivo .py, fazer upload de CSV como fonte de dados e
executar agentes por numero de linha. O sistema extrai parametros
automaticamente via AST parsing, valida CSVs contra parametros detectados
e executa agentes em subprocesso isolado com timeout de 60s. Frontend em
Next.js 15 + shadcn/ui, backend em Python FastAPI com persistencia local.

## Technical Context

**Language/Version**: TypeScript 5.x (frontend), Python 3.12+ (backend)

**Primary Dependencies**:
- Frontend: Next.js 15 (App Router), Tailwind CSS 4.x, shadcn/ui
- Backend: FastAPI 0.115+, Pydantic 2.x, uvicorn

**Storage**: Local filesystem (JSON para metadados, arquivos .py e CSV
armazenados no servidor)

**Testing**: pytest (backend — unitarios e integracao), vitest (frontend)

**Target Platform**: Web (Desktop 1920x1080 + Tablet)

**Project Type**: Web application (frontend + backend separados)

**Performance Goals**: <5s para iniciar execucao, <2min para cadastro
de agente, <5s para validacao de CSV

**Constraints**: 10MB CSV max, 500KB codigo max, 60s timeout por
execucao, single-tenant, uma execucao por vez por agente

**Scale/Scope**: Single user, deploy local, interface PT-BR

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principio | Status | Evidencia |
|-----------|--------|-----------|
| I. Separacao Frontend/Backend | ✅ | Frontend Next.js + Backend FastAPI, comunicacao via REST JSON |
| II. Imutabilidade do Codigo | ✅ | FR-003: conteudo do .py armazenado sem modificacao |
| III. CLI Interface Mandate | ✅ | FR-017: todas funcionalidades expostas via CLI com saida JSON |
| IV. Parsing Estruturado | ✅ | FR-001/002: AST parsing da funcao principal, extracao de parametros |
| V. Execucao por Linha | ✅ | FR-007/008/009: execucao por indice de linha com conversao de tipos |
| VI. Simplicity Over Abstraction | ✅ | 2 projetos (frontend/ + backend/), uso direto dos frameworks |
| VII. Test-First | ✅ | Testes unitarios do parser e integracao do fluxo completo obrigatorios |
| VIII. Seguranca por Isolamento | ✅ | FR-011: subprocesso isolado, FR-010: timeout 60s, FR-016/020: limites |
| IX. Observabilidade | ✅ | FR-012: log estruturado por execucao, status tracking no frontend |

**Gate result**: All 9 principles pass. No violations.

## Project Structure

### Documentation (this feature)

```text
specs/001-agent-playground/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── api.md           # REST API contracts
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                  # FastAPI app + CORS
│   ├── api/
│   │   ├── __init__.py
│   │   ├── agents.py            # Agent CRUD endpoints
│   │   ├── csv_files.py         # CSV upload/validation
│   │   └── executions.py        # Execution trigger + history
│   ├── core/
│   │   ├── __init__.py
│   │   ├── parser.py            # Python AST parameter extraction
│   │   ├── executor.py          # Sandboxed subprocess execution
│   │   ├── csv_validator.py     # CSV schema validation
│   │   └── file_reader.py       # .py file reading + validation
│   ├── models/
│   │   ├── __init__.py
│   │   ├── agent.py             # Agent Pydantic schemas
│   │   ├── parameter.py         # Parameter Pydantic schemas
│   │   ├── csv_file.py          # CSV file Pydantic schemas
│   │   └── execution.py         # Execution Pydantic schemas
│   └── storage/
│       ├── __init__.py
│       └── local.py             # JSON file-based persistence
├── tests/
│   ├── unit/
│   │   ├── test_parser.py       # Parser tests (MANDATORY)
│   │   ├── test_csv_validator.py
│   │   └── test_schemas.py      # Pydantic schema tests (MANDATORY)
│   ├── integration/
│   │   └── test_flow.py         # Full flow tests (MANDATORY)
│   └── conftest.py
├── requirements.txt
└── pyproject.toml

frontend/
├── src/
│   ├── app/
│   │   ├── layout.tsx           # Root layout
│   │   ├── page.tsx             # Dashboard (agent list)
│   │   └── agents/
│   │       ├── new/
│   │       │   └── page.tsx     # New agent form (file path input)
│   │       └── [id]/
│   │           ├── page.tsx     # Agent detail + CSV + execution
│   │           └── history/
│   │               └── page.tsx # Execution history
│   ├── components/
│   │   ├── ui/                  # shadcn/ui components
│   │   ├── agent-form.tsx       # Agent creation form
│   │   ├── csv-upload.tsx       # CSV upload + preview
│   │   ├── execution-panel.tsx  # Execution trigger + output display
│   │   ├── parameter-table.tsx  # Detected parameters display
│   │   └── history-table.tsx    # Execution history with filters
│   └── lib/
│       ├── api.ts               # Backend API client
│       └── types.ts             # Shared TypeScript types
├── tailwind.config.ts
├── next.config.ts
└── package.json
```

**Structure Decision**: Web application layout with `frontend/` and
`backend/` directories, matching the constitution's mandated structure
(Artigo I + Artigo VI). Direct usage of FastAPI/Pydantic without ORMs
and shadcn/ui without wrapping layers.

## Complexity Tracking

> No violations detected. Table left empty.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| — | — | — |
