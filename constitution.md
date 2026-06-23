
---

# Constitution — Agent Playground

> **Projeto:** Frontend para teste de agentes de IA com cadastro via import de código Python + execução parametrizada por CSV  
> **Stack:** Next.js 15 (App Router) + TypeScript + Tailwind CSS + shadcn/ui | Python FastAPI | Claude Code CLI  
> **Arquivo:** `.specify/memory/constitution.md`

---

## I. Preâmbulo

Esta constituição estabelece os princípios fundamentais, restrições arquiteturais e regras de governança para o desenvolvimento do **Agent Playground**. Todo código, especificação, plano e tarefa gerados **devem** estar em conformidade com os artigos abaixo. Nenhum agente de IA pode desviar destes princípios sem justificativa documentada e aprovação explícita.

---

## II. Artigos da Constituição

### Artigo I — Separação Frontend/Backend

O projeto possui **dois domínios distintos** com responsabilidades bem definidas:

1. **Frontend (Next.js 15):** Interface do usuário, cadastro de agentes, visualização de parâmetros, execução simplificada. **Nunca** executa lógica de agentes de IA diretamente.
2. **Backend (Python FastAPI):** Toda a lógica de execução de agentes, parsing de código Python, leitura de CSV, chamadas a APIs externas. **Nunca** renderiza interfaces.

A comunicação entre os dois **deve** ocorrer exclusivamente via API REST (JSON).

### Artigo II — Imutabilidade do Código do Agente Importado

O código Python do agente importado pelo usuário **deve** ser armazenado sem alterações. Nenhum agente de IA pode modificar, otimizar ou refatorar o código-fonte do agente durante o cadastro. O parsing serve **apenas** para:
- Extrair parâmetros de entrada (assinatura da função principal)
- Identificar dependências (imports)
- Validar a estrutura básica

### Artigo III — CLI Interface Mandate (Adaptado)

O backend **deve** expor toda funcionalidade operacional via CLI como alternativa à API REST, usando Claude Code CLI como cliente primário:
- Comando para listar agentes cadastrados
- Comando para executar agente com referência de linha do CSV
- Comando para validar CSV de entrada
- Saída em formato JSON para integração com ferramentas externas

### Artigo IV — Parsing Estruturado de Parâmetros

O identificador de parâmetros de entrada **deve**:
1. Analisar a assinatura da função principal do agente (primeira função pública após imports)
2. Extrair nome, tipo (`str`, `int`, `float`, `bool`, `list`, `dict`) e valor padrão (se houver) de cada parâmetro
3. Validar que as colunas do CSV de entrada correspondem exatamente aos parâmetros identificados
4. Reportar erros de correspondência de forma clara ao usuário

### Artigo V — Execução por Linha

O mecanismo de execução **deve**:
1. Receber apenas o identificador do agente + número da linha do CSV
2. Buscar os valores da linha correspondente no CSV de entrada
3. Converter cada valor para o tipo esperado pelo parâmetro
4. Executar a função do agente com esses valores
5. Capturar e retornar stdout + stderr + código de saída
6. Registrar o resultado (timestamp + agente + linha + saída) para auditoria

### Artigo VI — Simplicity Over Abstraction

- **Máximo de 3 projetos** no repositório: `frontend/`, `backend/`, `docs/`
- Sem abstrações desnecessárias — use os frameworks diretamente
- shadcn/ui e Tailwind CSS devem ser usados sem camadas de wrapping adicionais
- FastAPI deve ser usado com Pydantic diretamente, sem ORMs ou camadas extras de serialização

### Artigo VII — Test-First (Adaptado)

- Testes unitários para o parser de parâmetros Python são **obrigatórios**
- Testes de integração para o fluxo completo (cadastro → execução → resultado) são **obrigatórios**
- Testes de schemas Pydantic no backend são obrigatórios
- Testes de componentes React são **recomendados** para os formulários de cadastro

### Artigo VIII — Segurança por Isolamento

