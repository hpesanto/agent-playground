"use client";

import { useEffect, useState, use } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import type { Agent, ApiError } from "@/lib/types";
import { ParameterTable } from "@/components/parameter-table";
import { CsvUpload } from "@/components/csv-upload";
import { ExecutionPanel } from "@/components/execution-panel";

export default function AgentDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = use(params);
  const [agent, setAgent] = useState<Agent | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.agents
      .get(id)
      .then(setAgent)
      .catch((err: ApiError) => setError(err.detail || "Erro ao carregar agente"));
  }, [id]);

  function handleCsvUpdate(updatedAgent: Agent) {
    setAgent(updatedAgent);
  }

  if (error) {
    return (
      <div className="rounded border border-red-200 bg-red-50 p-4 text-red-700">
        {error}
      </div>
    );
  }

  if (!agent) {
    return <p className="text-gray-500">Carregando...</p>;
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">{agent.name}</h1>
        <Link
          href={`/agents/${id}/history`}
          className="text-sm text-blue-600 hover:underline"
        >
          Ver Historico
        </Link>
      </div>

      {agent.description && (
        <p className="text-gray-600">{agent.description}</p>
      )}

      <div className="rounded border bg-white p-4 shadow-sm">
        <h2 className="mb-2 text-lg font-semibold">Informacoes</h2>
        <dl className="grid grid-cols-2 gap-2 text-sm">
          <dt className="text-gray-500">Arquivo:</dt>
          <dd className="font-mono">{agent.file_path}</dd>
          <dt className="text-gray-500">Entrypoint:</dt>
          <dd className="font-mono">{agent.entrypoint}()</dd>
        </dl>
      </div>

      <div className="rounded border bg-white p-4 shadow-sm">
        <h2 className="mb-2 text-lg font-semibold">Parametros Detectados</h2>
        <ParameterTable parameters={agent.parameters} />
      </div>

      <div className="rounded border bg-white p-4 shadow-sm">
        <h2 className="mb-2 text-lg font-semibold">Codigo Fonte</h2>
        <pre className="max-h-80 overflow-auto rounded bg-gray-900 p-4 text-sm text-green-400">
          <code>{agent.source_code}</code>
        </pre>
      </div>

      <div className="rounded border bg-white p-4 shadow-sm">
        <h2 className="mb-2 text-lg font-semibold">Arquivo CSV</h2>
        <CsvUpload agent={agent} onUpdate={handleCsvUpdate} />
      </div>

      {agent.csv_file?.validation_status === "valid" && (
        <div className="rounded border bg-white p-4 shadow-sm">
          <h2 className="mb-2 text-lg font-semibold">Execucao</h2>
          <ExecutionPanel agentId={agent.id} csvRowCount={agent.csv_file.row_count} />
        </div>
      )}
    </div>
  );
}
