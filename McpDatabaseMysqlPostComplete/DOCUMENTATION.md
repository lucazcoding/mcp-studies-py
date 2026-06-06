Aqui está o seu documento reescrito com **apenas os nomes dos arquivos**, sem os caminhos completos:

---

# MCP Server – Documentação Completa (Projeto Atual)

Este documento explica, em detalhe, o servidor MCP deste projeto: o que ele faz, por que foi desenhado assim, como se comunica com clientes, como usamos elicitation e sampling, como e por que passamos contexto, e o papel de cada arquivo e pasta. O objetivo é que qualquer estagiário técnico sênior consiga entender profundamente o funcionamento e as decisões de design do servidor MCP aqui implementado.

---

## 1. Visão Geral do Servidor MCP

* O servidor MCP é construído com FastMCP e roda via transporte HTTP “streamable-http”. Ele expõe:

  * Prompts (regras operacionais do servidor).
  * Tools (operações executáveis: ex., inserir/listar usuários).
  * Resources (informações consultáveis: ex., schema e usuários por banco).
* O MCP não adivinha nem escolhe opções por conta própria. Toda decisão crítica (qual banco, execução de INSERT) é controlada pelo servidor e pode exigir elicitation (perguntar) e, idealmente, sampling (confirmar).
* O projeto usa SQLAlchemy 2.0 no modo assíncrono para operar com Postgres (asyncpg), MySQL (aiomysql) e SQLite (aiosqlite). Para leitura de resources (schema/users) o servidor converte URLs para drivers síncronos (pymysql/psycopg2/pysqlite) e usa `create_engine` síncrono.

Referências:

* Servidor MCP: `server.py`
* Prompt principal: `prompt.py`
* Configurações (.env): `config.py`
* Modelos/Sessão/Engines: `models.py`, `session.py`, `engines.py`
* Utilitários MCP (elicitation/sampling): `elicitation.py`, `sampling.py`
* Logging: `async_logger.py`

---

## 2. Decisões Arquiteturais e Racional

* Separação clara entre “orquestração MCP” e “execução de banco”:

  * MCP decide quando e como chamar operações, e garante contratos via prompts/tools/resources.
  * SQLAlchemy e drivers fazem a parte de execução real no banco.
* “Banco sempre explícito”: todas as tools críticas exigem informar `database` (“postgres”, “mysql” ou “sqlite”). Se faltar, o servidor usa elicitation para pedir a escolha de forma controlada.
* “Confirmação antes de ação crítica”: sampling deveria confirmar intenções (ex.: INSERT) antes de executar. No projeto, sampling está comentado temporariamente por motivos de compatibilidade prática.
* Resources expostos com URIs padronizadas (`db://*/schema`, `db://*/users`) dão ao cliente (IA/agent) contexto real do sistema: schema atual e dados básicos. Isso ajuda a IA a se orientar sem “chutar”.
* Conversão de URLs assíncronas para síncronas nos Resources: `to_sync_url` troca, por exemplo, `postgresql+asyncpg` por `postgresql+psycopg2` na hora de inspecionar schema via `inspect(engine)` (que opera melhor com engine síncrona neste fluxo).

---

## 3. Estrutura de Pastas e Arquivos (Somente MCP Server)

```
mcp_server/
├── server.py               # MCP Server (FastMCP): prompts, tools e resources
├── prompt.py               # Prompt único explícito (regras e políticas)
├── config.py               # Carrega .env e define Settings (URLs por banco)
├── db/
│   ├── engines.py          # create_async_engine por banco (postgres/mysql/sqlite)
│   ├── session.py          # fábrica de sessão AsyncSession
│   └── models.py           # modelo User e Base (SQLAlchemy)
├── mcp_utils/
│   ├── elicitation.py      # pedir escolha de banco (Pydantic + Context.elicit)
│   └── sampling.py         # helper para confirmar intenção via LLM (comentado no uso)
├── logging/
│   └── async_logger.py     # log assíncrono simples
└── __init__.py
```

Pontos-chave:

