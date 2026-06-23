export type ParameterType = "str" | "int" | "float" | "bool";

export interface Parameter {
  name: string;
  type: ParameterType;
  default_value: unknown;
  position: number;
}

export interface CsvFile {
  filename: string;
  stored_path: string;
  size_bytes: number;
  row_count: number;
  columns: string[];
  validation_status: "valid" | "invalid" | "pending";
  validation_errors: string[];
  uploaded_at: string;
}

export interface Agent {
  id: string;
  name: string;
  description: string | null;
  file_path: string;
  source_code: string;
  entrypoint: string;
  parameters: Parameter[];
  csv_file: CsvFile | null;
  created_at: string;
  updated_at: string;
}

export interface AgentSummary {
  id: string;
  name: string;
  description: string | null;
  entrypoint: string;
  parameter_count: number;
  has_csv: boolean;
  created_at: string;
}

export type ExecutionStatus =
  | "pending"
  | "running"
  | "completed"
  | "error"
  | "timeout";

export interface Execution {
  id: string;
  agent_id: string;
  csv_row: number;
  input_values: Record<string, unknown>;
  status: ExecutionStatus;
  stdout: string | null;
  stderr: string | null;
  exit_code: number | null;
  return_value: unknown;
  duration_ms: number | null;
  started_at: string;
  completed_at: string | null;
}

export interface ExecutionSummary {
  id: string;
  csv_row: number;
  status: ExecutionStatus;
  duration_ms: number | null;
  started_at: string;
}

export interface ExecutionListResponse {
  items: ExecutionSummary[];
  total: number;
  limit: number;
  offset: number;
}

export interface CsvPreview {
  columns: string[];
  rows: Record<string, string>[];
  total_rows: number;
}

export interface ApiError {
  detail: string;
  errors?: Array<{
    type: string;
    message: string;
    line?: number;
    expected_columns?: string[];
    actual_columns?: string[];
  }>;
}
