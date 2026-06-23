# Feature Specification: Agent Playground

**Feature Branch**: `001-agent-playground`

**Created**: 2026-06-23

**Status**: Draft

**Input**: Plataforma web para teste e execucao parametrizada de agentes de IA baseados em Python

## Clarifications

### Session 2026-06-23

- Q: O sistema deve capturar o valor de retorno da funcao alem de stdout/stderr? → A: Sim, capturar return value E stdout/stderr, exibindo o valor de retorno separadamente.
- Q: O sistema deve permitir execucoes simultaneas ou apenas uma por vez? → A: Uma execucao por vez; nova execucao e bloqueada ate a atual terminar ou timeout.
- Q: Quando o codigo do agente e atualizado, o que acontece com o historico de execucoes anteriores? → A: Preservar historico; registros anteriores permanecem inalterados como auditoria.
- Revisao: Metodo de cadastro alterado de "colar codigo Python" para "informar caminho de arquivo .py". O sistema le e varre o arquivo para identificar parametros. O codigo continua sendo armazenado (copia imutavel) conforme Artigo II da constituicao.

## User Scenarios & Testing *(mandatory)*

<!--
  User stories are prioritized as independent user journeys.
  Each story delivers standalone value and can be tested independently.
-->

### User Story 1 - Cadastro de Agente via Arquivo (Priority: P1)

Como um desenvolvedor de agentes, eu quero informar o caminho de um arquivo
.py no sistema, para que a aplicacao realize a varredura do arquivo,
identifique automaticamente os parametros de entrada e registre o agente
para execucao futura.

**Why this priority**: Este e o ponto de entrada de toda a plataforma. Sem
cadastro de agentes, nenhuma outra funcionalidade tem utilidade. E o alicerce
do MVP.

**Independent Test**: Pode ser testado informando o caminho de um arquivo .py
contendo uma funcao publica com parametros tipados e verificando que o
sistema exibe corretamente nome, tipo e valor padrao de cada parametro.

**Acceptance Scenarios**:

1. **Given** um usuario na tela de novo agente, **When** ele informa o
   caminho de um arquivo .py valido contendo uma funcao publica e define
   um nome para o agente, **Then** o sistema le o arquivo, realiza a
   varredura e exibe os parametros detectados (nome, tipo, valor padrao)
   para confirmacao.

2. **Given** um usuario na tela de novo agente, **When** ele informa o
   caminho de um arquivo .py que nao contem nenhuma funcao publica,
   **Then** o sistema exibe uma mensagem de erro clara indicando que
   nenhuma funcao elegivel foi encontrada no arquivo.

3. **Given** um usuario na tela de novo agente, **When** ele informa o
   caminho de um arquivo .py com erro de sintaxe, **Then** o sistema
   reporta o erro de parsing com indicacao da linha e natureza do problema.

4. **Given** um usuario na tela de novo agente, **When** ele informa um
   caminho que nao existe ou nao aponta para um arquivo .py, **Then** o
   sistema exibe uma mensagem de erro indicando que o arquivo nao foi
   encontrado ou nao e um arquivo .py valido.

5. **Given** um cadastro confirmado com sucesso, **When** o usuario consulta
   os detalhes do agente, **Then** o codigo lido do arquivo esta armazenado
   integralmente sem qualquer modificacao, junto com o caminho original.

---

### User Story 2 - Upload e Validacao de CSV (Priority: P1)

Como um desenvolvedor de agentes, eu quero fazer upload de um arquivo CSV
contendo dados de entrada, para que o sistema valide se as colunas
correspondem aos parametros do agente.

**Why this priority**: O CSV e a fonte de dados para execucao. Sem ele, o
usuario nao consegue executar o agente de forma parametrizada. Essencial
para o MVP junto com US-01.

**Independent Test**: Pode ser testado fazendo upload de um CSV em um agente
ja cadastrado e verificando que o sistema mapeia corretamente as colunas
aos parametros.

**Acceptance Scenarios**:

