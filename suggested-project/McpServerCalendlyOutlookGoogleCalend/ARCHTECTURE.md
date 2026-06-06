**Objetivo**
- Descrever a arquitetura atual do MCP Server deste repositório, explicando a finalidade de cada pasta (incluindo policies e guardrails), o fluxo de execução e os pontos de validação/controle. O documento orienta possíveis simplificações e será consumido por uma IA para avaliação técnica.

**Visão Geral**
- O projeto segue uma organização modular para um servidor MCP (Model Context Protocol), separando definição de ações, políticas, guardrails, ferramentas, recursos e prompts.
- A execução de uma ação percorre um pipeline: entrada → guardrails → policies → elicitation (se aplicável) → execução da ferramenta (tool_fn) → retorno tipado.
- O repositório contém estruturas prontas para registrar ferramentas, recursos e prompts, além de tipos para resultados de execução.

**Estrutura de Pastas**
- config/
  - Finalidade: centralizar configurações do servidor/ambiente.
  - Arquivo principal: [configuracao.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/config/configuracao.py).
- mcpserver/
  - Núcleo da aplicação MCP.
  - Arquivo de entrada previsto: [server.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/server.py).
  - Subpastas:
    - actions/
      - Define contratos de "ações" disponíveis no servidor, agregando validações, políticas e a função de ferramenta envolvida.
      - Referência: [base.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/actions/base.py).
    - deterministic/
      - Espaço para lógica determinística de seleção/controle de ações (regras fixas, sem amostragem probabilística).
      - Referência: [__init__.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/deterministic/__init__.py).
    - executor/
      - Responsável por tipos e (futuramente) implementação de execução de ações.
      - Tipos de resultado: [result_executor.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/executor/result_executor.py).
      - Contratos de executor: [base_executor.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/executor/base_executor.py).
    - guardrails/
      - Módulos de guardrails (validações de formato, sanitização, whitelists/blacklists, limites). Aplicados antes das policies.
      - Referência: [__init__.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/guardrails/__init__.py).
    - helpers/
      - Funções utilitárias para apoiar execução, parsing, logs seguros, etc.
      - Referência: [__init__.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/helpers/__init__.py).
    - policies/
      - Políticas de autorização/compliance (regras de pode/não pode), aplicadas após guardrails.
      - Referência: [__init__.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/policies/__init__.py).
    - prompts/
      - Registro e organização de prompts usados para elicitação, instruções de sistema e guias de ferramentas.
      - Registro: [register_prompts.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/prompts/register_prompts.py).
    - resources/
      - Registro de "resources" expostos via MCP (arquivos, dados, endpoints internos).
      - Registro: [register_resources.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/resources/register_resources.py).
    - sampling/
      - Estratégias de amostragem/decisão orientada por modelo (quando aplicável) para escolher ações ou variações.
      - Referência: [__init__.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/sampling/__init__.py).
    - tools/
      - Registro de ferramentas MCP (funções invocáveis pelo cliente via protocolo).
      - Registro: [register_tools.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/tools/register_tools.py).
- src/
  - Estrutura domain-driven design para gestão de tokens de calendário
  - Subpastas:
    - domain/
      - Entidades de domínio e interfaces de repositório
      - entities/: [calendly_token.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/src/domain/entities/calendly_token.py), [google_calendar_token.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/src/domain/entities/google_calendar_token.py), [outlook_token.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/src/domain/entities/outlook_token.py)
      - repositories/: Interfaces abstratas para operações CRUD
    - infra/
      - Implementações de infraestrutura
      - database/: Configuração, modelos e implementações de repositório
        - config.py: Configuração do banco MySQL
        - models/: Modelos SQLAlchemy para persistência
        - repositories/: Implementações concretas dos repositórios
- scripts/
  - Scripts de teste e inicialização
  - init_database.py: Inicialização do banco de dados
  - test_connection.py: Teste de conexão com o banco
  - test_crud_operations.py: Testes completos de CRUD
  - test_crud_simple.py: Testes simples de CRUD
  - simple_test.py: Testes básicos

**Ações e Contrato**
- Definição de ação: [actions/base.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/actions/base.py) expõe ActionDefinition com os campos:
  - name: identificador da ação.
  - guardrails: lista de tuplas para validações rígidas de entrada/ambiente.
  - policies: lista de tuplas de políticas que podem bloquear/autorizar execução.
  - elicitation: callable para confirmar com usuário/operador antes de executar.
  - tool_fn: função de ferramenta efetiva.
  - sampling: lista de estratégias de amostragem/decisão auxiliar.

