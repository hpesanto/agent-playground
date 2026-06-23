import { AgentForm } from "@/components/agent-form";

export default function NewAgentPage() {
  return (
    <div>
      <h1 className="mb-6 text-2xl font-bold">Novo Agente</h1>
      <div className="rounded border bg-white p-6 shadow-sm">
        <AgentForm />
      </div>
    </div>
  );
}