1. **Given** um agente cadastrado com parametros `nome(str)` e `idade(int)`,
   **When** o usuario faz upload de um CSV com colunas `nome` e `idade`,
   **Then** o sistema aceita o arquivo e exibe uma previa das primeiras
   5 linhas.

2. **Given** um agente cadastrado, **When** o usuario faz upload de um CSV
   com colunas que nao correspondem aos parametros, **Then** o sistema
   bloqueia o vinculo, destaca as colunas ausentes em vermelho e sugere
   o cabecalho correto.

3. **Given** um agente cadastrado, **When** o usuario faz upload de um CSV
   maior que 10MB, **Then** o sistema rejeita o arquivo com mensagem
   informando o limite.

4. **Given** um agente cadastrado, **When** o usuario faz upload de um CSV
   com encoding invalido, **Then** o sistema rejeita o arquivo indicando
   que apenas UTF-8 e suportado.

---

### User Story 3 - Execucao Simplificada por Linha (Priority: P1)

Como um desenvolvedor de agentes, eu quero executar meu agente informando
apenas o numero da linha do CSV, para que eu possa testar rapidamente
diferentes cenarios sem digitar parametros manualmente.

**Why this priority**: A execucao por linha e o diferencial central da
plataforma. Completa o fluxo minimo viavel: cadastro -> CSV -> execucao.

**Independent Test**: Pode ser testado selecionando um agente com CSV
vinculado, informando um numero de linha e verificando que o resultado
da execucao (saida, erros, codigo de saida) e exibido corretamente.

**Acceptance Scenarios**:

1. **Given** um agente com CSV vinculado, **When** o usuario informa a
   linha 3 e clica em executar, **Then** o sistema recupera os valores
   da linha 3, executa o agente e exibe stdout, stderr, codigo de saida
   e o valor de retorno da funcao (exibido separadamente do stdout).

2. **Given** um agente em execucao, **When** o tempo ultrapassa 60 segundos,
   **Then** o sistema interrompe automaticamente a execucao e informa o
   usuario sobre o timeout.

3. **Given** um agente com CSV vinculado, **When** o usuario informa um
   numero de linha que nao existe no CSV, **Then** o sistema exibe uma
   mensagem de erro clara indicando que a linha esta fora do intervalo.

4. **Given** uma execucao em andamento, **When** o agente produz saida,
   **Then** a interface exibe o progresso com status (pendente, rodando,
   concluido, erro) e o tempo total de processamento.

---

### User Story 4 - Historico de Execucoes (Priority: P2)

Como um desenvolvedor de agentes, eu quero visualizar o historico de
execucoes, para que eu possa comparar resultados entre diferentes linhas
e identificar padroes de comportamento.

**Why this priority**: Complementa o fluxo principal com rastreabilidade.
Nao e necessario para o MVP mas agrega valor significativo para uso
recorrente da plataforma.

**Independent Test**: Pode ser testado executando um agente varias vezes
e verificando que todas as execucoes aparecem listadas com timestamp,
linha, status e saida.

**Acceptance Scenarios**:

1. **Given** um agente com execucoes anteriores, **When** o usuario acessa
   o historico, **Then** o sistema exibe a lista em ordem cronologica
   reversa com timestamp, linha e status de cada execucao.

2. **Given** um historico com multiplas execucoes, **When** o usuario
   expande um registro, **Then** o sistema exibe o log completo de saida
   daquela execucao.

3. **Given** um historico com execucoes de multiplos agentes, **When** o
   usuario aplica filtros por agente, periodo ou status, **Then** a
   lista e atualizada para exibir apenas os registros correspondentes.

---

### User Story 5 - Gerenciamento de Multiplos Agentes (Priority: P2)

Como um desenvolvedor de agentes, eu quero gerenciar multiplos agentes
cadastrados, para que eu possa alternar entre diferentes agentes e seus
respectivos CSVs.

**Why this priority**: Necessario para uso produtivo com mais de um agente,
mas o MVP pode funcionar com apenas um agente ativo.

**Independent Test**: Pode ser testado cadastrando dois ou mais agentes e
verificando que o dashboard lista todos, permite edicao de nome/descricao
e exclusao.

