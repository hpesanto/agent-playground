---
title: "Agent Playground — Frontend para Teste de Agentes de IA"
status: "Draft"
version: "1.0.0"
date: "2026-06-23"
feature_id: "F-001"
---

Agent Playground Project

FEATURE SPECIFICATION: AGENT PLAYGROUND

Especificação funcional para plataforma de teste e execução parametrizada de agentes de IA

23 de junho de 2026

---

### 1. Resumo Executivo

O Agent Playground é uma aplicação web projetada para simplificar o ciclo de vida de testes de agentes de IA baseados em Python. A plataforma permite que desenvolvedores e pesquisadores cadastrem agentes através da importação direta de código-fonte, automatizando a identificação de parâmetros de entrada. Ao associar um arquivo CSV como fonte de dados, o sistema viabiliza a execução em lote ou individual de forma simplificada, utilizando referências de linha para alimentar o agente. Esta abordagem elimina a necessidade de configuração manual de ambientes de execução e scripts de boilerplate para testes iterativos.

### 2. Personas

Persona A — Desenvolvedor de Agentes: Profissional técnico que cria lógica de agentes em Python. Seu principal objetivo é validar se o agente responde corretamente a diferentes tipos de inputs sem ter que configurar um ambiente de teste para cada nova iteração de código.

Persona B — Pesquisador/Analista de QA: Usuário que foca na qualidade das respostas e no comportamento do agente sob estresse ou com dados variados. Utiliza planilhas (CSV) para organizar centenas de cenários de teste e precisa executá-los de forma rápida e organizada.

### 3. User Stories

#### 3.1. US-01: Cadastro de Agente via Importação de Código
Como um desenvolvedor de agentes, eu quero colar o código Python do meu agente na aplicação, para que o sistema identifique automaticamente os parâmetros de entrada e registre o agente para execução futura.

**Critérios de Aceitação:**
- O usuário cola código Python em um campo de texto e define um nome identificador.
- O sistema analisa o código e extrai a assinatura da função principal (primeira função pública).
- O sistema exibe os parâmetros identificados (nome, tipo esperado, valor padrão).
- O usuário confirma o cadastro após a validação visual dos parâmetros.
- O código original é armazenado integralmente sem modificações.
- Erros de parsing (sintaxe inválida ou ausência de função) são reportados imediatamente.

#### 3.2. US-02: Upload de CSV como Fonte de Dados
Como um desenvolvedor de agentes, eu quero fazer upload de um arquivo CSV contendo dados de entrada, para que o sistema valide se as colunas do CSV correspondem aos parâmetros esperados pelo agente.

**Critérios de Aceitação:**
- O usuário realiza o upload de um arquivo CSV na página do agente.
- O sistema mapeia o cabeçalho do CSV com os parâmetros detectados no código.
- O sistema exibe uma prévia das primeiras 5 linhas para conferência.
- Alertas claros são exibidos em caso de colunas faltantes ou tipos incompatíveis.
- O arquivo CSV é vinculado ao perfil do agente para persistência.

#### 3.3. US-03: Execução Simplificada por Linha
Como um desenvolvedor de agentes, eu quero executar meu agente informando apenas o número da linha do CSV, para que eu possa testar rapidamente diferentes cenários sem digitar parâmetros manualmente.

**Critérios de Aceitação:**
- O usuário seleciona o agente e informa o índice da linha do CSV (ex: Linha 42).
- O sistema recupera os valores da linha e realiza a conversão de tipos necessária.
- O sistema dispara a execução em ambiente isolado com limite de tempo de 60 segundos.
- A interface exibe em tempo real o stdout, stderr e o código de saída.
- O tempo total de processamento é cronometrado e exibido ao final.

#### 3.4. US-04: Histórico de Execuções
Como um desenvolvedor de agentes, eu quero visualizar o histórico de execuções do meu agente, para que eu possa comparar resultados entre diferentes linhas e execuções.

**Critérios de Aceitação:**
- Registro automático de cada execução com timestamp, ID da linha e status.
- Listagem em ordem cronológica reversa (mais recentes primeiro).
- Filtros por agente, período e status de sucesso/erro.
- Possibilidade de expandir um registro para visualizar o log completo de saída.

#### 3.5. US-05: Gerenciamento de Múltiplos Agentes
Como um desenvolvedor de agentes, eu quero gerenciar múltiplos agentes cadastrados, para que eu possa alternar entre diferentes agentes e seus respectivos CSVs.

**Critérios de Aceitação:**
- Dashboard centralizado com a lista de todos os agentes ativos.
- Funcionalidades de edição (nome/descrição) e exclusão definitiva.
- Opção para atualizar o código Python ou substituir o arquivo CSV vinculado.

### 4. Requisitos Funcionais




ID
Descrição
Prioridade




RF-01
Cadastro de agente via colagem de código-fonte Python.
Alta


