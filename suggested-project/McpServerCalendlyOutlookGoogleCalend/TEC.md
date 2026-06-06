# TEC — Documentação Técnica

## 1. Visão Geral do Sistema
- Objetivo do projeto
  - Disponibilizar, via protocolo MCP (Model Context Protocol), ferramentas para integração com Calendly, Google Calendar e Outlook, expostas como “tools” MCP e executadas sob um pipeline determinístico com validações e políticas.
- Problema que resolve
  - Uniformiza o acesso aos principais serviços de calendário (Calendly, Google, Outlook) por meio de uma API consistente para agentes/LLMs. Centraliza autenticação (API Key / OAuth), registra tools, controla execução e formata resultados de forma padronizada.
- Tipo de aplicação
  - Servidor MCP com endpoints de tools e resources, rodando localmente (streamable-http) com FastMCP e registrando ações específicas de calendário.
- Stack tecnológica
  - Python 3.13
  - universal-mcp (Applications/Integrations/Stores)
  - fastmcp (servidor MCP)
  - requests, pydantic-settings, sqlalchemy (resources)
  - Provedores instalados em modo editable:
    - universal-mcp-calendly, universal-mcp-google-calendar, universal-mcp-outlook
- Conceitos principais
  - ActionDefinition: contrato de uma ação executável (guardrails, policies, elicitation, tool_fn, sampling).
  - BaseExecutor: orquestra o pipeline de execução determinístico.
  - Integration: abstrai credenciais e cabeçalhos (API Key e OAuth).
  - App (provider): encapsula operações sobre a API externa (ex.: list_events).
  - Tools MCP: funções registradas e chamadas por clientes via MCP.
  - ExecutionResult: retorno tipado da execução, com campo result contendo o payload de sucesso.

## 2. Arquitetura Geral
- Estilo arquitetural
  - Modular com pipeline determinístico de execução. Padrão “Actions + Executor + Tools”. Integrações externas são injetadas nas Applications universais (universal_mcp_*).
- Diagrama textual
  - Client MCP → FastMCP (Server)
    → register_resources | register_tools
    → Tool Handler → BaseExecutor
    → ActionDefinition (guardrails → policies → elicitation → tool_fn)
    → tool_fn constrói App com Integration → universal_mcp_* App
    → HTTP (requests) para Calendly/Google/Outlook → Resposta padronizada (ExecutionResult → dict)
- Componentes principais
  - Server: inicializa e registra resources/tools/prompts [server.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/server.py).
  - Tools registry: expõe handlers MCP e delega ao BaseExecutor [register_tools.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/tools/register_tools.py).
  - Actions: definem tool_fn e o contrato de execução (Google, Calendly, Outlook) [google_calendar_actions.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/actions/google_calendar_actions.py), [calendly_actions.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/actions/calendly_actions.py), [outlook_actions.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/actions/outlook_actions.py).
  - Executor: implementa o pipeline determinístico [base_executor.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/executor/base_executor.py).
  - Result formatting: padroniza saída ao cliente [result_executor.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/executor/result_executor.py), [result_helper.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/helpers/result_helper.py).
  - Integrations: implementam credenciais e cabeçalhos [google_calendar_integration.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/integrations/google_calendar_integration.py), [calendly_integration.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/integrations/calendly_integration.py), [outlook_integration.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/integrations/outlook_integration.py).
  - Providers (Applications universais): universal_mcp_calendly, universal_mcp_google_calendar, universal_mcp_outlook (em providers/, instalados no venv).
- Scheduling (ações genéricas): camada de roteamento que expõe tools genéricas (create/list) e mapeia parâmetros comuns para cada provedor [scheduling_actions.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/actions/scheduling_actions.py).
- Comunicação entre componentes
  - Tools MCP → BaseExecutor (guardrails/policies/elicitation/tool_fn) → tool_fn cria Application com Integration → Application universal_mcp_* faz HTTP → retorna dict → ExecutionResult → ResultHelper → resposta MCP.