**Acceptance Scenarios**:

1. **Given** multiplos agentes cadastrados, **When** o usuario acessa o
   dashboard, **Then** o sistema exibe a lista de todos os agentes com
   nome, data de criacao e status do CSV.

2. **Given** um agente cadastrado, **When** o usuario edita o nome ou
   descricao, **Then** as alteracoes sao salvas e refletidas imediatamente.

3. **Given** um agente cadastrado, **When** o usuario opta por atualizar
   o arquivo .py (informando novo caminho) ou substituir o CSV, **Then**
   o sistema le o novo arquivo, reprocessa os parametros e revalida a
   compatibilidade. O historico de execucoes anteriores e preservado
   inalterado como registro de auditoria.

4. **Given** um agente cadastrado, **When** o usuario exclui o agente,
   **Then** o agente e removido permanentemente junto com seu historico.

---

### Edge Cases

- O que acontece quando o codigo contem multiplas funcoes publicas?
  O sistema utiliza a primeira funcao definida no escopo global como
  entrypoint.
- O que acontece quando um parametro do agente usa tipo `list` ou `dict`
  e o CSV contem valores complexos? O sistema converte nativamente
  `str`, `int`, `float` e `bool`; tipos complexos sao tratados como
  `str` e repassados ao agente para parsing interno.
- O que acontece quando o CSV contem linhas vazias ou com valores
  faltantes? O sistema sinaliza as celulas vazias como alerta antes
  da execucao, permitindo que o usuario decida se prossegue.
- O que acontece quando o agente realiza chamadas de rede externas?
  A execucao respeita o mesmo timeout de 60 segundos; chamadas de
  rede nao sao bloqueadas mas estao sujeitas ao limite de tempo.
- O que acontece quando o arquivo .py excede 500KB? O sistema rejeita
  o cadastro com mensagem informando o limite maximo de tamanho.
- O que acontece quando o caminho informado aponta para um arquivo que
  nao e .py? O sistema rejeita e informa que apenas arquivos com
  extensao .py sao aceitos.
- O que acontece quando o usuario tenta executar enquanto outra
  execucao esta em andamento? O sistema permite apenas uma execucao
  por vez; o botao de executar fica desabilitado ate a execucao atual
  terminar ou atingir timeout.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Sistema DEVE permitir o cadastro de agentes via
  indicacao do caminho de um arquivo .py. O sistema DEVE ler o
  arquivo e realizar varredura para identificar funcoes publicas.
- **FR-002**: Sistema DEVE extrair automaticamente nome, tipo e valor
  padrao de cada parametro da funcao principal do agente.
- **FR-003**: Sistema DEVE armazenar o conteudo do arquivo .py
  original do agente sem qualquer modificacao, junto com o caminho
  de origem informado pelo usuario.
- **FR-004**: Sistema DEVE permitir upload de arquivos CSV de ate 10MB
  em encoding UTF-8.
- **FR-005**: Sistema DEVE validar que as colunas do CSV correspondem
  exatamente aos parametros detectados no agente.
- **FR-006**: Sistema DEVE exibir previa das primeiras 5 linhas do CSV
  apos upload bem-sucedido.
- **FR-007**: Sistema DEVE executar o agente recebendo apenas o
  identificador do agente e o numero da linha do CSV.
- **FR-008**: Sistema DEVE converter os valores do CSV para os tipos
  esperados pelos parametros (`str`, `int`, `float`, `bool`).
- **FR-009**: Sistema DEVE capturar e exibir stdout, stderr, codigo
  de saida e o valor de retorno da funcao de cada execucao. O valor
  de retorno DEVE ser exibido separadamente do stdout.
- **FR-010**: Sistema DEVE interromper automaticamente execucoes que
  excedam 60 segundos.
- **FR-018**: Sistema DEVE permitir apenas uma execucao por vez por
  agente, bloqueando novas execucoes ate a atual terminar ou timeout.
- **FR-019**: Sistema DEVE preservar o historico de execucoes anteriores
  inalterado quando o codigo do agente for atualizado. Registros
  historicos servem como auditoria imutavel.
