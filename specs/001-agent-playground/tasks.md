# Tasks: Agent Playground

**Input**: Design documents from `specs/001-agent-playground/`

**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/api.md, quickstart.md

**Tests**: Included — Constitution Artigo VII mandates parser unit tests, Pydantic schema tests, and integration tests for the full flow.

**Organization**: Tasks grouped by user story to enable independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3, US4, US5)
- Exact file paths included in descriptions

## Path Conventions

- **Backend**: `backend/app/`, `backend/tests/`
- **Frontend**: `frontend/src/`
- Paths based on plan.md project structure

---

## Phase 1: Setup

**Purpose**: Project initialization and dependency configuration

- [x] T001 Create backend project structure: `backend/app/{__init__,main}.py`, `backend/app/{api,core,models,storage}/__init__.py`, `backend/tests/{unit,integration}/`, `backend/tests/conftest.py`
- [x] T002 Create frontend project structure: initialize Next.js 15 app with App Router in `frontend/`, configure TypeScript, Tailwind CSS 4.x
- [x] T003 [P] Configure backend dependencies in `backend/requirements.txt` and `backend/pyproject.toml` (fastapi, uvicorn, pydantic, pytest)
- [x] T004 [P] Configure frontend dependencies and install shadcn/ui base components in `frontend/`

**Checkpoint**: Both projects initialize and run without errors.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story

**CRITICAL**: No user story work can begin until this phase is complete.

- [x] T005 Implement Agent Pydantic schema in `backend/app/models/agent.py` (fields: id, name, description, file_path, source_code, entrypoint, parameters, csv_file, created_at, updated_at)
- [x] T006 [P] Implement Parameter Pydantic schema in `backend/app/models/parameter.py` (fields: name, type enum, default_value, position)
- [x] T007 [P] Implement CsvFile Pydantic schema in `backend/app/models/csv_file.py` (fields: filename, stored_path, size_bytes, row_count, columns, validation_status, validation_errors, uploaded_at)
- [x] T008 [P] Implement Execution Pydantic schema in `backend/app/models/execution.py` (fields: id, agent_id, csv_row, input_values, status enum, stdout, stderr, exit_code, return_value, duration_ms, started_at, completed_at)
- [x] T009 Unit tests for all Pydantic schemas (MANDATORY) in `backend/tests/unit/test_schemas.py` — validate field types, defaults, enum values, serialization
- [x] T010 Implement local filesystem storage layer in `backend/app/storage/local.py` — CRUD operations for agents and executions using JSON files under `data/` directory
- [x] T011 [P] Configure FastAPI app with CORS in `backend/app/main.py` — mount API router, allow frontend origin
- [x] T012 [P] Create shared TypeScript types in `frontend/src/lib/types.ts` — Agent, Parameter, CsvFile, Execution interfaces matching Pydantic schemas
- [x] T013 [P] Create API client in `frontend/src/lib/api.ts` — fetch wrapper with base URL, error handling, typed responses
- [x] T014 Create root layout in `frontend/src/app/layout.tsx` — PT-BR lang, global styles, navigation header

**Checkpoint**: Backend starts with `uvicorn`, frontend starts with `npm run dev`, storage layer reads/writes JSON. User story implementation can now begin.

---

## Phase 3: User Story 1 - Cadastro de Agente via Arquivo (Priority: P1)

**Goal**: User provides a .py file path, system scans it, extracts parameters, and registers the agent.

**Independent Test**: Inform a .py file path with a typed function, verify parameters are detected and displayed correctly.

### Tests for User Story 1

> **Write these tests FIRST, ensure they FAIL before implementation**

- [x] T015 [P] [US1] Unit tests for Python AST parser (MANDATORY) in `backend/tests/unit/test_parser.py` — test: single function extraction, multiple functions (first public wins), default values, all 4 native types, unsupported types default to str, no public function error, syntax error with line number
- [x] T016 [P] [US1] Unit tests for file reader in `backend/tests/unit/test_file_reader.py` — test: valid .py file, file not found, non-.py extension, file exceeds 500KB, unreadable file

### Implementation for User Story 1

- [x] T017 [P] [US1] Implement file reader and validation in `backend/app/core/file_reader.py` — read .py file from path, validate: exists, .py extension, <= 500KB, readable
- [x] T018 [US1] Implement Python AST parser in `backend/app/core/parser.py` — parse source with `ast.parse()`, find first public FunctionDef, extract parameter names/types/defaults, map annotations to supported types
- [x] T019 [US1] Implement agent registration endpoint POST /agents in `backend/app/api/agents.py` — accept name + file_path, read file, parse parameters, store agent with immutable source copy
- [x] T020 [US1] Implement agent detail endpoint GET /agents/{agent_id} in `backend/app/api/agents.py` — return full agent with parameters and CSV info
- [x] T021 [US1] Create parameter table component in `frontend/src/components/parameter-table.tsx` — display name, type, default value for each detected parameter
- [x] T022 [US1] Create agent form component in `frontend/src/components/agent-form.tsx` — inputs for name, description, file path; submit calls POST /agents; display detected parameters for confirmation
- [x] T023 [US1] Create new agent page in `frontend/src/app/agents/new/page.tsx` — render agent-form, handle registration flow, redirect to agent detail on success
- [x] T024 [US1] Create agent detail page (base) in `frontend/src/app/agents/[id]/page.tsx` — fetch agent by ID, display name, description, file path, source code, parameter table