## 3. Estrutura de Pastas e Responsabilidades
### mcpserver/server.py
- Responsabilidade
  - Ponto de entrada do servidor MCP; instancia FastMCP e registra resources, tools e prompts; registra tools de Google Calendar, Calendly e (quando habilitado) Outlook.
- Por que existe
  - Centraliza boot do servidor e registro dos módulos MCP.
- Quem chama
  - Linha de comando (python -m mcpserver.server) ou módulo principal.
- Quem depende
  - register_resources, register_tools, register_prompts.
- Referência: [server.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/server.py)

### mcpserver/tools/register_tools.py
- Responsabilidade
  - Registrar tools MCP (ex.: exemplos de teste) e conjuntos de tools de Google Calendar/Calendly/Outlook, ligando as tools às Actions via BaseExecutor.
- Por que existe
  - Expor funções invocáveis via protocolo MCP.
- Quem chama
  - server.py ao inicializar.
- Quem depende
  - Actions, BaseExecutor, ResultHelper.
- Referência: [register_tools.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/tools/register_tools.py)

### mcpserver/actions/base.py
- Responsabilidade
  - Definir o contrato ActionDefinition (nome, guardrails, policies, elicitation, tool_fn, sampling).
- Por que existe
  - Criar um tipo claro e padronizado para Actions.
- Quem chama
  - Módulos de ações; BaseExecutor consome suas propriedades.
- Referência: [base.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/actions/base.py)

### mcpserver/actions/google_calendar_actions.py
- Responsabilidade
  - Declarar ações de listagem e criação de eventos; construir o GoogleCalendarApp com Integration OAuth.
- Por que existe
  - Encapsular a lógica de negócio do Google Calendar como Actions.
- Quem chama
  - register_tools → registradores de Google.
- Quem depende
  - Integration [google_calendar_integration.py]; App universal_mcp_google_calendar.
- Referência: [google_calendar_actions.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/actions/google_calendar_actions.py)

### mcpserver/actions/calendly_actions.py
- Responsabilidade
  - Expor Actions para validar token, listar eventos, listar tipos de reunião e criar single-use link no Calendly.
- Por que existe
  - Fornecer tools MCP mapeadas às operações do CalendlyApp.
- Quem chama
  - register_tools → registradores de Calendly.
- Quem depende
  - Integration [calendly_integration.py]; App universal_mcp_calendly.
- Referência: [calendly_actions.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/actions/calendly_actions.py)

### mcpserver/actions/outlook_actions.py
- Responsabilidade
  - Expor Actions para listar e criar eventos no Outlook; construir OutlookApp com Integration OAuth.
- Por que existe
  - Disponibilizar operações do Microsoft Graph (Calendar) como tools MCP.
- Quem chama
  - register_tools → registradores de Outlook.
- Quem depende
  - Integration [outlook_integration.py]; App universal_mcp_outlook.
- Referência: [outlook_actions.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/actions/outlook_actions.py)

### mcpserver/actions/scheduling_actions.py
- Responsabilidade
  - Expor ações genéricas de agendamento que funcionam sobre múltiplos provedores com uma única interface.
- Ações
  - scheduling_create_event: cria evento (Google/Outlook) ou gera link (Calendly).
  - scheduling_list_events: lista eventos/agendamentos no provedor indicado.
- Como funciona
  - Recebe provider_type e parâmetros genéricos e mapeia para as ações específicas de cada provedor.
  - Google
    - create: summary ← subject; time_zone ← timezone; exige client_id, client_secret, refresh_token.
    - list: max_results, time_min/time_max; exige client_id, client_secret, refresh_token.
  - Outlook
    - create: usa subject, timezone; exige client_id, client_secret, refresh_token.
    - list: usa max_results, start, end, timezone; exige client_id, client_secret, refresh_token.
  - Calendly
    - create: personal_access_token ← api_key; usa event_type_uri, max_event_count.
    - list: personal_access_token ← api_key; aceita count, status, min_start_time, max_start_time.
- Observação
  - A camada genérica chama internamente as actions específicas via BaseExecutor. O handler MCP utiliza ResultHelper para padronizar o retorno ao cliente.

