"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { Execution, ExecutionSummary, ExecutionListResponse, ApiError } from "@/lib/types";

const STATUS_LABELS: Record<string, string> = {
  pending: "Pendente",
  running: "Rodando",
  completed: "Concluido",
  error: "Erro",
  timeout: "Timeout",
};

const STATUS_COLORS: Record<string, string> = {
  pending: "bg-yellow-100 text-yellow-800",
  running: "bg-blue-100 text-blue-800",
  completed: "bg-green-100 text-green-800",
  error: "bg-red-100 text-red-800",
  timeout: "bg-orange-100 text-orange-800",
};

export function HistoryTable({ agentId }: { agentId: string }) {
  const [data, setData] = useState<ExecutionListResponse | null>(null);
  const [expandedId, setExpandedId] = useState<string | null>(null);
  const [expandedExec, setExpandedExec] = useState<Execution | null>(null);
  const [statusFilter, setStatusFilter] = useState("");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.executions
      .list(agentId, { status: statusFilter || undefined, limit: 50 })
      .then(setData)
      .catch((err: ApiError) => setError(err.detail || "Erro ao carregar historico"));
  }, [agentId, statusFilter]);

  async function toggleExpand(id: string) {
    if (expandedId === id) {
      setExpandedId(null);
      setExpandedExec(null);
      return;
    }
    try {
      const exec = await api.executions.get(id);
      setExpandedId(id);
      setExpandedExec(exec);
    } catch (err) {
      const apiErr = err as ApiError;
      setError(apiErr.detail || "Erro ao carregar detalhes");
    }
  }

  if (error) {
    return <div className="text-sm text-red-600">{error}</div>;
  }

  if (!data) {
    return <p className="text-sm text-gray-500">Carregando...</p>;
  }

  return (
    <div className="space-y-3">
      <div className="flex items-center gap-3">
        <label className="text-sm text-gray-600">Filtrar por status:</label>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="rounded border border-gray-300 px-2 py-1 text-sm"
        >
          <option value="">Todos</option>
          <option value="completed">Concluido</option>
          <option value="error">Erro</option>
          <option value="timeout">Timeout</option>
        </select>
        <span className="text-xs text-gray-500">{data.total} execucoes</span>
      </div>

      {data.items.length === 0 ? (
        <p className="text-sm text-gray-500">Nenhuma execucao encontrada.</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-sm border border-gray-200 rounded">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-3 py-2 text-left font-medium text-gray-700">Data</th>
                <th className="px-3 py-2 text-left font-medium text-gray-700">Linha</th>
                <th className="px-3 py-2 text-left font-medium text-gray-700">Status</th>
                <th className="px-3 py-2 text-left font-medium text-gray-700">Duracao</th>
                <th className="px-3 py-2 text-left font-medium text-gray-700"></th>
              </tr>
            </thead>
            <tbody>
              {data.items.map((item) => (
                <>
                  <tr key={item.id} className="border-t border-gray-100 cursor-pointer hover:bg-gray-50" onClick={() => toggleExpand(item.id)}>
                    <td className="px-3 py-2 text-xs">{new Date(item.started_at).toLocaleString("pt-BR")}</td>
                    <td className="px-3 py-2">{item.csv_row}</td>
                    <td className="px-3 py-2">
                      <span className={`rounded px-2 py-0.5 text-xs font-medium ${STATUS_COLORS[item.status]}`}>
                        {STATUS_LABELS[item.status]}
                      </span>
                    </td>
                    <td className="px-3 py-2 text-xs">{item.duration_ms !== null ? `${(item.duration_ms / 1000).toFixed(2)}s` : "—"}</td>
                    <td className="px-3 py-2 text-xs text-blue-600">{expandedId === item.id ? "▲" : "▼"}</td>
                  </tr>
                  {expandedId === item.id && expandedExec && (
                    <tr key={`${item.id}-detail`}>
                      <td colSpan={5} className="px-3 py-3 bg-gray-50">
                        <div className="space-y-2 text-xs">
                          <div><strong>Entrada:</strong> <code className="font-mono">{JSON.stringify(expandedExec.input_values)}</code></div>
                          {expandedExec.return_value !== null && expandedExec.return_value !== undefined && (
                            <div>
                              <strong>Retorno:</strong>
                              <pre className="mt-1 rounded bg-blue-50 p-2 font-mono overflow-auto max-h-32">{typeof expandedExec.return_value === "string" ? expandedExec.return_value : JSON.stringify(expandedExec.return_value, null, 2)}</pre>
                            </div>
                          )}
                          {expandedExec.stdout && (
                            <div>
                              <strong>stdout:</strong>
                              <pre className="mt-1 rounded bg-gray-900 p-2 text-green-400 font-mono overflow-auto max-h-32">{expandedExec.stdout}</pre>
                            </div>
                          )}
                          {expandedExec.stderr && (
                            <div>
                              <strong>stderr:</strong>
                              <pre className="mt-1 rounded bg-gray-900 p-2 text-red-400 font-mono overflow-auto max-h-32">{expandedExec.stderr}</pre>
                            </div>
                          )}
                        </div>
                      </td>
                    </tr>
                  )}
                </>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