**Checkpoint**: User can register an agent via file path and see detected parameters. Agent detail page shows stored code and parameters.

---

## Phase 4: User Story 2 - Upload e Validacao de CSV (Priority: P1)

**Goal**: User uploads a CSV file, system validates columns against agent parameters and shows preview.

**Independent Test**: Upload a CSV for a registered agent, verify column validation and 5-row preview display.

### Tests for User Story 2

- [x] T025 [P] [US2] Unit tests for CSV validator in `backend/tests/unit/test_csv_validator.py` — test: valid CSV match, missing columns, extra columns, encoding validation, file size > 10MB rejection, empty CSV, type conversion checks

### Implementation for User Story 2

- [x] T026 [US2] Implement CSV validation logic in `backend/app/core/csv_validator.py` — read CSV with DictReader, validate UTF-8 encoding, check size <= 10MB, match columns to agent parameters, generate preview (first 5 rows)
- [x] T027 [US2] Implement CSV upload endpoint POST /agents/{agent_id}/csv in `backend/app/api/csv_files.py` — accept multipart file upload, validate, store CSV, return preview and validation status
- [x] T028 [US2] Implement CSV preview endpoint GET /agents/{agent_id}/csv/preview in `backend/app/api/csv_files.py` — return columns, first 5 rows, total row count
- [x] T029 [US2] Create CSV upload component in `frontend/src/components/csv-upload.tsx` — file input, upload progress, preview table (5 rows), validation errors with red highlights, suggested header on mismatch
- [x] T030 [US2] Integrate CSV upload section into agent detail page in `frontend/src/app/agents/[id]/page.tsx` — add CSV upload below parameters, show preview when CSV is linked

**Checkpoint**: User can upload CSV, see validation results and preview. Invalid CSVs show clear error messages with expected columns.

---

## Phase 5: User Story 3 - Execucao Simplificada por Linha (Priority: P1)

**Goal**: User executes agent by row number, sees stdout/stderr/return value and execution status in real time.

**Independent Test**: Execute an agent with a specific CSV row, verify output display with status transitions and return value.

### Implementation for User Story 3

- [x] T031 [US3] Implement sandboxed subprocess executor in `backend/app/core/executor.py` — create temp dir, write runner script, execute via subprocess.run() with timeout=60s, capture stdout/stderr/return value using sentinel protocol, enforce single execution per agent
- [x] T032 [US3] Implement execution trigger endpoint POST /agents/{agent_id}/execute in `backend/app/api/executions.py` — accept row number, validate CSV linked and row in range, check no running execution (409 if busy), launch execution, return 202 with execution ID
- [x] T033 [US3] Implement execution status endpoint GET /executions/{execution_id} in `backend/app/api/executions.py` — return full execution record (status, stdout, stderr, exit_code, return_value, duration)
- [x] T034 [US3] Create execution panel component in `frontend/src/components/execution-panel.tsx` — row number input, execute button (disabled during execution), status indicator (pending/running/completed/error/timeout), stdout display, stderr display, return value display (separate section), duration timer
- [x] T035 [US3] Integrate execution panel into agent detail page in `frontend/src/app/agents/[id]/page.tsx` — add execution section below CSV (visible only when CSV is linked), poll GET /executions/{id} every 1s during execution
- [x] T036 [US3] Integration test for full flow (MANDATORY) in `backend/tests/integration/test_flow.py` — test complete cycle: register agent via file path → upload CSV → execute by row → verify stdout, stderr, return value, exit code, status transitions, timeout enforcement

**Checkpoint**: Full MVP flow works: register agent → upload CSV → execute by row → see results. Timeout enforcement at 60s verified.

---

## Phase 6: User Story 4 - Historico de Execucoes (Priority: P2)

**Goal**: User views execution history with filters and can expand entries to see full output.

**Independent Test**: Execute agent multiple times, verify history list with filters and expandable details.

- [x] T037 [US4] Implement execution history endpoint GET /agents/{agent_id}/executions in `backend/app/api/executions.py` — list executions in reverse chronological order, support filters: status, from/to dates, pagination (limit/offset)
- [x] T038 [US4] Create history table component in `frontend/src/components/history-table.tsx` — sortable table with columns: timestamp, row, status, duration; expandable rows showing full stdout/stderr/return value; filter controls for status and date range
- [x] T039 [US4] Create execution history page in `frontend/src/app/agents/[id]/history/page.tsx` — render history table, link from agent detail page

