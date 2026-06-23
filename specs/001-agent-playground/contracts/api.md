# API Contracts: Agent Playground

**Base URL**: `http://localhost:8000/api/v1`
**Format**: JSON
**Date**: 2026-06-23

## Agents

### POST /agents

Register a new agent by providing a .py file path.

**Request**:
```json
{
  "name": "string (required)",
  "description": "string (optional)",
  "file_path": "string (required, absolute path to .py file)"
}
```

**Response 201**:
```json
{
  "id": "uuid",
  "name": "string",
  "description": "string | null",
  "file_path": "string",
  "entrypoint": "string",
  "parameters": [
    {
      "name": "string",
      "type": "str | int | float | bool",
      "default_value": "any | null",
      "position": 0
    }
  ],
  "csv_file": null,
  "created_at": "ISO 8601",
  "updated_at": "ISO 8601"
}
```

**Response 400**: File not found, not .py, exceeds 500KB, no public
function, or syntax error.
```json
{
  "detail": "string (error message in PT-BR)",
  "errors": [
    {
      "type": "file_not_found | invalid_extension | file_too_large | no_public_function | syntax_error",
      "message": "string",
      "line": "int | null (for syntax errors)"
    }
  ]
}
```

### GET /agents

List all registered agents.

**Response 200**:
```json
[
  {
    "id": "uuid",
    "name": "string",
    "description": "string | null",
    "entrypoint": "string",
    "parameter_count": 3,
    "has_csv": true,
    "created_at": "ISO 8601"
  }
]
```

### GET /agents/{agent_id}

Get full agent details including parameters and CSV info.

**Response 200**: Same as POST /agents response 201.

**Response 404**: Agent not found.

### PATCH /agents/{agent_id}

Update agent name, description, or file path.

**Request**:
```json
{
  "name": "string (optional)",
  "description": "string (optional)",
  "file_path": "string (optional, triggers re-parse)"
}
```

**Response 200**: Updated agent object.

**Response 400**: Same validation errors as POST.

### DELETE /agents/{agent_id}

Delete agent and all associated data (CSV, executions).

**Response 204**: No content.

**Response 404**: Agent not found.

## CSV Files

### POST /agents/{agent_id}/csv

Upload CSV file for an agent.

**Request**: `multipart/form-data` with file field `csv_file`.

**Response 200**:
```json
{
  "filename": "string",
  "size_bytes": 1024,
  "row_count": 100,
  "columns": ["param1", "param2"],
  "validation_status": "valid",
  "validation_errors": [],
  "preview": [
    {"param1": "value1", "param2": "42"},
    {"param1": "value2", "param2": "15"}
  ],
  "uploaded_at": "ISO 8601"
}
```

Preview contains up to 5 rows.

**Response 400**: File too large (>10MB), invalid encoding, or column
mismatch.
```json
{
  "detail": "string",
  "errors": [
    {
      "type": "file_too_large | invalid_encoding | missing_columns | extra_columns",
      "message": "string",
      "expected_columns": ["param1", "param2"],
      "actual_columns": ["col1", "col2"]
    }
  ]
}
```

### GET /agents/{agent_id}/csv/preview

Get CSV preview (first 5 rows).

**Response 200**:
```json
{
  "columns": ["param1", "param2"],
  "rows": [
    {"param1": "value1", "param2": "42"}
  ],
  "total_rows": 100
}
```

## Executions

### POST /agents/{agent_id}/execute

Execute agent with a specific CSV row.

**Request**:
```json
{
  "row": 3
}
```

**Response 202** (accepted, execution started):
```json
{
  "id": "uuid",
  "agent_id": "uuid",
  "csv_row": 3,
  "input_values": {"param1": "value1", "param2": 42},
  "status": "pending",
  "started_at": "ISO 8601"
}
```

**Response 400**: No CSV linked, row out of range.

**Response 409**: Another execution is already running for this agent.

### GET /executions/{execution_id}

Get execution status and results (used for polling).

**Response 200**:
```json
{
  "id": "uuid",
  "agent_id": "uuid",
  "csv_row": 3,
  "input_values": {"param1": "value1", "param2": 42},
  "status": "completed",
  "stdout": "string",
  "stderr": "string",
  "exit_code": 0,
  "return_value": {"result": "data"},
  "duration_ms": 1523,
  "started_at": "ISO 8601",
  "completed_at": "ISO 8601"
}
```

### GET /agents/{agent_id}/executions

List execution history for an agent.

**Query parameters**:
- `status` (optional): filter by status
- `from` (optional): ISO 8601 start date filter
- `to` (optional): ISO 8601 end date filter
- `limit` (optional, default 50): max results
- `offset` (optional, default 0): pagination offset

**Response 200**:
```json
{
  "items": [
    {
      "id": "uuid",
      "csv_row": 3,
      "status": "completed",
      "duration_ms": 1523,
      "started_at": "ISO 8601"
    }
  ],
  "total": 42,
  "limit": 50,
  "offset": 0
}
```

## CLI Interface

All endpoints are also accessible via CLI. Output format is JSON.

```
# List agents
python -m app.cli list-agents

# Register agent
python -m app.cli register --name "My Agent" --file /path/to/agent.py

# Validate CSV
python -m app.cli validate-csv --agent-id <uuid> --file /path/to/data.csv

# Execute agent
python -m app.cli execute --agent-id <uuid> --row 3

# View execution history
python -m app.cli history --agent-id <uuid>
```

All commands output JSON to stdout, errors to stderr.