- Cada execução de agente **deve** rodar em um subprocesso isolado (sandbox)
- O código do agente importado **nunca** pode ter acesso ao sistema de arquivos do backend além do diretório temporário designado
- Timeout máximo por execução: **60 segundos**
- O upload de CSV deve validar: tamanho máximo (10MB), encoding (UTF-8), ausência de conteúdo malicioso

### Artigo IX — Observabilidade

- Toda execução de agente deve gerar um log estruturado com: agente, linha, timestamp, duração, saída
- Erros de parsing devem ser capturados e exibidos com mensagens em português claro
- O frontend deve exibir o status da execução (pendente, rodando, concluído, erro)

---

## III. Stack Obrigatório

| Camada | Tecnologia | Versão Mínima |
|---|---|---|
| Frontend | Next.js (App Router) | 15.x |
| Linguagem Frontend | TypeScript | 5.x |
| Estilização | Tailwind CSS | 4.x |
| Componentes | shadcn/ui | Última estável |
| Backend | Python + FastAPI | 3.12+ / 0.115+ |
| Validação | Pydantic | 2.x |
| Cliente | Claude Code CLI | Última estável |
| Controle de Versão | Git + GitHub | — |

---

## IV. Estrutura de Diretórios

```
agent-playground/
├── frontend/                    # Next.js 15 App Router
│   ├── src/
│   │   ├── app/                 # Rotas (App Router)
│   │   ├── components/          # Componentes shadcn/ui customizados
│   │   └── lib/                 # Utilitários e API client
│   ├── tailwind.config.ts
│   └── package.json
├── backend/                     # Python FastAPI
│   ├── app/
│   │   ├── api/                 # Rotas da API
│   │   ├── core/                # Parser, executor, validador
│   │   ├── models/              # Schemas Pydantic
│   │   └── storage/             # Persistência local
│   ├── tests/
│   ├── requirements.txt
│   └── pyproject.toml
├── docs/
│   ├── spec.md
│   ├── plan.md
│   └── tasks.md
├── .specify/
│   └── memory/
│       └── constitution.md      # Este arquivo
└── README.md
```

---

## V. Fluxo de Desenvolvimento SDD

1. **Constitution** ← este documento (já estabelecido)
2. **Specify** (`/speckit.specify`): descrever funcionalidade em termos de produto
3. **Plan** (`/speckit.plan`): plano técnico de implementação
4. **Tasks** (`/speckit.tasks`): divisão em tarefas atômicas
5. **Implement** (`/speckit.implement`): codificação via Claude Code CLI
6. **Analyze** (`/speckit.analyze`): revisão de conformidade com a constituição

---

## VI. Governança

### Versionamento da Constituição
- **MAJOR**: mudança incompatível em princípios ou arquitetura
- **MINOR**: adição de novo princípio ou seção
- **PATCH**: esclarecimentos, ajustes de wording, correções

### Processo de Emenda
1. Propor a alteração em discussão
2. Justificar o impacto nos princípios existentes
3. Atualizar artefatos dependentes (templates de spec, plan, tasks)
4. Incrementar versão conforme regras acima

### Compliance Review
Antes de cada implementação, o agente **deve** executar o `/speckit.analyze` para verificar conformidade com esta constituição. Violações devem ser reportadas e justificadas antes de prosseguir.

---

## VII. Critérios de Sucesso

O projeto será considerado bem-sucedido quando:
1. Usuário consegue cadastrar um agente colando código Python
2. Sistema identifica automaticamente os parâmetros de entrada
3. Usuário faz upload de CSV e o sistema valida a compatibilidade
4. Usuário executa o agente informando apenas o número da linha
5. Resultado da execução é exibido no frontend em < 5s
6. Todo o fluxo funciona sem intervenção manual no backend

---

**Ratificação:** 2026-06-23  
**Versão:** 1.0.0  
**Última alteração:** 2026-06-23

---

Este é o ponto de partida. Com a `constitution.md` definida, você pode rodar o `/speckit.specify` no Claude Code CLI para começar a escrever as especificações das features conforme o fluxo SDD. Quer que eu gere também um rascunho da `spec.md` inicial para o projeto?