"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import type { AgentSummary, ApiError } from "@/lib/types";

export default function DashboardPage() {
  const [agents, setAgents] = useState<AgentSummary[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editName, setEditName] = useState("");

  useEffect(() => {
    api.agents
      .list()
      .then(setAgents)
      .catch((err: ApiError) => setError(err.detail || "Erro ao carregar agentes"));
  }, []);

  async function handleDelete(id: string) {
    if (!confirm("Tem certeza que deseja excluir este agente e todo seu historico?")) return;
    try {
      await api.agents.delete(id);
      setAgents(agents.filter((a) => a.id !== id));
    } catch (err) {
      const apiErr = err as ApiError;
      setError(apiErr.detail || "Erro ao excluir agente");
    }
  }

  async function handleSaveEdit(id: string) {
    try {
      await api.agents.update(id, { name: editName });
      setAgents(agents.map((a) => (a.id === id ? { ...a, name: editName } : a)));
      setEditingId(null);
    } catch (err) {
      const apiErr = err as ApiError;
      setError(apiErr.detail || "Erro ao atualizar agente");
    }
  }

  return (
    <div>
      <div className="mb-6 flex items-center justify-between">
        <h1 className="text-2xl font-bold">Dashboard</h1>
        <Link
          href="/agents/new"
          className="rounded bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
        >
          Novo Agente
        </Link>
      </div>

      {error && (
        <div className="mb-4 rounded border border-red-200 bg-red-50 p-3 text-sm text-red-700">
          {error}
        </div>
      )}

      {agents.length === 0 ? (
        <div className="rounded border bg-white p-8 text-center shadow-sm">
          <p className="text-gray-500">Nenhum agente cadastrado ainda.</p>
          <Link
            href="/agents/new"
            className="mt-2 inline-block text-sm text-blue-600 hover:underline"
          >
            Cadastrar primeiro agente
          </Link>
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-sm border border-gray-200 rounded bg-white shadow-sm">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-4 py-3 text-left font-medium text-gray-700">Nome</th>
                <th className="px-4 py-3 text-left font-medium text-gray-700">Entrypoint</th>
                <th className="px-4 py-3 text-left font-medium text-gray-700">Params</th>
                <th className="px-4 py-3 text-left font-medium text-gray-700">CSV</th>
                <th className="px-4 py-3 text-left font-medium text-gray-700">Criado em</th>
                <th className="px-4 py-3 text-left font-medium text-gray-700">Acoes</th>
              </tr>
            </thead>
            <tbody>
              {agents.map((agent) => (
                <tr key={agent.id} className="border-t border-gray-100">
                  <td className="px-4 py-3">
                    {editingId === agent.id ? (
                      <div className="flex gap-1">
                        <input
                          value={editName}
                          onChange={(e) => setEditName(e.target.value)}
                          className="w-40 rounded border px-2 py-1 text-sm"
                          onKeyDown={(e) => e.key === "Enter" && handleSaveEdit(agent.id)}
                        />
                        <button onClick={() => handleSaveEdit(agent.id)} className="text-xs text-green-600">✓</button>
                        <button onClick={() => setEditingId(null)} className="text-xs text-gray-400">✕</button>
                      </div>
                    ) : (
                      <Link href={`/agents/${agent.id}`} className="font-medium text-blue-600 hover:underline">
                        {agent.name}
                      </Link>
                    )}
                  </td>
                  <td className="px-4 py-3 font-mono text-xs">{agent.entrypoint}()</td>
                  <td className="px-4 py-3">{agent.parameter_count}</td>
                  <td className="px-4 py-3">
                    <span className={`rounded px-2 py-0.5 text-xs ${agent.has_csv ? "bg-green-100 text-green-800" : "bg-gray-100 text-gray-600"}`}>
                      {agent.has_csv ? "Vinculado" : "Pendente"}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-xs text-gray-500">
                    {new Date(agent.created_at).toLocaleDateString("pt-BR")}
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex gap-2">
                      <button
                        onClick={() => { setEditingId(agent.id); setEditName(agent.name); }}
                        className="text-xs text-gray-600 hover:text-blue-600"
                      >
                        Editar
                      </button>
                      <button
                        onClick={() => handleDelete(agent.id)}
                        className="text-xs text-gray-600 hover:text-red-600"
                      >
                        Excluir
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
