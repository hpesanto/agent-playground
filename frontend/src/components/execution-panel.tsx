"use client";

import { useState, useEffect, useRef } from "react";
import { api } from "@/lib/api";
import type { Execution, ApiError } from "@/lib/types";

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

export function ExecutionPanel({
  agentId,
  csvRowCount,
}: {
  agentId: string;
  csvRowCount: number;
}) {
  const [row, setRow] = useState(1);
  const [execution, setExecution] = useState<Execution | null>(null);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(() => {
    return () => {
      if (pollRef.current) clearInterval(pollRef.current);
    };
  }, []);

  async function handleExecute() {
    setError(null);
    setExecution(null);
    setRunning(true);

    try {
      const exec = await api.executions.execute(agentId, row);
      setExecution(exec);

      if (exec.status === "pending" || exec.status === "running") {
        pollRef.current = setInterval(async () => {
          try {
            const updated = await api.executions.get(exec.id);
            setExecution(updated);
            if (updated.status !== "pending" && updated.status !== "running") {
              if (pollRef.current) clearInterval(pollRef.current);
              setRunning(false);
            }
          } catch {
            if (pollRef.current) clearInterval(pollRef.current);
            setRunning(false);
          }
        }, 1000);
      } else {
        setRunning(false);
      }
    } catch (err) {
      const apiErr = err as ApiError;
      setError(apiErr.detail || "Erro ao executar agente");
      setRunning(false);
    }
  }

  return (
    <div className="space-y-4">
      <div className="flex items-end gap-3">
        <div>
          <label className="block text-sm font-medium text-gray-700">
            Numero da Linha
          </label>
          <input
            type="number"
            min={1}
            max={csvRowCount}
            value={row}
            onChange={(e) => setRow(Number(e.target.value))}
            className="mt-1 w-24 rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
          />
          <span className="ml-2 text-xs text-gray-500">
            (1-{csvRowCount})
          </span>
        </div>
        <button
          onClick={handleExecute}
          disabled={running}
          className="rounded bg-green-600 px-4 py-2 text-sm font-medium text-white hover:bg-green-700 disabled:opacity-50"
        >
          {running ? "Executando..." : "Executar"}
        </button>
      </div>

      {error && (
        <div className="rounded border border-red-200 bg-red-50 p-2 text-sm text-red-700">
          {error}
        </div>
      )}

      {execution && (
        <div className="space-y-3 rounded border bg-gray-50 p-4">
          <div className="flex items-center gap-3">
            <span
              className={`rounded px-2 py-0.5 text-xs font-medium ${STATUS_COLORS[execution.status]}`}
            >
              {STATUS_LABELS[execution.status]}
            </span>
            {execution.duration_ms !== null && (
              <span className="text-xs text-gray-500">
                {(execution.duration_ms / 1000).toFixed(2)}s
              </span>
            )}
            {execution.exit_code !== null && (
              <span className="text-xs text-gray-500">
                Exit: {execution.exit_code}
              </span>
            )}
          </div>

          <div className="text-xs text-gray-500">
            Entrada: <code className="font-mono">{JSON.stringify(execution.input_values)}</code>
          </div>

          {execution.return_value !== null && execution.return_value !== undefined && (
            <div>
              <p className="mb-1 text-xs font-medium text-gray-600">Valor de Retorno:</p>
              <pre className="rounded bg-blue-50 border border-blue-200 p-3 text-sm font-mono overflow-auto max-h-40">
                {typeof execution.return_value === "string"
                  ? execution.return_value
                  : JSON.stringify(execution.return_value, null, 2)}
              </pre>
            </div>
          )}

          {execution.stdout && (
            <div>
              <p className="mb-1 text-xs font-medium text-gray-600">stdout:</p>
              <pre className="rounded bg-gray-900 p-3 text-sm text-green-400 overflow-auto max-h-40">
                {execution.stdout}
              </pre>
            </div>
          )}

          {execution.stderr && (
            <div>
              <p className="mb-1 text-xs font-medium text-gray-600">stderr:</p>
              <pre className="rounded bg-gray-900 p-3 text-sm text-red-400 overflow-auto max-h-40">
                {execution.stderr}
              </pre>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