### mcpserver/executor/base_executor.py
- Responsabilidade
  - Implementar o pipeline determinístico de execução: guardrails → policies → elicitation → tool_fn → (opcional) sampling; capturar exceções.
- Por que existe
  - Orquestrar a execução das Actions de maneira previsível e testável.
- Quem chama
  - Tools registradas.
- Quem depende
  - Actions; ExecutionResult para retorno.
- Referência: [base_executor.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/executor/base_executor.py)

### mcpserver/executor/result_executor.py
- Responsabilidade
  - Modelo tipado de retorno (ExecutionResult) com helpers (is_success, get_error_details).
- Por que existe
  - Evitar contratos frágeis baseados em dict.
- Quem chama
  - BaseExecutor e ResultHelper.
- Referência: [result_executor.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/executor/result_executor.py)

### mcpserver/helpers/result_helper.py
- Responsabilidade
  - Converter ExecutionResult em dict padrão para retorno ao cliente MCP.
- Por que existe
  - Uniformizar respostas e centralizar a formatação.
- Quem chama
  - Tools MCP após executar o BaseExecutor.
- Referência: [result_helper.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/helpers/result_helper.py)

### mcpserver/integrations/calendly_integration.py
- Responsabilidade
  - Integration de API Key para Calendly: fornece Authorization e get_credentials() {"api_key": ...}.
- Por que existe
  - Adaptar o pipeline universal_mcp à forma de credencial de Calendly.
- Quem chama
  - tool_fns de Calendly.
- Referência: [calendly_integration.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/integrations/calendly_integration.py)

### mcpserver/integrations/google_calendar_integration.py
- Responsabilidade
  - Integration OAuth para Google Calendar: troca refresh_token por access_token e injeta Bearer.
- Por que existe
  - Oferecer fluxo sem banco, obtendo access_token on-demand.
- Quem chama
  - tool_fns de Google.
- Referência: [google_calendar_integration.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/integrations/google_calendar_integration.py)

### mcpserver/integrations/outlook_integration.py
- Responsabilidade
  - Integration OAuth para Outlook (Microsoft Graph): usa refresh_token para obter access_token e injeta Bearer.
- Por que existe
  - Integrar com Graph Calendar mantendo o padrão universal_mcp.
- Quem chama
  - tool_fns de Outlook.
- Referência: [outlook_integration.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/integrations/outlook_integration.py)