**Fluxo de Execução (Pipeline)**
- Entrada (request) chega no servidor e mapeia para uma ActionDefinition.
- Guardrails executam primeiro:
  - Validam formato, normalizam dados, checam whitelists, limites e precondições.
  - Em caso de falha, o pipeline encerra com erro de guardrail.
- Policies executam depois:
  - Avaliam regras de autorização, compliance, escopo, risco e contexto.
  - Quando alguma policy bloqueia, retorna status “blocked_by_policy”.
- Elicitation (opcional):
  - Se configurada, solicita confirmação ou coleta dados adicionais do usuário.
- Execução da ferramenta (tool_fn):
  - A ação chama a função registrada em tools para executar a operação desejada.
- Retorno tipado:
  - O resultado é retornado via ExecutionResult: [result_executor.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/executor/result_executor.py).

**Policies vs Guardrails (Validações)**
- Guardrails:
  - Objetivo: impedir inputs malformados, inseguros ou fora de escopo técnico.
  - Ex.: sanitização de paths, limite de tamanho, formato de JSON, bloqueio de comandos perigosos.
- Policies:
  - Objetivo: decidir se “pode executar” sob regras de negócio/compliance/segurança organizacional.
  - Ex.: acesso a recursos sensíveis, cotas de uso, requer aprovação humana, horários permitidos, segregação por tenant.
- Integração por ação:
  - Em [ActionDefinition](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/actions/base.py), guardrails e policies são listas compostas; cada tupla pode representar (regra, mensagem) ou (regra, metadados), dependendo da implementação concreta.

**Ferramentas, Recursos e Prompts**
- Tools:
  - Centralizam funções invocáveis via MCP. Registro em [tools/register_tools.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/tools/register_tools.py).
  - Cada tool deve declarar nome, schema de entrada/saída e side-effects esperados.
- Resources:
  - Recursos expostos para leitura/consulta (ex.: arquivos, coleções, endpoints).
  - Registro em [resources/register_resources.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/resources/register_resources.py).
- Prompts:
  - Textos e instruções usadas em elicitation, system messages, ou guias contextuais.
  - Registro em [prompts/register_prompts.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/prompts/register_prompts.py).

**Deterministic vs Sampling**
- deterministic/:
  - Regras fixas e previsíveis para decisão/seleção de ações, sem intervenção de modelo.
- sampling/:
  - Estratégias orientadas por modelo para explorar/selecionar ações ou parâmetros, úteis quando múltiplos caminhos são possíveis e o custo/benefício muda conforme contexto.

**Executor e Resultados**
- Tipos:
  - ExecutionResult padroniza o retorno com status e campos auxiliares.
  - Ver: [result_executor.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/executor/result_executor.py).
- Contratos de executor:
  - Base para implementar orquestração, timeouts, retries e telemetria.
  - Ver: [base_executor.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/executor/base_executor.py).

**Configuração**
- Arquivo: [config/configuracao.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/config/configuracao.py).
- Sugestões típicas:
  - Leitura de .env e integração com variáveis sensíveis sem logá-las.
  - Parâmetros de porta, modo stdio/SSE, limites de recursos, caminhos base.

**Guardrails e Policies: Como Aproveitar**
- Padronizar contratos:
  - Definir função/assinatura comum para cada guardrail/policy, com retorno claro (pass/fail, razão).
- Schema-first:
  - Validar inputs/outputs com schemas tipados (pydantic ou jsonschema) em guardrails.
- Catálogo de políticas:
  - Criar políticas reutilizáveis: acesso a arquivos, rede, credenciais, cotas, horário, confirmação humana, tenant-boundaries.
- Observabilidade:
  - Telemetria por policy/guardrail para medir bloqueios, causas e ajustar regras.
- Elicitation consciente:
  - Usar prompts específicos que expliquem riscos e solicitem confirmação contextual.

**Simplificações Possíveis**
- Consolidar inicializações vazias:
  - Vários __init__.py estão vazios; mover documentação ou remover se não necessário ao empacotamento.
- Unificar mecanismo de registro:
  - tools, resources e prompts podem usar um único registro com descritores e carregamento automático.