- **FR-011**: Sistema DEVE executar o codigo do agente em ambiente
  isolado, sem acesso ao sistema de arquivos do servidor alem de um
  diretorio temporario designado.
- **FR-012**: Sistema DEVE registrar cada execucao com timestamp,
  identificador do agente, numero da linha, duracao e saida completa.
- **FR-013**: Sistema DEVE exibir historico de execucoes em ordem
  cronologica reversa com filtros por agente, periodo e status.
- **FR-014**: Sistema DEVE prover um dashboard centralizado para listar,
  editar e excluir agentes cadastrados.
- **FR-015**: Sistema DEVE validar sintaticamente o conteudo do arquivo
  .py antes de aceitar o cadastro, reportando erros com indicacao de
  linha.
- **FR-016**: Sistema DEVE rejeitar arquivos .py maiores que 500KB.
- **FR-020**: Sistema DEVE validar que o caminho informado existe, aponta
  para um arquivo com extensao .py e e acessivel pelo servidor.
- **FR-017**: Sistema DEVE expor todas as funcionalidades operacionais
  tambem via interface de linha de comando com saida em formato JSON.

### Key Entities

- **Agente**: Unidade logica de processamento definida por arquivo .py.
  Atributos: nome, descricao, caminho do arquivo .py de origem,
  codigo-fonte armazenado (copia imutavel), lista de parametros
  detectados, data de criacao.
- **Parametro**: Metadado extraido da assinatura da funcao principal.
  Atributos: nome, tipo (`str`, `int`, `float`, `bool`), valor padrao
  (opcional).
- **Arquivo CSV**: Fonte de dados de entrada vinculada a um agente.
  Atributos: nome do arquivo, tamanho, quantidade de linhas, status de
  validacao.
- **Execucao**: Registro de uma invocacao do agente. Atributos: agente,
  numero da linha, timestamp, duracao, stdout, stderr, codigo de saida,
  valor de retorno da funcao, status (pendente, rodando, concluido, erro).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Usuarios conseguem cadastrar um agente informando o
  caminho de um arquivo .py e visualizando parametros detectados em
  menos de 2 minutos.
- **SC-002**: Sistema identifica corretamente 100% dos parametros de
  funcoes com tipos nativos (`str`, `int`, `float`, `bool`).
- **SC-003**: Usuarios conseguem fazer upload de CSV e receber feedback
  de validacao (sucesso ou erro de compatibilidade) em menos de
  5 segundos.
- **SC-004**: Usuarios conseguem executar um agente por numero de linha
  e visualizar o resultado completo em menos de 5 segundos (excluindo
  o tempo de processamento do proprio agente).
- **SC-005**: 100% das execucoes que excedem 60 segundos sao
  automaticamente interrompidas.
- **SC-006**: Historico de execucoes persiste entre sessoes do usuario
  sem perda de dados.
- **SC-007**: Interface e funcional em resolucoes de desktop (1920x1080)
  e tablet sem quebra de layout.
- **SC-008**: Toda execucao de agente ocorre em isolamento, sem
  possibilidade de acesso ao sistema de arquivos do servidor.

## Assumptions

- Usuarios possuem conhecimento basico de programacao e familiaridade
  com a linguagem dos agentes que estao testando.
- A plataforma e de uso individual (single-tenant) — nao ha
  necessidade de autenticacao multi-usuario nesta versao.
- O ambiente de execucao do servidor possui o runtime necessario para
  executar os agentes (interpretador da linguagem + bibliotecas padrao).
- Bibliotecas externas nao nativas nao sao suportadas nesta versao;
  agentes devem utilizar apenas a biblioteca padrao.
- A persistencia dos dados (agentes, CSVs, historico) utiliza
  armazenamento local no servidor — nao ha integracao com banco de
  dados externo nesta versao.
- A interface e localizada em Portugues (PT-BR).
- Nao ha necessidade de execucao em lote (multiplas linhas
  simultaneamente) nesta versao; a execucao e individual por linha.
- Exportacao de historico para relatorio externo esta fora de escopo
  nesta versao.