RF-02
Extração automática de metadados e parâmetros da função principal.
Alta


RF-03
Upload e armazenamento de arquivos CSV vinculados a agentes.
Alta


RF-04
Validação de esquema entre colunas do CSV e parâmetros do agente.
Alta


RF-05
Execução de agente baseada em índice de linha do CSV.
Alta


RF-06
Captura e exibição de logs de execução (stdout/stderr).
Alta


RF-07
Isolamento de execução para segurança do ambiente host.
Média


RF-08
Persistência de histórico de execuções e resultados.
Média


RF-09
CRUD completo para gerenciamento de agentes.
Média


RF-10
Validação sintática prévia do código Python importado.
Alta


RF-11
Interrupção automática de execuções que excedam 60 segundos.
Média




### 5. Requisitos Não-Funcionais




ID
Descrição
Categoria




RNF-01
Interface responsiva otimizada para Desktop e Tablet.
Usabilidade


RNF-02
Latência de inicialização de execução inferior a 5 segundos.
Desempenho


RNF-03
Suporte a arquivos CSV com tamanho de até 10MB.
Escalabilidade


RNF-04
Garantia de imutabilidade do código original do agente.
Integridade


RNF-05
Execução em subprocesso isolado para evitar poluição de memória.
Segurança


RNF-06
Localização completa da interface para Português (PT-BR).
Globalização


RNF-07
Tratamento de erros amigável e descritivo para o usuário final.
Usabilidade


RNF-08
Compatibilidade de operação via interface de linha de comando (CLI).
Interoperabilidade




### 6. Fluxos de Interação

#### 6.1. Fluxo Principal: Cadastro e Execução
1. O usuário acessa o dashboard e seleciona **"Novo Agente"**.
2. O usuário insere o nome e cola o script Python no editor.
3. O sistema processa o código e apresenta a lista de parâmetros detectados.
4. O usuário confirma o cadastro e é redirecionado para a página do agente.
5. O usuário realiza o upload do CSV de parâmetros.
6. O sistema valida o arquivo e habilita o campo de **"Execução por Linha"**.
7. O usuário digita o número da linha e clica em **"Executar"**.
8. O sistema processa a chamada e exibe o console de saída com os resultados.

#### 6.2. Fluxo de Exceção: CSV Incompatível
1. O usuário tenta carregar um CSV onde os nomes das colunas não batem com os parâmetros.
2. O sistema bloqueia o vínculo e destaca em vermelho as colunas ausentes.
3. O sistema fornece um exemplo de cabeçalho correto baseado nos parâmetros do agente.
4. O usuário corrige o arquivo e repete o upload.

### 7. Regras de Negócio

RN-01 (Função Principal): O código Python deve obrigatoriamente conter ao menos uma função definida no escopo global que não comece com sublinhado (_). Caso existam várias, a primeira definida será a entrypoint.

RN-02 (Mapeamento de Tipos): O sistema suporta nativamente os tipos str, int, float e bool. Valores no CSV serão convertidos seguindo a tipagem detectada na assinatura da função.

RN-03 (Isolamento): Cada execução é independente. Variáveis globais modificadas em uma execução não devem persistir para a próxima chamada do mesmo agente.

RN-04 (Limites de Segurança): Arquivos de código que excedam 500KB ou CSVs acima de 10MB serão rejeitados para preservar a estabilidade da plataforma.

### 8. Glossário

- **Agente:** Unidade lógica de processamento definida em Python que recebe entradas e gera saídas.
- **Entrypoint:** A função específica dentro do código do agente que será invocada pelo sistema.
- **Payload de Linha:** O conjunto de dados extraído de uma única linha do CSV para alimentar os parâmetros do agente.
- **Sandbox:** Ambiente controlado onde o código do usuário é executado para mitigar riscos de segurança.

### 9. Critérios de Aceitação do Projeto

- [ ] Sucesso no cadastro de agentes com funções contendo múltiplos parâmetros tipados.
- [ ] Validação correta de CSVs com detecção de erros de cabeçalho.
- [ ] Execução estável de agentes com retorno de logs em tempo real.
- [ ] Persistência confiável de histórico de execuções entre sessões.
- [ ] Interface 100% funcional em resoluções de desktop (1920x1080) e tablet.

### 10. Perguntas em Aberto


Nota: As seguintes questões devem ser endereçadas na fase de planejamento técnico (plan.md):


1. Como lidar com agentes que requerem bibliotecas externas não nativas do Python?
2. O sistema deve suportar a execução de múltiplas linhas simultaneamente (processamento em lote)?
3. Existe a necessidade de exportar o histórico de execuções para um relatório externo?
4. Como tratar agentes que realizam chamadas de rede (APIs externas) em termos de segurança e timeout?

---

*Documento elaborado em 23 de junho de 2026. As informações contidas são de responsabilidade do solicitante.*