- Pipeline único:
  - Implementar executor central que orquestra guardrails → policies → elicitation → tool, reduzindo espalhamento de lógica.
- Deterministic vs sampling:
  - Se não houver uso real de sampling, manter apenas deterministic para reduzir complexidade.
- Tipos e erros:
  - Expandir ExecutionResult com códigos padronizados e mapeamento para respostas MCP.

**Interação MCP**
- O servidor deve falar MCP (stdio/SSE) usando bibliotecas presentes no ambiente virtual.
- Pontos de integração:
  - Exposição de tools e resources conforme contratos MCP.
  - Serialização de resultados via tipos padronizados e controle de erros/policies.

**Nova Estrutura Domain-Driven Design**
- src/domain/entities/
  - Entidades de domínio representando tokens de autenticação para Calendly, Google Calendar e Outlook
  - CalendlyToken: [calendly_token.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/src/domain/entities/calendly_token.py)
  - GoogleCalendarToken: [google_calendar_token.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/src/domain/entities/google_calendar_token.py)
  - OutlookToken: [outlook_token.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/src/domain/entities/outlook_token.py)

- src/domain/repositories/
  - Interfaces de repositório abstratas para operações CRUD
  - CalendlyRepository: [calendly_repository.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/src/domain/repositories/calendly_repository.py)
  - GoogleCalendarRepository: [google_calendar_repository.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/src/domain/repositories/google_calendar_repository.py)
  - OutlookRepository: [outlook_repository.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/src/domain/repositories/outlook_repository.py)

**Camada de Infraestrutura de Banco de Dados**
- src/infra/database/
  - Configuração do banco MySQL: [config.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/src/infra/database/config.py)
  - Inicialização do banco: [init_db.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/src/infra/database/init_db.py)

- src/infra/database/models/
  - Modelos SQLAlchemy para persistência
  - CalendlyTokenModel: [calendly_token_model.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/src/infra/database/models/calendly_token_model.py)
  - GoogleCalendarTokenModel: [google_calendar_token_model.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/src/infra/database/models/google_calendar_token_model.py)
  - OutlookTokenModel: [outlook_token_model.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/src/infra/database/models/outlook_token_model.py)

- src/infra/database/repositories/
  - Implementações concretas dos repositórios
  - CalendlyRepositoryImpl: [calendly_repository_impl.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/src/infra/database/repositories/calendly_repository_impl.py)
  - GoogleCalendarRepositoryImpl: [google_calendar_repository_impl.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/src/infra/database/repositories/google_calendar_repository_impl.py)
  - OutlookRepositoryImpl: [outlook_repository_impl.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/src/infra/database/repositories/outlook_repository_impl.py)

**Scripts de Teste e Inicialização**
- scripts/
  - Inicialização do banco: [init_database.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/scripts/init_database.py)
  - Teste de conexão: [test_connection.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/scripts/test_connection.py)
  - Testes CRUD: [test_crud_operations.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/scripts/test_crud_operations.py)
  - Teste simples: [test_crud_simple.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/scripts/test_crud_simple.py)
  - Teste simples: [simple_test.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/scripts/simple_test.py)

**Estratégia de Testes**
- Testes unitários para entidades de domínio
- Testes de integração para repositórios e banco de dados
- Scripts automatizados para validação de CRUD operations
- Testes de conexão e inicialização do banco

**Referências Úteis (código)**
- actions: [base.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/actions/base.py)
- executor: [result_executor.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/executor/result_executor.py), [base_executor.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/executor/base_executor.py)
- policies: [__init__.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/policies/__init__.py)
- guardrails: [__init__.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/guardrails/__init__.py)
- tools: [register_tools.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/tools/register_tools.py)
- domain entities: [calendly_token.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/src/domain/entities/calendly_token.py)
- database config: [config.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/src/infra/database/config.py)
- resources: [register_resources.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/resources/register_resources.py)
- prompts: [register_prompts.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/prompts/register_prompts.py)
- servidor: [server.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/McpServerCompletBase/mcpserver/server.py)

**Próximos Passos Sugeridos**
- Implementar exemplos concretos de guardrails (path, tamanho, schema) e policies (acesso, cotas).
- Especificar o registro de tools/resources com schemas claros e validação automática.
- Criar o executor principal com telemetria e mapeamento de ExecutionResult para respostas MCP.
