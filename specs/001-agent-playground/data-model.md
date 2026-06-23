# Data Model: Agent Playground

**Date**: 2026-06-23
**Source**: [spec.md](spec.md)

## Entities

### Agent

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| id | string (UUID) | yes | Unique identifier, auto-generated |
| name | string | yes | User-defined display name |
| description | string | no | Optional description |
| file_path | string | yes | Original .py file path provided by user |
| source_code | string | yes | Immutable copy of file content at registration |
| entrypoint | string | yes | Name of the detected main function |
| parameters | Parameter[] | yes | Extracted parameter list |
| csv_file | CsvFile | no | Linked CSV file (null if not uploaded) |
| created_at | datetime | yes | Registration timestamp (ISO 8601) |
| updated_at | datetime | yes | Last modification timestamp |

**Identity rule**: `id` is the unique key. `name` is user-facing but
not enforced as unique (agents are identified by UUID internally).

**Lifecycle**:
```
Created → CSV Linked → Ready (can execute)
                     ↑
          CSV Replaced / Code Updated → Re-validated
```

### Parameter

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| name | string | yes | Parameter name from function signature |
| type | enum | yes | One of: `str`, `int`, `float`, `bool` |
| default_value | any | no | Default value if present in signature |
| position | int | yes | Order in function signature (0-indexed) |

**Supported types**: `str`, `int`, `float`, `bool`. Unsupported
annotations (e.g., `list`, `dict`, `Any`) default to `str`.
Parameters without type annotation default to `str`.

### CsvFile

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| filename | string | yes | Original upload filename |
| stored_path | string | yes | Server-side storage path |
| size_bytes | int | yes | File size in bytes |
| row_count | int | yes | Number of data rows (excluding header) |
| columns | string[] | yes | Header column names |
| validation_status | enum | yes | `valid`, `invalid`, `pending` |
| validation_errors | string[] | no | List of validation error messages |
| uploaded_at | datetime | yes | Upload timestamp |

**Validation rules**:
- Size <= 10MB (10,485,760 bytes)
- Encoding: UTF-8
- Columns must match agent parameter names exactly (order-independent)
- Column count must equal parameter count

### Execution

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| id | string (UUID) | yes | Unique execution identifier |
| agent_id | string (UUID) | yes | Reference to executing agent |
| csv_row | int | yes | 1-indexed row number from CSV |
| input_values | dict | yes | Key-value pairs sent to agent function |
| status | enum | yes | `pending`, `running`, `completed`, `error`, `timeout` |
| stdout | string | no | Captured standard output |
| stderr | string | no | Captured standard error |
| exit_code | int | no | Process exit code |
| return_value | any | no | Function return value (JSON-serialized) |
| duration_ms | int | no | Execution duration in milliseconds |
| started_at | datetime | yes | Execution start timestamp |
| completed_at | datetime | no | Execution end timestamp |

**State transitions**:
```
pending → running → completed (exit_code == 0)
                  → error     (exit_code != 0 or exception)
                  → timeout   (exceeded 60s)
```

## Relationships

```
Agent 1 ──── * Parameter     (composition: parameters belong to agent)
Agent 1 ──── 0..1 CsvFile    (one CSV per agent, replaceable)
Agent 1 ──── * Execution     (history preserved on code update)
Execution * ──── 1 Agent     (each execution references one agent)
```

## Storage Schema (JSON)

### agents/{agent_id}/agent.json

```json
{
  "id": "uuid",
  "name": "string",
  "description": "string | null",
  "file_path": "/path/to/original.py",
  "entrypoint": "function_name",
  "parameters": [
    {
      "name": "param1",
      "type": "str",
      "default_value": null,
      "position": 0
    }
  ],
  "csv_file": {
    "filename": "data.csv",
    "stored_path": "data/agents/{id}/data.csv",
    "size_bytes": 1024,
    "row_count": 100,
    "columns": ["param1", "param2"],
    "validation_status": "valid",
    "validation_errors": [],
    "uploaded_at": "2026-06-23T10:00:00Z"
  },
  "created_at": "2026-06-23T10:00:00Z",
  "updated_at": "2026-06-23T10:00:00Z"
}
```

### executions/{execution_id}.json

```json
{
  "id": "uuid",
  "agent_id": "uuid",
  "csv_row": 3,
  "input_values": {"param1": "value1", "param2": 42},
  "status": "completed",
  "stdout": "output text",
  "stderr": "",
  "exit_code": 0,
  "return_value": {"result": "data"},
  "duration_ms": 1523,
  "started_at": "2026-06-23T10:05:00Z",
  "completed_at": "2026-06-23T10:05:01.523Z"
}
```
