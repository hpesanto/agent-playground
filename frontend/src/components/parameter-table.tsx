"use client";

import type { Parameter } from "@/lib/types";

export function ParameterTable({ parameters }: { parameters: Parameter[] }) {
  if (parameters.length === 0) {
    return <p className="text-sm text-gray-500">Nenhum parametro detectado.</p>;
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm border border-gray-200 rounded">
        <thead className="bg-gray-50">
          <tr>
            <th className="px-3 py-2 text-left font-medium text-gray-700">#</th>
            <th className="px-3 py-2 text-left font-medium text-gray-700">Nome</th>
            <th className="px-3 py-2 text-left font-medium text-gray-700">Tipo</th>
            <th className="px-3 py-2 text-left font-medium text-gray-700">Valor Padrao</th>
          </tr>
        </thead>
        <tbody>
          {parameters.map((param) => (
            <tr key={param.name} className="border-t border-gray-100">
              <td className="px-3 py-2 text-gray-500">{param.position}</td>
              <td className="px-3 py-2 font-mono">{param.name}</td>
              <td className="px-3 py-2">
                <span className="rounded bg-blue-100 px-2 py-0.5 text-xs font-medium text-blue-800">
                  {param.type}
                </span>
              </td>
              <td className="px-3 py-2 font-mono text-gray-600">
                {param.default_value !== null && param.default_value !== undefined
                  ? String(param.default_value)
                  : "—"}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
