import type {
  Agent,
  AgentSummary,
  ApiError,
  CsvPreview,
  Execution,
  ExecutionListResponse,
} from "./types";

const BASE_URL = "/api/v1";

async function request<T>(
  path: string,
  options?: RequestInit
): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json", ...options?.headers },
    ...options,
  });
  if (!res.ok) {
    const error: ApiError = await res.json().catch(() => ({
      detail: `Erro ${res.status}: ${res.statusText}`,
    }));
    throw error;
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

export const api = {
  agents: {
    list(): Promise<AgentSummary[]> {
      return request("/agents");
    },
    get(id: string): Promise<Agent> {
      return request(`/agents/${id}`);
    },
    create(data: { name: string; description?: string; file_path: string }): Promise<Agent> {
      return request("/agents", {
        method: "POST",
        body: JSON.stringify(data),
      });
    },
    update(id: string, data: { name?: string; description?: string; file_path?: string }): Promise<Agent> {
      return request(`/agents/${id}`, {
        method: "PATCH",
        body: JSON.stringify(data),
      });
    },
    delete(id: string): Promise<void> {
      return request(`/agents/${id}`, { method: "DELETE" });
    },
  },

  csv: {
    upload(agentId: string, file: File): Promise<CsvPreview & { validation_status: string; validation_errors: string[] }> {
      const formData = new FormData();
      formData.append("csv_file", file);
      return request(`/agents/${agentId}/csv`, {
        method: "POST",
        headers: {},
        body: formData,
      });
    },
    preview(agentId: string): Promise<CsvPreview> {
      return request(`/agents/${agentId}/csv/preview`);
    },
  },

  executions: {
    execute(agentId: string, row: number): Promise<Execution> {
      return request(`/agents/${agentId}/execute`, {
        method: "POST",
        body: JSON.stringify({ row }),
      });
    },
    get(executionId: string): Promise<Execution> {
      return request(`/executions/${executionId}`);
    },
    list(
      agentId: string,
      params?: { status?: string; from?: string; to?: string; limit?: number; offset?: number }
    ): Promise<ExecutionListResponse> {
      const query = new URLSearchParams();
      if (params?.status) query.set("status", params.status);
      if (params?.from) query.set("from", params.from);
      if (params?.to) query.set("to", params.to);
      if (params?.limit) query.set("limit", String(params.limit));
      if (params?.offset) query.set("offset", String(params.offset));
      const qs = query.toString();
      return request(`/agents/${agentId}/executions${qs ? `?${qs}` : ""}`);
    },
  },
};
