"use client";

import { use } from "react";
import Link from "next/link";
import { HistoryTable } from "@/components/history-table";

export default function HistoryPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = use(params);

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-4">
        <Link href={`/agents/${id}`} className="text-sm text-blue-600 hover:underline">
          ← Voltar ao Agente
        </Link>
        <h1 className="text-2xl font-bold">Historico de Execucoes</h1>
      </div>
      <div className="rounded border bg-white p-4 shadow-sm">
        <HistoryTable agentId={id} />
      </div>
    </div>
  );
}
