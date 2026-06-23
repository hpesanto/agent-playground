# Research: Agent Playground

**Date**: 2026-06-23
**Feature**: [spec.md](spec.md)

## R1: Python AST Parsing for Parameter Extraction

**Decision**: Use Python's built-in `ast` module to parse agent source
code and extract function signatures.

**Rationale**: The `ast` module is part of Python's standard library,
requires no external dependencies, and provides reliable parsing of
Python source code including type annotations. It handles all edge
cases (default values, type hints, *args/**kwargs) and reports syntax
errors with line numbers — matching FR-015.

**Alternatives considered**:
- `inspect` module: requires importing the code, which is a security
  risk (arbitrary code execution at parse time). Rejected.
- Regular expressions: fragile, cannot handle nested structures or
  multiline signatures. Rejected.
- `tree-sitter-python`: external dependency, overkill for extracting
  function signatures. Rejected.

**Implementation approach**:
1. `ast.parse(source_code)` to get the AST
2. Walk top-level `ast.FunctionDef` nodes, skip names starting with `_`
3. Take the first public function as entrypoint
4. Extract args from `node.args.args`, map `annotation.id` to
   supported types (`str`, `int`, `float`, `bool`)
5. Extract defaults from `node.args.defaults`
6. Unsupported types default to `str`

## R2: Sandboxed Subprocess Execution

**Decision**: Use `subprocess.run()` with restricted environment,
temporary directory, and timeout enforcement.

**Rationale**: Python's `subprocess` module provides process isolation,
timeout control, and stdout/stderr capture. Combined with a temporary
working directory and restricted PATH, it satisfies FR-011 (isolation)
and FR-010 (60s timeout).

**Alternatives considered**:
- Docker containers: heavy dependency, complex setup for single-tenant
  local tool. Overkill for MVP. Rejected.
- `multiprocessing` module: shares memory space with parent process,
  insufficient isolation. Rejected.
- `RestrictedPython`: only restricts Python builtins, does not prevent
  filesystem access at OS level. Insufficient. Rejected.

**Implementation approach**:
1. Create `tempfile.mkdtemp()` as working directory
2. Write agent source to temp file
3. Generate a runner script that imports the agent function, calls it
   with parameters, captures return value via JSON serialization
4. Execute via `subprocess.run()` with `timeout=60`, `cwd=tempdir`,
   `capture_output=True`, restricted `env`
5. Parse stdout (agent output) separately from return value (serialized
   as JSON on a sentinel-delimited line)
6. Clean up temp directory after execution

## R3: CSV Validation and Parsing

**Decision**: Use Python's built-in `csv` module with manual type
validation against detected parameters.

**Rationale**: The `csv` module handles standard CSV parsing. Type
validation is straightforward — attempt conversion for each cell
value to the expected type. No external dependency needed.

**Alternatives considered**:
- `pandas`: heavy dependency (200MB+), overkill for reading CSVs and
  checking column names. Rejected.
- `polars`: lighter than pandas but still an unnecessary dependency
  for basic CSV operations. Rejected.

**Implementation approach**:
1. Read file with `csv.DictReader`, validate UTF-8 encoding
2. Check header row against agent parameter names (exact match)
3. For type validation: attempt `int()`, `float()`, `bool()` conversion
   on sample rows; flag mismatches
4. Store file metadata (name, size, line count, validation status)

## R4: Local Filesystem Persistence

**Decision**: JSON files for metadata, raw files for .py source and
CSV data.

**Rationale**: The spec assumes local storage without external database
(Assumptions section). JSON files provide human-readable, debuggable
persistence suitable for a single-tenant tool. File-based storage
aligns with the simplicity principle (Artigo VI).

**Alternatives considered**:
- SQLite: viable but adds complexity for a single-tenant MVP. Could be
  considered for future versions if query performance becomes an issue.
- PostgreSQL/MySQL: overkill for local single-user tool. Rejected.

**Storage layout**:
```
data/
├── agents/
│   ├── {agent_id}/
│   │   ├── agent.json          # Metadata + parameters
│   │   ├── source.py           # Immutable copy of agent code
│   │   └── data.csv            # Linked CSV file
│   └── ...
├── executions/
│   ├── {execution_id}.json     # Execution record
│   └── ...
└── index.json                  # Agent index for fast listing
```

## R5: Frontend-Backend Communication

**Decision**: REST API with JSON payloads. Frontend uses `fetch()` API
client. Polling for execution status.

**Rationale**: Constitution mandates REST JSON communication (Artigo I).
For the MVP, polling is simpler than WebSockets and meets the <5s
response requirement.

**Alternatives considered**:
- WebSockets for real-time output streaming: adds complexity for MVP.
  Polling every 1s during execution is sufficient for the <5s target.
  Can be added later.
- GraphQL: unnecessary for a simple CRUD + execute API. Rejected.

**Implementation approach**:
1. Backend exposes RESTful endpoints under `/api/v1/`
2. Frontend `lib/api.ts` wraps fetch calls with error handling
3. During execution: frontend polls `GET /api/v1/executions/{id}`
   every 1s until status changes from `running`
4. CORS configured to allow frontend origin

## R6: Return Value Capture Strategy

**Decision**: Use a runner wrapper script that serializes the function's
return value as JSON on a dedicated output line.

**Rationale**: The agent's stdout must remain uncontaminated by the
return value (per clarification: display separately). A sentinel-based
protocol separates agent stdout from the captured return value.

**Implementation approach**:
1. Runner script calls `result = agent_function(**params)`
2. Agent stdout captured normally via subprocess
3. After execution, runner prints a sentinel line:
   `__AGENT_RETURN__:{json.dumps(result)}`
4. Backend splits subprocess stdout at sentinel, separating agent
   output from return value
5. If return value is not JSON-serializable, capture `repr(result)`
