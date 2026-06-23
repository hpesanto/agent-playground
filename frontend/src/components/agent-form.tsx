"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
import type { Agent, ApiError } from "@/lib/types";
import { ParameterTable } from "./parameter-table";

export function AgentForm() {
  const router = useRouter();
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [filePath, setFilePath] = useState("");
  const [preview, setPreview] = useState<Agent | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);

    try {
      const agent = await api.agents.create({
        name,
        description: description || undefined,
        file_path: filePath,
      });
      setPreview(agent);
    } catch (err) {
      const apiErr = err as ApiError;
      setError(apiErr.detail || "Erro ao cadastrar agente");
    } finally {
      setLoading(false);
    }
  }

  if (preview) {
    return (
      <div className="space-y-4">
        <div className="rounded border border-green-200 bg-green-50 p-4">
          <h3 className="font-semibold text-green-800">
            Agente cadastrado com sucesso!
          </h3>
          <p className="mt-1 text-sm text-green-700">
            Funcao principal: <code className="font-mono">{preview.entrypoint}</code>
          </p>
        </div>

        <div>
          <h3 className="mb-2 font-medium">Parametros detectados</h3>
          <ParameterTable parameters={preview.parameters} />
        </div>

        <button
          onClick={() => router.push(`/agents/${preview.id}`)}
          className="rounded bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
        >
          Ir para o agente
        </button>
      </div>
    );
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label htmlFor="name" className="block text-sm font-medium text-gray-700">
          Nome do Agente *
        </label>
        <input
          id="name"
          type="text"
          required
          value={name}
          onChange={(e) => setName(e.target.value)}
          className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
          placeholder="Ex: Meu Agente de Teste"
        />
      </div>

      <div>
        <label htmlFor="description" className="block text-sm font-medium text-gray-700">
          Descricao
        </label>
        <input
          id="description"
          type="text"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
          placeholder="Descricao opcional"
        />
      </div>

      <div>
        <label htmlFor="filePath" className="block text-sm font-medium text-gray-700">
          Caminho do Arquivo .py *
        </label>
        <input
          id="filePath"
          type="text"
          required
          value={filePath}
          onChange={(e) => setFilePath(e.target.value)}
          className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm font-mono focus:border-blue-500 focus:outline-none"
          placeholder="C:\caminho\para\agente.py"
        />
        <p className="mt-1 text-xs text-gray-500">
          Caminho completo do arquivo Python contendo a funcao do agente
        </p>
      </div>

      {error && (
        <div className="rounded border border-red-200 bg-red-50 p-3 text-sm text-red-700">
          {error}
        </div>
      )}

      <button
        type="submit"
        disabled={loading}
        className="rounded bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
      >
        {loading ? "Processando..." : "Cadastrar Agente"}
      </button>
    </form>
  );
}