* `server.py` é o “ponto de verdade” do servidor MCP: registra tudo que o cliente pode ver/chamar (prompts, tools, resources).
* `prompt.py` define uma versão estática do prompt (PROMPT_OBJ). Em `server.py`, também há um prompt decorado; ambos declaram políticas equivalentes (“nunca escolher banco”, “exigir database”, etc.). Manter um único prompt nomeado e coerente simplifica consumo por clientes.
* `db/engines.py` expõe engines assíncronos por banco; `server.py` usa `to_sync_url` para introspecção síncrona em resources.
* `mcp_utils/elicitation.py` formaliza elicitation com schema pydantic, garantindo que o valor escolhido seja um dentre três opções válidas.

---

## 4. Prompt do Servidor MCP

* Objetivo: impor regras operacionais explícitas para todas as interações.
* Conteúdo principal:

  * Nunca escolher banco por conta própria.
  * Toda tool exige o campo `database`.
  * Se faltar `database`, solicitar elicitation.
  * Para INSERT/UPDATE/DELETE, solicitar sampling.
* Onde fica:

  * Objeto estático: `prompt.py`
  * Prompt por decorator também em `server.py`
* Por que assim:

  * O prompt é o contrato de operação: a IA/cliente deve sempre obedecê-lo.
  * Ter o prompt registrado no servidor facilita clientes MCP a listarem e consumirem o contexto sem depender de lógica externa.

---

## 5. Tools (Operações do Servidor)

### list_users

* O que faz: retorna a lista de usuários do banco selecionado.
* Contrato: exige `database` explícito. Se inválido, o servidor retorna erro ou elicita.
* Implementação:

  * Resolve `engine` via `get_engine(database)` (`engines.py`).
  * Cria sessão assíncrona (`session.py`) e executa SQL simples via `text("SELECT...")`.
* Valor para IA:

  * Exemplo claro de tool “read” que ajuda a IA a consultar estado real.
  * Mantém coerência com resources (que também expõem usuários, porém via endpoint de leitura genérica).

### insert_user

* O que faz: insere um usuário com `name` e `email` no banco alvo.
* Fluxo:

  * Verifica se `database` é válido; se não, elicita escolha (via `elicitation.py`).
  * (Sampling deveria ser chamado para confirmar intenção; atualmente comentado por decisão prática).
  * Executa inserção via sessão assíncrona, commita e retorna `id`.
* Por que é crítica:

  * Afeta estado real do sistema (tabelas), logo deveria exigir sampling antes da execução em cenários ideais.

---

## 6. Resources (Contexto que o Servidor Expõe)

Existem dois grupos:

1. Genéricos com curinga:

   * `db://*/schema`: retorna o schema do banco solicitado (tabelas e colunas).
   * `db://*/users`: retorna usuários do banco solicitado.
2. Fixos por banco:

   * `db://mysql/schema`, `db://postgres/schema`, `db://sqlite/schema`
   * `db://mysql/users`, `db://postgres/users`, `db://sqlite/users`

Como funcionam:

* Para schema, usamos `inspect(create_engine(sync_url))` (`engines.py`) para obter colunas/tabelas.
* Para users, abrimos conexão síncrona e executamos `SELECT id, name, email FROM users`.

Por que ajudam a IA:

* Dão “mapa do território”: a IA consome o schema e dados básicos antes de propor operações.
* Reduzem alucinações: ao ver tabelas/colunas reais, a IA evita inventar campos.
* Permitem montar prompts de sistema mais ricos do lado do cliente.

---

## 7. Resource Helpers (server.py) – O que são e por que existem

### `to_sync_url(database: str) -> str`

* Troca o driver “async” das URLs por driver “sync” equivalente:

  * `mysql+aiomysql` → `mysql+pymysql`
  * `postgresql+asyncpg` → `postgresql+psycopg2`
  * `sqlite+aiosqlite` → `sqlite+pysqlite`
* Por que:

  * As rotinas de introspecção (`inspect`) e leitura síncrona nos resources funcionam de forma estável com `create_engine` síncrono.

### `extract_database(uri: str) -> str`

* Extrai o nome do banco a partir de uma URI de resource (`db://mysql/schema` → `mysql`).
* Por que:

  * Permite ter um único handler genérico (`db://*/...`) em vez de duplicar handlers por banco. Simplifica manutenção e amplia a cobertura.