### mcpserver/resources/register_resources.py
- Responsabilidade
  - Expor resource MCP (ex.: “db://mysql/teste”) – placeholder para integração futura com MySQL.
- Por que existe
  - Demonstração de resource; espaço para adicionar leitura de banco.
- Quem chama
  - server.py.
- Referência: [register_resources.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/resources/register_resources.py)

### providers/*
- Responsabilidade
  - Cópias de referência dos providers universais (calendly, google_calendar, outlook) com Apps e servers MCP.
- Por que existe
  - Desenvolvimento local, testes e instalação editable (pip install -e).
- Quem chama
  - Actions/Tools; Apps são importadas preferencialmente do pacote instalado (ex.: universal_mcp_calendly.app).
- Referências
  - [providers/calendly/src/universal_mcp_calendly/app.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/providers/calendly/src/universal_mcp_calendly/app.py)
  - [providers/google_calendar/src/universal_mcp_google_calendar/app.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/providers/google_calendar/src/universal_mcp_google_calendar/app.py)
  - [providers/outlook/src/universal_mcp_outlook/app.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/providers/outlook/src/universal_mcp_outlook/app.py)

## 4. Fluxo Completo de Execução
1. Inicialização
   - Execução de [server.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/server.py): instancia FastMCP com nome e porta do settings.
2. Registro
   - Chama registradores: resources, tools e prompts; inclui registradores de Google, Calendly e (quando habilitado) Outlook.
3. Chamadas
   - Cliente MCP invoca uma tool específica (ex.: google_calendar_list_events) ou uma tool genérica (ex.: scheduling_create_event) → o handler chama BaseExecutor.execute_action(action, domain_params). No caso genérico, a action roteia para a action do provedor adequado.
4. Transformação
   - BaseExecutor executa: guardrails (MVP vazios) → policies (MVP vazias) → elicitation (vazio) → tool_fn.
   - tool_fn cria Integration e App universal_mcp_*, realiza a operação (list/create) via HTTP.
   - Retorno é encapsulado em ExecutionResult com status e payload em result.
5. Resposta
   - ResultHelper converte ExecutionResult em dict uniforme para o cliente MCP.

## 5. Explicação Detalhada do Código
### ActionDefinition (actions/base.py)
- Responsabilidade
  - Definir a ação executável no pipeline.
- Campos
  - name, guardrails, policies, elicitation, tool_fn, sampling.
- Papel arquitetural
  - Contrato estável consumido pelo Executor.

### Executor (executor/base_executor.py)
- Responsabilidade
  - Orquestrar guardrails → policies → elicitation → tool_fn; encadear sampling quando aplicável; capturar exceções.
- Método
  - execute_action(ctx, action, domain_params) → ExecutionResult.

### ResultHelper (helpers/result_helper.py)
- Responsabilidade
  - Desenrolar ExecutionResult em resposta uniforme (dict) para o cliente.

### Google Calendar – Actions (actions/google_calendar_actions.py)
- Responsabilidade
  - Montar GoogleCalendarApp com GoogleCalendarOAuthIntegration; listar e criar eventos.
- Principais funções
  - _build_app(client_id, client_secret, refresh_token) → GoogleCalendarApp
  - google_calendar_list_events_fn(...)
  - google_calendar_create_event_fn(...)

### Calendly – Actions (actions/calendly_actions.py)
- Responsabilidade
  - Montar CalendlyApp com API Key Integration; operações de usuário, eventos, tipos e single-use link.
- Principais funções
  - _get_calendly_app_class() → preferir universal_mcp_calendly.app (fallback local só em dev)
  - _build_app(personal_access_token) → CalendlyApp
  - calendly_get_current_user_fn, calendly_list_events_fn, calendly_list_event_types_fn, calendly_create_scheduling_link_fn

### Outlook – Actions (actions/outlook_actions.py)
- Responsabilidade
  - Montar OutlookApp com OutlookOAuthIntegration; listar e criar eventos via Microsoft Graph.
- Principais funções
  - _build_app(client_id, client_secret, refresh_token) → OutlookApp
  - outlook_list_calendar_events_fn(...)
  - outlook_create_calendar_event_fn(...)

### Integrações
- GoogleCalendarOAuthIntegration
  - Troca refresh_token por access_token e injeta Bearer nos headers.
- CalendlyApiKeyIntegration
  - Usa API Key; fornece headers e get_credentials para o App.
- OutlookOAuthIntegration
  - Usa refresh_token para obter access_token e injeta Bearer; integra com endpoints do Graph.

## 6. Fluxo de Dados
- Origem
  - Credenciais via parâmetros de entrada (client_id, client_secret, refresh_token, API Key).
- Transformações
  - tool_fn monta Integration → App universal_mcp_* efetua HTTP e retorna JSON.
- Persistência
  - MVP: sem banco. Access tokens mantidos em memória do processo.
- Retorno
  - ExecutionResult(status, result|error) → ResultHelper → dict uniforme.

## 7. Integrações Externas
- Google Calendar
  - OAuth; endpoints REST de eventos (listar/criar).
- Calendly
  - API Key; endpoints users/me, event_types, scheduled_events, scheduling_links.
- Outlook (Microsoft Graph)
  - OAuth; endpoints v1.0/me/calendar/events (listar) e v1.0/me/calendar/events (criar).

## 8. Estados e Contexto
- Stateless
  - Execuções independentes; sem sessão persistente.
- Memória
  - Access tokens podem ser mantidos em memória pela Integration durante o processo.
- Cache
  - Sem cache explícito; token é lazy-fetched.

## 9. Decisões Técnicas Importantes
- Uso de universal_mcp
  - Reduz código HTTP cliente e padroniza integrações.
- Pipeline com BaseExecutor
  - Separa regras (guardrails/policies) da execução (tool_fn). Facilita testes/extensões.
- Ferramentas genéricas (Scheduling)
  - Reduz acoplamento do cliente aos provedores e permite trocar provedor por parâmetro.
- Pacotes instalados em editable
  - Evita divergência entre fontes locais e o que roda no venv; padroniza imports.
- Contrato de retorno
  - ExecutionResult expõe payload em result. Consumidores devem ler result, não value.

## 10. Problemas e Pontos de Atenção
- Divergência de imports
  - Preferir universal_mcp_* instalados; usar fallbacks locais apenas em desenvolvimento.
- Dependências requests/urllib3
  - RequestsDependencyWarning indica versões fora da matriz suportada; fixar versões em requirements quando necessário.
- Falhas de OAuth
  - Tokens inválidos geram 400/401; log detalhado ajuda diagnóstico.
- Portas ocupadas
  - O servidor pode falhar ao subir se a porta estiver em uso.
- Telemetria
  - Logs mostram erro de analytics opcional (track_app_loaded); não afeta o fluxo das tools.
- Contrato de ExecutionResult
  - Acessar result ao invés de value evita AttributeError em consumidores.
- Encadeamento em Scheduling
  - Ao rotear via Scheduling, garantir que o retorno final ao cliente seja um dict padronizado (usar ResultHelper). Ajustes podem ser necessários para evitar retorno de objetos aninhados.

## 11. Melhorias Arquiteturais Sugeridas
- Padronizar imports de Apps
  - Remover fallbacks locais em ambientes de produção; garantir pip install -e no setup.
- Guardrails e Policies
  - Adicionar validações (datas, timezones, limites) e regras de autorização onde aplicável.
- Observabilidade
  - Logs estruturados e métricas no Executor e nas tool_fns; latência e status das chamadas.
- Gestão de credenciais
  - Introduzir store segura para produção (secret manager/KeyVault).
- Testes
  - Cobrir tool_fns e integrações com testes unitários e mocks; CI com lint/typecheck.
- Resiliência
  - Timeouts e retries exponenciais configuráveis nas chamadas HTTP.

## 12. Scripts de Teste
- Google Calendar: [scripts/test_calendar_tools.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/scripts/test_calendar_tools.py)
- Calendly: [scripts/test_calendly_tools.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/scripts/test_calendly_tools.py)
- Outlook: [scripts/test_outlook_calendar_tools.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/scripts/test_outlook_calendar_tools.py)
- Tools genéricas: [scripts/test_scheduling_mcp_tools.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/scripts/test_scheduling_mcp_tools.py)
- Observações
  - Scripts priorizam import via pacotes instalados e, quando necessário, injetam o site-packages do venv no sys.path.
  - Consumidores devem acessar ExecutionResult.result para ler o payload de sucesso.

## 13. Resumo Técnico Final
Este servidor MCP organiza integrações de calendário em torno de um pipeline determinístico (ActionDefinition + BaseExecutor). Cada tool MCP registrada aciona uma Action com passos claros: guardrails/policies (MVP vazios) → elicitation (opcional) → execução determinística (tool_fn). As tool_fns constroem Applications dos providers (universal_mcp_*) com Integrations adequadas (API Key para Calendly; OAuth para Google e Outlook). As Applications gerenciam HTTP e retornam JSON, que o executor converte em ExecutionResult. ResultHelper formata a resposta final para o cliente MCP. A padronização em torno de universal_mcp, o contrato do ExecutionResult e a estrutura modular tornam o sistema extensível, testável e pronto para endurecimento com guardrails/policies reais, observabilidade e gestão segura de credenciais.

## 14. Estado Atual (Funciona / Não Funciona)
- Funciona
  - Google Calendar: criação e listagem de eventos, tanto via tools específicas quanto via scheduling_create_event e scheduling_list_events (roteamento).
  - Outlook Calendar: criação e listagem de eventos via tools específicas e via scheduling.
  - Elicitation de coleta de dados (ConsultaDados) antes da execução nas tools genéricas, com schema dinâmico e injeção em domain_params.
  - Suporte a clientes que só enviam message:str, aceitando linhas chave:valor para preencher campos obrigatórios.
- Não funciona ou depende de configuração
  - Calendly: falha 401 quando API Key/token inválidos ou ausentes.
  - Clientes que respondem elicitation com texto livre sem formato chave:valor: o servidor reapresenta a elicitation até receber os campos exigidos.
- Ajustes recentes
  - Removida confirmação prematura na action do Google; confirmação pode ser centralizada no Scheduling após coleta.
  - ExecutionResult ganhou helper make_error para padronizar respostas de erro.

## 15. Interação Cliente/IA (Somente message:str)
- Quando o servidor pedir campos via ConsultaDadosDynamicSchema, responda com linhas chave:valor:
  - subject: Reunião de teste
  - start_datetime: 2026-03-15T12:00:00
  - end_datetime: 2026-03-15T13:00:00
  - timezone: America/Sao_Paulo
- O servidor valida e injeta os valores; em seguida executa a criação/listagem.
- Se faltar algum campo, a elicitation reaparece até o preenchimento correto.

## 16. Casos de Sucesso Almejados (MVP)
- Google via scheduling_create_event com coleta de subject/start/end/timezone e criação bem-sucedida.
- Outlook via scheduling_create_event com coleta de subject/start/end/timezone e criação bem-sucedida.
- Calendly via scheduling_create_event com coleta de personal_access_token e event_type_uri e geração de link (com token válido).
- Listagens via scheduling_list_events para os três provedores, com credenciais válidas.
- Caso 1 (mensagem completa): usuário envia título, data/hora e demais campos claros → fluxo não entra em ConsultaDados e segue direto para o elicit de Confirmação da Execução; após confirmar, executa a ação (criar/listar).
- Outros casos com campos faltando: fluxo passa primeiro por ConsultaDados, pedindo somente os campos ausentes; após preenchidos, segue para o elicit de Confirmação da Execução e, confirmado, executa a ação.

## 17. Problemas Enfrentados (Específicos e Gerais)
- Específicos
  - IA preenchendo datas/títulos não fornecidos: mitigado forçando coleta via ConsultaDados (force_fields) antes de executar.
  - Elicitation repetida: ocorria quando o cliente respondia em texto livre; resolvido aceitando sintaxe chave:valor e validando estritamente.
  - Confirmação com dados inventados: removida do provider Google; confirmação pode ocorrer depois da coleta no Scheduling.
  - Warnings de dependências (requests/urllib3) e erro de analytics capture; não bloqueiam execução.
- Gerais
  - Necessidade de o cliente/IA transformar linguagem natural em campos exigidos pelo schema (ou chave:valor) e manter a sessão até concluir.
  - Tokens inválidos ou ausentes geram 401/400, exigindo logs claros e validações de entrada.

## 18. Mudanças Relevantes no Código (Atual)
- Coleta dinâmica e injeção de parâmetros
  - [ConsultaDados.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/elicitation/ConsultaDados.py): adicionados force_fields, input_mode ("text" por padrão), schema dinâmico por campos e injeção em domain_params.
- Elicitation no Scheduling
  - [scheduling_actions.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/actions/scheduling_actions.py): consulta_dados_elicitation força coleta de subject/start_datetime/end_datetime/timezone (Google/Outlook) e personal_access_token/event_type_uri (Calendly) antes da execução.
- Confirmação no Provider
  - [google_calendar_actions.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/actions/google_calendar_actions.py): elicitation removida na action de criação para evitar confirmar placeholders; confirmação pode ser adicionada no Scheduling.
- Formato de erro padronizado
  - [result_executor.py](file:///c:/Users/corre/OneDrive/Documents/StudiesWork/suggested-project/McpServerCalendlyOutlookGoogleCalend/mcpserver/executor/result_executor.py): adicionado make_error(msg) para respostas determinísticas em erro.