**Checkpoint**: Execution history visible with filters. Expanding a record shows full output.

---

## Phase 7: User Story 5 - Gerenciamento de Multiplos Agentes (Priority: P2)

**Goal**: User manages multiple agents from a centralized dashboard with edit, update, and delete capabilities.

**Independent Test**: Register multiple agents, verify dashboard list, edit name, update file path (re-parse), delete agent.

- [x] T040 [US5] Implement agent list endpoint GET /agents in `backend/app/api/agents.py` — return all agents with summary (id, name, description, entrypoint, parameter_count, has_csv, created_at)
- [x] T041 [US5] Implement agent update endpoint PATCH /agents/{agent_id} in `backend/app/api/agents.py` — update name/description (simple), update file_path (triggers re-parse + CSV re-validation), preserve execution history (FR-019)
- [x] T042 [US5] Implement agent delete endpoint DELETE /agents/{agent_id} in `backend/app/api/agents.py` — remove agent, stored source, CSV, and all execution records; return 204
- [x] T043 [US5] Create dashboard page in `frontend/src/app/page.tsx` — list all agents with name, creation date, CSV status; link to agent detail; "Novo Agente" button linking to /agents/new
- [x] T044 [US5] Add edit and delete actions to dashboard in `frontend/src/app/page.tsx` — inline edit for name/description, delete confirmation dialog, update file path with re-parse feedback

**Checkpoint**: Dashboard lists all agents. Users can edit, update code, and delete agents. History preserved on code update.

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: CLI interface, error messages, and validation

- [x] T045 [P] Implement CLI interface in `backend/app/cli/commands.py` — commands: list-agents, register, validate-csv, execute, history; all output JSON to stdout, errors to stderr
- [x] T046 [P] Add PT-BR error messages across all API endpoints and validation functions
- [x] T047 [P] Responsive layout testing and adjustments for desktop (1920x1080) and tablet viewports
- [x] T048 Run quickstart.md validation scenarios end-to-end (all 7 scenarios + error handling)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion — BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational phase
- **User Story 2 (Phase 4)**: Depends on Foundational phase (can run parallel to US1 on backend, but frontend integrates into US1's agent detail page)
- **User Story 3 (Phase 5)**: Depends on US1 (needs agent) and US2 (needs CSV)
- **User Story 4 (Phase 6)**: Depends on US3 (needs executions to display)
- **User Story 5 (Phase 7)**: Depends on US1 (needs agents to manage), can start backend tasks after Foundational
- **Polish (Phase 8)**: Depends on all user stories being complete

### User Story Dependencies

- **US1 (P1)**: After Foundational — no story dependencies
- **US2 (P1)**: After Foundational — frontend depends on US1 agent detail page existing
- **US3 (P1)**: After US1 + US2 — needs registered agent with linked CSV
- **US4 (P2)**: After US3 — needs execution records to display
- **US5 (P2)**: After US1 — needs agents to manage; can overlap with US2/US3 on backend

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Models before services
- Services before endpoints
- Backend before frontend (for the same feature)
- Core implementation before integration

### Parallel Opportunities

- T003 + T004: Backend and frontend dependency setup
- T006 + T007 + T008: Parameter, CsvFile, Execution schemas
- T010 + T011 + T012 + T013: Storage, FastAPI, types, API client
- T015 + T016: Parser and file reader tests
- T017 + T021 + T022: File reader, parameter table, agent form
- T025 + backend US2 tasks alongside US1 frontend tasks
- T045 + T046 + T047: CLI, i18n, responsive layout

---

## Implementation Strategy

### MVP First (User Stories 1 + 2 + 3)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL — blocks all stories)
3. Complete Phase 3: User Story 1 (agent registration)
4. Complete Phase 4: User Story 2 (CSV upload)
5. Complete Phase 5: User Story 3 (execution)
6. **STOP and VALIDATE**: Run quickstart scenarios 1-4
7. MVP is deployable at this point

### Incremental Delivery

1. Setup + Foundational → Foundation ready
2. US1 → Agent registration works → Validate scenario 1
3. US2 → CSV upload works → Validate scenario 2
4. US3 → Execution works → Validate scenarios 3-4 (MVP!)
5. US4 → History works → Validate scenario 5
6. US5 → Dashboard works → Validate scenario 6
7. Polish → CLI + i18n → Validate scenario 7 + error handling

---

## Notes

- [P] tasks = different files, no dependencies on incomplete tasks
- [Story] label maps task to specific user story for traceability
- Constitution mandates: parser tests (T015), schema tests (T009), integration tests (T036)
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