---

## 8. Elicitation – Como, quando e por quê

* Implementação: `elicitation.py`
* Fluxo:

  * Define um schema Pydantic (`DatabaseChoice`) com literal limitado a “postgres”, “mysql”, “sqlite”.
  * Chama `ctx.elicit(...)` para solicitar ao cliente que escolha explicitamente o banco.
* Por que:

  * Obriga decisão consciente da infraestrutura alvo; evita ações perigosas em bancos errados.
  * Garante que os dados enviados às tools estejam válidos e completos.
* Como passamos contexto:

  * O MCP `Context` carrega `resource_uri`, sessão, mensagens e metadados úteis; nós usamos esse contexto para saber “onde estamos” e para pedir informação faltante via elicitation.

---

## 9. Sampling – Por que está comentado e quando usar

* Baseado em `sampling.py` e práticas de confirmação textual.
* Sampling é uma camada para validar fluxos sem executar efeitos reais.
* Limitação prática:

  * “Sampling not supported” ocorre quando a tool depende de efeitos reais (commit).
* Decisão de design atual:

  * Comentamos chamadas de `require_sampling` para priorizar operação real.
  * Mantemos obrigação conceitual de confirmação textual antes do write.

---

## 10. Passagem de Contexto – O que e por que passar

* Contexto inclui:

  * Prompt do servidor (regras e políticas)
  * Resources (schema, usuários)
  * Estado de sessão (mensagens anteriores, URI do resource)
* Por que passar:

  * Sem contexto, a IA inventa ou assume; com contexto, segue contratos e usa dados reais.

---

## 11. Comunicação com Clientes

* Transporte: `mcp.run(transport="streamable-http")`
* Protocolo: JSON-RPC no canal HTTP streamável.
* Operações expostas:

  * `list_tools` / `call_tool`
  * `list_prompts` / `get_prompt`
  * `list_resources` / `read_resource`

---

## 12. Configuração, Models, Sessão e Engines

### Settings e .env

* `config.py` carrega:

  * `POSTGRES_URL`
  * `MYSQL_URL`
  * `SQLITE_URL`

### Models

* `models.py`: `User(id, name, email)` com `DeclarativeBase`.

### Sessão

* `session.py`: `get_session_factory(engine)` retorna `sessionmaker` com `AsyncSession`.

### Engines

* `engines.py`: `create_async_engine` por banco e `get_engine(database)` para resolver o alvo.

---

## 13. Logs Assíncronos

* `async_logger.py`: `log_action(action, database, payload)` imprime um dicionário padronizado para rastreabilidade mínima.

---

## 14. Operação do Servidor

* Inicialização: ajuste `.env` e garanta tabelas existentes.
* Execução: `python server.py` com `streamable-http`.
* Consumo: clientes MCP usam `list_tools`, `list_prompts`, `list_resources`, `read_resource`, `call_tool`.

---

## 15. Tomada de Decisões e Trade-offs

* Resources síncronos: introspecção estável sem misturar async writes.
* Elicitation obrigatória para `database`: elimina risco de ações no banco errado.
* Sampling comentado: confirmações devem ser textuais antes do write.
* URIs de resources com curinga (`db://*/...`): reduz duplicação e mantém API previsível.

---

## 16. Boas Práticas e Próximos Passos

* Separar tools de leitura e escrita.
* Validar schema no startup (opcional).
* Telemetria: logs estruturados persistentes.
* Versionar prompt/tools: manter histórico de contratos e permitir rollback.

---

## 17. Resumo Rápido (Checklist Mental)

* MCP Server expõe regras (prompt), operações (tools) e contexto (resources).
* Toda operação precisa de `database`; se faltar, elicitation.
* Escrever no banco é crítico: confirme intenção com sampling textual, depois execute real.
* Resources dão à IA o mapa (schema/users) para decidir corretamente.
* Helpers (`to_sync_url`, `extract_database`) suportam resources genéricos e estáveis.
* Engines assíncronas para tools; conversão para síncrono na introspecção de resources.
* Logs garantem rastreabilidade mínima; podem evoluir para telemetria robusta.

