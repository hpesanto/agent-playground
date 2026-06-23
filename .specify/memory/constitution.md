<!--
  Sync Impact Report
  ==================
  Version change: 0.0.0 (template) → 1.0.0
  Modified principles: N/A (initial population from template)
  Added sections:
    - 9 Core Principles (I through IX)
    - Stack Obrigatório (mandatory technology stack)
    - Estrutura de Diretórios (directory structure)
    - Fluxo de Desenvolvimento SDD (development workflow)
    - Critérios de Sucesso (success criteria)
    - Governance (versioning, amendment, compliance)
  Removed sections: None
  Templates requiring updates:
    - .specify/templates/plan-template.md ✅ No updates needed (Constitution Check is dynamic)
    - .specify/templates/spec-template.md ✅ No updates needed (generic structure)
    - .specify/templates/tasks-template.md ✅ No updates needed (generic structure)
    - CLAUDE.md ✅ No updates needed
  Follow-up TODOs: None
-->

# Agent Playground Constitution

## Core Principles

### I. Separacao Frontend/Backend

O projeto possui **dois dominios distintos** com responsabilidades bem definidas:

1. **Frontend (Next.js 15):** Interface do usuario, cadastro de agentes, visualizacao de parametros, execucao simplificada. **NUNCA** executa logica de agentes de IA diretamente.
2. **Backend (Python FastAPI):** Toda a logica de execucao de agentes, parsing de codigo Python, leitura de CSV, chamadas a APIs externas. **NUNCA** renderiza interfaces.

A comunicacao entre os dois **DEVE** ocorrer exclusivamente via API REST (JSON).

### II. Imutabilidade do Codigo do Agente Importado

O codigo Python do agente importado pelo usuario **DEVE** ser armazenado sem alteracoes. Nenhum processo pode modificar, otimizar ou refatorar o codigo-fonte do agente durante o cadastro. O parsing serve **apenas** para:

- Extrair parametros de entrada (assinatura da funcao principal)
- Identificar dependencias (imports)
- Validar a estrutura basica

### III. CLI Interface Mandate

O backend **DEVE** expor toda funcionalidade operacional via CLI como alternativa a API REST, usando Claude Code CLI como cliente primario:

- Comando para listar agentes cadastrados
- Comando para executar agente com referencia de linha do CSV
- Comando para validar CSV de entrada
- Saida em formato JSON para integracao com ferramentas externas

### IV. Parsing Estruturado de Parametros

O identificador de parametros de entrada **DEVE**:

1. Analisar a assinatura da funcao principal do agente (primeira funcao publica apos imports)
2. Extrair nome, tipo (`str`, `int`, `float`, `bool`, `list`, `dict`) e valor padrao (se houver) de cada parametro
3. Validar que as colunas do CSV de entrada correspondem exatamente aos parametros identificados
4. Reportar erros de correspondencia de forma clara ao usuario

### V. Execucao por Linha

O mecanismo de execucao **DEVE**:

1. Receber apenas o identificador do agente + numero da linha do CSV
2. Buscar os valores da linha correspondente no CSV de entrada
3. Converter cada valor para o tipo esperado pelo parametro
4. Executar a funcao do agente com esses valores
5. Capturar e retornar stdout + stderr + codigo de saida
6. Registrar o resultado (timestamp + agente + linha + saida) para auditoria

### VI. Simplicity Over Abstraction

- **Maximo de 3 projetos** no repositorio: `frontend/`, `backend/`, `docs/`
- Sem abstracoes desnecessarias — use os frameworks diretamente
- shadcn/ui e Tailwind CSS DEVEM ser usados sem camadas de wrapping adicionais
- FastAPI DEVE ser usado com Pydantic diretamente, sem ORMs ou camadas extras de serializacao

### VII. Test-First

- Testes unitarios para o parser de parametros Python sao **OBRIGATORIOS**
- Testes de integracao para o fluxo completo (cadastro -> execucao -> resultado) sao **OBRIGATORIOS**
- Testes de schemas Pydantic no backend sao **OBRIGATORIOS**
- Testes de componentes React sao **RECOMENDADOS** para os formularios de cadastro

