"use client";

import { useRef, useState } from "react";
import { api } from "@/lib/api";
import type { Agent, ApiError } from "@/lib/types";

export function CsvUpload({
  agent,
  onUpdate,
}: {
  agent: Agent;
  onUpdate: (agent: Agent) => void;
}) {
  const fileRef = useRef<HTMLInputElement>(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [preview, setPreview] = useState<Record<string, string>[] | null>(null);
  const [columns, setColumns] = useState<string[] | null>(null);

  async function handleUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;

    setError(null);
    setUploading(true);

    try {
      const result = await api.csv.upload(agent.id, file);
      setPreview(result.preview as Record<string, string>[]);
      setColumns(result.columns);

      const updated = await api.agents.get(agent.id);
      onUpdate(updated);
    } catch (err) {
      const apiErr = err as ApiError;
      setError(apiErr.detail || "Erro ao fazer upload do CSV");
    } finally {
      setUploading(false);
    }
  }

  const csv = agent.csv_file;

  return (
    <div className="space-y-3">
      {csv && (
        <div
          className={`rounded border p-3 text-sm ${
            csv.validation_status === "valid"
              ? "border-green-200 bg-green-50"
              : "border-red-200 bg-red-50"
          }`}
        >
          <p>
            <strong>Arquivo:</strong> {csv.filename} ({(csv.size_bytes / 1024).toFixed(1)}KB, {csv.row_count} linhas)
          </p>
          <p>
            <strong>Status:</strong>{" "}
            {csv.validation_status === "valid" ? "Valido" : "Invalido"}
          </p>
          {csv.validation_errors.length > 0 && (
            <ul className="mt-1 list-disc pl-5 text-red-700">
              {csv.validation_errors.map((err, i) => (
                <li key={i}>{err}</li>
              ))}
            </ul>
          )}
        </div>
      )}

      <div>
        <input
          ref={fileRef}
          type="file"
          accept=".csv"
          onChange={handleUpload}
          className="text-sm"
        />
        {uploading && <span className="ml-2 text-sm text-gray-500">Enviando...</span>}
      </div>

      {error && (
        <div className="rounded border border-red-200 bg-red-50 p-2 text-sm text-red-700">
          {error}
        </div>
      )}

      {preview && columns && (
        <div className="overflow-x-auto">
          <p className="mb-1 text-xs text-gray-500">Previa (primeiras 5 linhas)</p>
          <table className="w-full text-sm border border-gray-200 rounded">
            <thead className="bg-gray-50">
              <tr>
                {columns.map((col) => (
                  <th key={col} className="px-3 py-1 text-left font-medium text-gray-700">
                    {col}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {preview.map((row, i) => (
                <tr key={i} className="border-t border-gray-100">
                  {columns.map((col) => (
                    <td key={col} className="px-3 py-1 font-mono text-xs">
                      {row[col]}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