### VIII. Seguranca por Isolamento

- Cada execucao de agente **DEVE** rodar em um subprocesso isolado (sandbox)
- O codigo do agente importado **NUNCA** pode ter acesso ao sistema de arquivos do backend alem do diretorio temporario designado
- Timeout maximo por execucao: **60 segundos**
- O upload de CSV DEVE validar: tamanho maximo (10MB), encoding (UTF-8), ausencia de conteudo malicioso

### IX. Observabilidade

- Toda execucao de agente DEVE gerar um log estruturado com: agente, linha, timestamp, duracao, saida
- Erros de parsing DEVEM ser capturados e exibidos com mensagens claras ao usuario
- O frontend DEVE exibir o status da execucao (pendente, rodando, concluido, erro)

## Stack Obrigatorio

| Camada | Tecnologia | Versao Minima |
|---|---|---|
| Frontend | Next.js (App Router) | 15.x |
| Linguagem Frontend | TypeScript | 5.x |
| Estilizacao | Tailwind CSS | 4.x |
| Componentes | shadcn/ui | Ultima estavel |
| Backend | Python + FastAPI | 3.12+ / 0.115+ |
| Validacao | Pydantic | 2.x |
| Cliente | Claude Code CLI | Ultima estavel |
| Controle de Versao | Git + GitHub | — |

## Estrutura de Diretorios

```
agent-playground/
├── frontend/                    # Next.js 15 App Router
│   ├── src/
│   │   ├── app/                 # Rotas (App Router)
│   │   ├── components/          # Componentes shadcn/ui customizados
│   │   └── lib/                 # Utilitarios e API client
│   ├── tailwind.config.ts
│   └── package.json
├── backend/                     # Python FastAPI
│   ├── app/
│   │   ├── api/                 # Rotas da API
│   │   ├── core/                # Parser, executor, validador
│   │   ├── models/              # Schemas Pydantic
│   │   └── storage/             # Persistencia local
│   ├── tests/
│   ├── requirements.txt
│   └── pyproject.toml
├── docs/
│   ├── spec.md
│   ├── plan.md
│   └── tasks.md
└── README.md
```

## Fluxo de Desenvolvimento SDD

1. **Constitution** — este documento (ja estabelecido)
2. **Specify** (`/speckit-specify`): descrever funcionalidade em termos de produto
3. **Plan** (`/speckit-plan`): plano tecnico de implementacao
4. **Tasks** (`/speckit-tasks`): divisao em tarefas atomicas
5. **Implement** (`/speckit-implement`): codificacao via Claude Code CLI
6. **Analyze** (`/speckit-analyze`): revisao de conformidade com a constituicao

## Criterios de Sucesso

O projeto sera considerado bem-sucedido quando:

1. Usuario consegue cadastrar um agente colando codigo Python
2. Sistema identifica automaticamente os parametros de entrada
3. Usuario faz upload de CSV e o sistema valida a compatibilidade
4. Usuario executa o agente informando apenas o numero da linha
5. Resultado da execucao e exibido no frontend em < 5s
6. Todo o fluxo funciona sem intervencao manual no backend

## Governance

### Versionamento da Constituicao

- **MAJOR**: mudanca incompativel em principios ou arquitetura
- **MINOR**: adicao de novo principio ou secao
- **PATCH**: esclarecimentos, ajustes de wording, correcoes

### Processo de Emenda

1. Propor a alteracao em discussao
2. Justificar o impacto nos principios existentes
3. Atualizar artefatos dependentes (templates de spec, plan, tasks)
4. Incrementar versao conforme regras acima

### Compliance Review

Antes de cada implementacao, o agente **DEVE** executar o `/speckit-analyze` para verificar conformidade com esta constituicao. Violacoes DEVEM ser reportadas e justificadas antes de prosseguir.

**Version**: 1.0.0 | **Ratified**: 2026-06-23 | **Last Amended**: 2026-06-23
