# Guia Completo de MCP para Iniciantes

## 📚 Índice
1. [O que é MCP?](#o-que-é-mcp)
2. [Instalação](#instalação)
3. [Conceitos Fundamentais](#conceitos-fundamentais)
4. [Seu Primeiro Servidor](#seu-primeiro-servidor)
5. [Recursos (Resources)](#recursos-resources)
6. [Ferramentas (Tools)](#ferramentas-tools)
7. [Prompts](#prompts)
8. [Recursos Avançados](#recursos-avançados)

---

## O que é MCP?

**MCP** significa **Model Context Protocol** (Protocolo de Contexto de Modelo). É uma forma padronizada de conectar aplicações de IA (como o Claude) a dados e funcionalidades.

### Analogia Simples
Pense no MCP como um **garçom em um restaurante**:
- Você (IA) quer informações ou quer fazer algo
- O garçom (MCP) busca essas informações ou executa ações
- A cozinha (seu servidor MCP) prepara/fornece o que foi pedido

### Por que usar MCP?
- ✅ **Padronização**: Uma única forma de conectar qualquer IA a qualquer fonte de dados
- ✅ **Segurança**: Controle total sobre o que a IA pode acessar
- ✅ **Flexibilidade**: Conecte bancos de dados, APIs, arquivos locais, etc.

---

## Instalação

### Opção 1: Com UV (Recomendado)
```bash
# Criar um novo projeto
uv init meu-servidor-mcp
cd meu-servidor-mcp

# Adicionar MCP ao projeto
uv add "mcp[cli]"
```

### Opção 2: Com PIP
```bash
pip install "mcp[cli]"
```

### Testar a Instalação
```bash
uv run mcp
```

---

## Conceitos Fundamentais

### 1. **Servidor (Server)**
É o seu programa que fornece dados e funcionalidades para a IA.

### 2. **Recursos (Resources)**
São como **páginas de leitura** - fornecem informações mas não fazem ações.

**Exemplo**: Ler conteúdo de um arquivo, consultar configurações.

### 3. **Ferramentas (Tools)**
São como **botões de ação** - executam operações e têm efeitos colaterais.

**Exemplo**: Enviar email, calcular algo, criar arquivo.

### 4. **Prompts**
São **modelos reutilizáveis** de conversas com a IA.

**Exemplo**: Template para revisar código, gerar relatórios.

---

## Seu Primeiro Servidor

Vamos criar um servidor simples com uma calculadora:

```python
# arquivo: meu_servidor.py
from mcp.server.fastmcp import FastMCP

# Criar o servidor
mcp = FastMCP("Minha Calculadora")

# Adicionar uma ferramenta de soma
@mcp.tool()
def somar(a: int, b: int) -> int:
    """Soma dois números"""
    return a + b

# Adicionar uma ferramenta de multiplicação
@mcp.tool()
def multiplicar(a: int, b: int) -> int:
    """Multiplica dois números"""
    return a * b

# Executar o servidor
if __name__ == "__main__":
    mcp.run(transport="streamable-http", json_response=True)
```

### Como executar:
```bash
uv run meu_servidor.py
```

### Como testar com Claude Code:
```bash
# Execute o servidor primeiro, depois:
claude mcp add --transport http minha-calc http://localhost:8000/mcp
```

---

## Recursos (Resources)

**Recursos** são para **fornecer informações** à IA sem executar ações.

### Exemplo 1: Recurso Simples
```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Servidor de Documentos")

# Recurso que retorna configurações
@mcp.resource("config://configuracoes")
def obter_configuracoes() -> str:
    """Retorna as configurações do sistema"""
    return """{
        "tema": "escuro",
        "idioma": "pt-br",
        "debug": false
    }"""
```

### Exemplo 2: Recurso Dinâmico
```python
# Recurso com parâmetros (use {nome} no caminho)
@mcp.resource("arquivo://documentos/{nome}")
def ler_documento(nome: str) -> str:
    """Lê um documento pelo nome"""
    # Aqui você normalmente leria de um arquivo real
    return f"Conteúdo do documento: {nome}"
```

### Quando usar Resources:
- ✅ Ler arquivos
- ✅ Consultar configurações
- ✅ Buscar informações em banco de dados (apenas leitura)
- ❌ NÃO use para ações que modificam dados

---

## Ferramentas (Tools)

**Ferramentas** são para **executar ações** e podem modificar dados.

### Exemplo 1: Ferramenta Básica
```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Ferramentas Úteis")

@mcp.tool()
def obter_clima(cidade: str, unidade: str = "celsius") -> str:
    """Obtém o clima de uma cidade"""
    # Aqui você chamaria uma API real de clima
    return f"Clima em {cidade}: 22°{unidade[0].upper()}"
```

### Exemplo 2: Ferramenta com Progresso
```python
from mcp.server.fastmcp import Context, FastMCP
from mcp.server.session import ServerSession

mcp = FastMCP("Tarefas Longas")

@mcp.tool()
async def tarefa_demorada(
    nome_tarefa: str, 
    ctx: Context[ServerSession, None],
    etapas: int = 5
) -> str:
    """Executa uma tarefa com atualizações de progresso"""
    
    # Avisar que começou
    await ctx.info(f"Iniciando: {nome_tarefa}")
    
    # Executar cada etapa
    for i in range(etapas):
        progresso = (i + 1) / etapas
        await ctx.report_progress(
            progress=progresso,
            total=1.0,
            message=f"Etapa {i + 1}/{etapas}"
        )
        await ctx.debug(f"Completei etapa {i + 1}")
    
    return f"Tarefa '{nome_tarefa}' concluída!"
```

### Exemplo 3: Saída Estruturada
```python
from pydantic import BaseModel, Field

class DadosClima(BaseModel):
    """Estrutura de dados do clima"""
    temperatura: float = Field(description="Temperatura em Celsius")
    umidade: float = Field(description="Percentual de umidade")
    condicao: str
    velocidade_vento: float

@mcp.tool()
def clima_completo(cidade: str) -> DadosClima:
    """Retorna dados completos do clima"""
    return DadosClima(
        temperatura=22.5,
        umidade=45.0,
        condicao="ensolarado",
        velocidade_vento=5.2
    )
```

### Quando usar Tools:
- ✅ Fazer cálculos
- ✅ Enviar emails
- ✅ Criar/modificar arquivos
- ✅ Chamar APIs externas
- ✅ Processar dados

---

## Prompts

**Prompts** são modelos de conversação reutilizáveis.

### Exemplo 1: Prompt Simples
```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Assistente de Código")

@mcp.prompt(title="Revisar Código")
def revisar_codigo(codigo: str) -> str:
    """Cria prompt para revisar código"""
    return f"Por favor, revise este código:\n\n{codigo}"
```

### Exemplo 2: Prompt com Conversa
```python
from mcp.server.fastmcp.prompts import base

@mcp.prompt(title="Assistente de Debug")
def ajudar_debug(erro: str) -> list[base.Message]:
    """Cria uma conversa para ajudar com debug"""
    return [
        base.UserMessage("Estou vendo este erro:"),
        base.UserMessage(erro),
        base.AssistantMessage("Vou ajudar com isso. O que você já tentou?")
    ]
```

### Exemplo 3: Prompt com Estilos
```python
@mcp.prompt(title="Gerador de Saudações")
def gerar_saudacao(nome: str, estilo: str = "amigavel") -> str:
    """Gera uma saudação personalizada"""
    estilos = {
        "amigavel": "Escreva uma saudação calorosa e amigável",
        "formal": "Escreva uma saudação formal e profissional",
        "casual": "Escreva uma saudação casual e descontraída"
    }
    
    texto = estilos.get(estilo, estilos["amigavel"])
    return f"{texto} para alguém chamado {nome}."
```

---

## Recursos Avançados

### 1. **Context (Contexto)**

O Context fornece acesso a capacidades especiais do MCP:

```python
from mcp.server.fastmcp import Context, FastMCP
from mcp.server.session import ServerSession

mcp = FastMCP("Exemplo com Contexto")

@mcp.tool()
async def ferramenta_completa(
    valor: int,
    ctx: Context[ServerSession, None]
) -> str:
    """Ferramenta que usa todos os recursos do contexto"""
    
    # Logs em diferentes níveis
    await ctx.debug("Mensagem de debug")
    await ctx.info("Mensagem informativa")
    await ctx.warning("Aviso")
    await ctx.error("Erro (apenas exemplo)")
    
    # Reportar progresso
    await ctx.report_progress(
        progress=0.5,
        total=1.0,
        message="50% completo"
    )
    
    # Ler um recurso
    conteudo = await ctx.read_resource("config://configuracoes")
    
    return "Processamento completo!"
```

### 2. **Lifespan (Ciclo de Vida)**

Gerencie recursos que precisam ser inicializados/finalizados:

```python
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator
from dataclasses import dataclass

class BancoDados:
    """Simulação de banco de dados"""
    
    @classmethod
    async def conectar(cls) -> "BancoDados":
        """Conecta ao banco"""
        print("🔌 Conectado ao banco!")
        return cls()
    
    async def desconectar(self) -> None:
        """Desconecta do banco"""
        print("👋 Desconectado do banco!")
    
    def consultar(self) -> str:
        return "Resultado da consulta"

@dataclass
class ContextoApp:
    """Contexto da aplicação"""
    db: BancoDados

@asynccontextmanager
async def ciclo_vida(server: FastMCP) -> AsyncIterator[ContextoApp]:
    """Gerencia o ciclo de vida da aplicação"""
    # Inicializar ao começar
    db = await BancoDados.conectar()
    try:
        yield ContextoApp(db=db)
    finally:
        # Limpar ao encerrar
        await db.desconectar()

# Criar servidor com ciclo de vida
mcp = FastMCP("Minha App", lifespan=ciclo_vida)

@mcp.tool()
def consultar_db(ctx: Context[ServerSession, ContextoApp]) -> str:
    """Ferramenta que usa recursos inicializados"""
    db = ctx.request_context.lifespan_context.db
    return db.consultar()
```

### 3. **Imagens**

Trabalhe com imagens de forma simples:

```python
from PIL import Image as PILImage
from mcp.server.fastmcp import FastMCP, Image

mcp = FastMCP("Processador de Imagens")

@mcp.tool()
def criar_miniatura(caminho_imagem: str) -> Image:
    """Cria uma miniatura de uma imagem"""
    img = PILImage.open(caminho_imagem)
    img.thumbnail((100, 100))
    return Image(data=img.tobytes(), format="png")
```

### 4. **Ícones**

Adicione ícones visuais ao seu servidor:

```python
from mcp.server.fastmcp import FastMCP, Icon

# Criar ícone
icone = Icon(
    src="icone.png",
    mimeType="image/png",
    sizes="64x64"
)

# Adicionar ao servidor
mcp = FastMCP(
    "Meu Servidor",
    website_url="https://exemplo.com",
    icons=[icone]
)

# Adicionar a ferramentas
@mcp.tool(icons=[icone])
def minha_ferramenta():
    """Ferramenta com ícone"""
    return "resultado"
```

### 5. **Elicitation (Solicitação de Dados)**

Peça informações adicionais ao usuário:

```python
from pydantic import BaseModel, Field

class PreferenciasReserva(BaseModel):
    """Schema para coletar preferências"""
    verificar_alternativa: bool = Field(
        description="Gostaria de verificar outra data?"
    )
    data_alternativa: str = Field(
        default="2024-12-26",
        description="Data alternativa (AAAA-MM-DD)"
    )

@mcp.tool()
async def reservar_mesa(
    data: str,
    hora: str,
    num_pessoas: int,
    ctx: Context[ServerSession, None]
) -> str:
    """Reserva uma mesa verificando disponibilidade"""
    
    # Verificar se a data está disponível
    if data == "2024-12-25":
        # Data indisponível - perguntar ao usuário
        resultado = await ctx.elicit(
            message=f"Não há mesas disponíveis para {num_pessoas} pessoas em {data}. Gostaria de tentar outra data?",
            schema=PreferenciasReserva
        )
        
        if resultado.action == "accept" and resultado.data:
            if resultado.data.verificar_alternativa:
                return f"[SUCESSO] Reservado para {resultado.data.data_alternativa}"
            return "[CANCELADO] Nenhuma reserva feita"
        return "[CANCELADO] Reserva cancelada"
    
    # Data disponível
    return f"[SUCESSO] Reservado para {data} às {hora}"
```

---

### 6. **Completions (Auto-completar)**

**O que é:** Sistema de sugestões automáticas para ajudar o usuário a preencher argumentos de prompts e recursos.

**Onde funciona:** Implementado no **servidor**, usado pelo **cliente**.

**Analogia:** Como o Google sugere palavras enquanto você digita.

```python
from mcp.server.fastmcp import FastMCP, Context

mcp = FastMCP("Servidor GitHub")

@mcp.resource("github://{owner}/{repo}")
def obter_repositorio(owner: str, repo: str) -> str:
    """Acessa um repositório do GitHub"""
    return f"Dados do repo {owner}/{repo}"

# O servidor pode fornecer sugestões de auto-completar
@mcp.completion()
async def completar_argumentos(
    ref,  # Referência ao recurso ou prompt
    argument,  # Argumento sendo preenchido
    ctx: Context
):
    """Fornece sugestões baseadas no que o usuário digitou"""
    
    # Se estiver preenchendo o campo "owner"
    if argument["name"] == "owner" and argument["value"].startswith("model"):
        return ["modelcontextprotocol", "modelfusion", "modelbox"]
    
    # Se estiver preenchendo "repo" e já sabe o owner
    if argument["name"] == "repo":
        owner = ctx.request_context.meta.get("owner")
        if owner == "modelcontextprotocol":
            return ["python-sdk", "typescript-sdk", "servers"]
    
    return []
```

**Como o cliente usa:**
```python
# Cliente solicita completions
resultado = await session.complete(
    ref=ResourceTemplateReference(
        type="ref/resource", 
        uri="github://{owner}/{repo}"
    ),
    argument={"name": "owner", "value": "model"},
)
print(resultado.completion.values)  
# Output: ["modelcontextprotocol", "modelfusion", "modelbox"]
```

**Quando usar:**
- ✅ Sugerir nomes de arquivos/pastas
- ✅ Auto-completar usuários, empresas, projetos
- ✅ Mostrar opções de configuração
- ✅ Facilitar preenchimento de formulários

---

### 7. **Elicitation (Solicitação de Dados)**

**O que é:** Forma de pedir informações adicionais ao usuário durante a execução de uma ferramenta.

**Onde funciona:** Implementado no **servidor**, interage com o **cliente/usuário**.

**Analogia:** Como quando um atendente pergunta "Qual forma de pagamento você prefere?" no meio de uma compra.

#### Modo 1: Form (Formulário)
Para coletar dados **não-sensíveis** através de um formulário estruturado.

```python
from pydantic import BaseModel, Field
from mcp.server.fastmcp import Context, FastMCP
from mcp.server.session import ServerSession

mcp = FastMCP("Restaurante")

class PreferenciasReserva(BaseModel):
    """Campos que queremos coletar do usuário"""
    verificar_outra_data: bool = Field(
        description="Gostaria de verificar outra data?"
    )
    data_alternativa: str = Field(
        default="2024-12-26",
        description="Data alternativa (AAAA-MM-DD)"
    )
    observacoes: str = Field(
        default="",
        description="Alguma observação especial?"
    )

@mcp.tool()
async def reservar_mesa(
    data: str,
    hora: str,
    pessoas: int,
    ctx: Context[ServerSession, None]
) -> str:
    """Reserva mesa no restaurante"""
    
    # Simular verificação de disponibilidade
    if data == "2024-12-25":
        # Não há mesas - PEDIR informações ao usuário
        resultado = await ctx.elicit(
            message=f"😞 Sem mesas para {pessoas} pessoas em {data}. Quer outra data?",
            schema=PreferenciasReserva
        )
        
        # Verificar o que o usuário respondeu
        if resultado.action == "accept" and resultado.data:
            if resultado.data.verificar_outra_data:
                nova_data = resultado.data.data_alternativa
                obs = resultado.data.observacoes
                return f"✅ Reservado para {nova_data}! Obs: {obs}"
            return "❌ Ok, não fizemos a reserva"
        
        elif resultado.action == "decline":
            return "❌ Você recusou fornecer nova data"
        
        return "❌ Reserva cancelada pelo usuário"
    
    # Data disponível - sucesso direto!
    return f"✅ Mesa reservada para {data} às {hora} ({pessoas} pessoas)"
```

**Retorno do elicit():**
- `action`: `"accept"` (aceitou), `"decline"` (recusou), `"cancel"` (cancelou)
- `data`: Os dados validados (só existe se `action == "accept"`)
- `validation_error`: Mensagem de erro se houver problema de validação

#### Modo 2: URL (Redirecionamento)
Para operações **sensíveis** que precisam acontecer fora do chat (OAuth, pagamentos, senhas).

```python
import uuid
from mcp.shared.exceptions import UrlElicitationRequiredError
from mcp.types import ElicitRequestURLParams

@mcp.tool()
async def processar_pagamento(
    valor: float,
    ctx: Context[ServerSession, None]
) -> str:
    """Processa um pagamento seguro"""
    
    # Gerar ID único para rastrear esta solicitação
    id_elicitacao = str(uuid.uuid4())
    
    # OPÇÃO A: Usar ctx.elicit_url (aguarda resposta)
    resultado = await ctx.elicit_url(
        message=f"💰 Por favor, confirme o pagamento de R$ {valor:.2f}",
        url=f"https://pagamentos.exemplo.com/confirmar?valor={valor}&id={id_elicitacao}",
        elicitation_id=id_elicitacao
    )
    
    if resultado.action == "accept":
        return f"✅ Pagamento de R$ {valor:.2f} iniciado. Confira seu navegador!"
    elif resultado.action == "decline":
        return "❌ Pagamento recusado pelo usuário"
    return "❌ Pagamento cancelado"


@mcp.tool()
async def conectar_servico(
    nome_servico: str,
    ctx: Context[ServerSession, None]
) -> str:
    """Conecta a um serviço externo via OAuth"""
    
    id_elicitacao = str(uuid.uuid4())
    
    # OPÇÃO B: Lançar erro (cliente DEVE completar a URL antes de prosseguir)
    raise UrlElicitationRequiredError([
        ElicitRequestURLParams(
            mode="url",
            message=f"🔐 Autorização necessária para {nome_servico}",
            url=f"https://{nome_servico}.exemplo.com/oauth?id={id_elicitacao}",
            elicitation_id=id_elicitacao
        )
    ])
    # A ferramenta para aqui - só continua após usuário completar a URL
```

**Quando usar cada modo:**

**Form (Formulário):**
- ✅ Preferências do usuário
- ✅ Datas alternativas
- ✅ Configurações não-sensíveis
- ✅ Confirmações simples

**URL (Redirecionamento):**
- ✅ OAuth/Login em serviços
- ✅ Pagamentos
- ✅ Inserir senhas/tokens
- ✅ Autorizações sensíveis

---

### 8. **Sampling (Geração de Texto com IA)**

**O que é:** Permite que suas ferramentas **usem a própria IA** para gerar texto, criar conteúdo ou tomar decisões.

**Onde funciona:** Implementado no **servidor**, chama a **IA do cliente**.

**Analogia:** É como uma ferramenta que pede ajuda para a IA resolver parte do problema.

```python
from mcp.server.fastmcp import Context, FastMCP
from mcp.server.session import ServerSession
from mcp.types import SamplingMessage, TextContent

mcp = FastMCP("Assistente Criativo")

@mcp.tool()
async def gerar_poema(
    tema: str,
    estilo: str,
    ctx: Context[ServerSession, None]
) -> str:
    """Gera um poema usando IA"""
    
    # Preparar a mensagem para a IA
    prompt = f"Escreva um poema {estilo} sobre {tema}"
    
    # PEDIR para a IA gerar o texto
    resultado = await ctx.session.create_message(
        messages=[
            SamplingMessage(
                role="user",
                content=TextContent(type="text", text=prompt)
            )
        ],
        max_tokens=200  # Limite de tokens
    )
    
    # Extrair o texto gerado
    if resultado.content.type == "text":
        return resultado.content.text
    return str(resultado.content)


@mcp.tool()
async def analisar_sentimento(
    texto: str,
    ctx: Context[ServerSession, None]
) -> dict:
    """Analisa o sentimento de um texto usando IA"""
    
    prompt = f"""Analise o sentimento deste texto e retorne apenas:
- positivo
- negativo  
- neutro

Texto: {texto}"""
    
    resultado = await ctx.session.create_message(
        messages=[
            SamplingMessage(
                role="user",
                content=TextContent(type="text", text=prompt)
            )
        ],
        max_tokens=50
    )
    
    sentimento = resultado.content.text.strip().lower()
    
    return {
        "texto_original": texto,
        "sentimento": sentimento,
        "confianca": "alta"  # Você poderia calcular isso
    }


@mcp.tool()
async def resumir_documento(
    documento: str,
    tamanho: str,
    ctx: Context[ServerSession, None]
) -> str:
    """Resume um documento em diferentes tamanhos"""
    
    tamanhos = {
        "curto": "em 2-3 frases",
        "medio": "em 1 parágrafo",
        "longo": "em 3-4 parágrafos"
    }
    
    prompt = f"Resuma este documento {tamanhos.get(tamanho, 'em 1 parágrafo')}:\n\n{documento}"
    
    resultado = await ctx.session.create_message(
        messages=[
            SamplingMessage(
                role="user",
                content=TextContent(type="text", text=prompt)
            )
        ],
        max_tokens=500
    )
    
    return resultado.content.text
```

**Casos de uso:**
- ✅ Gerar conteúdo criativo (poemas, histórias, músicas)
- ✅ Resumir textos longos
- ✅ Analisar sentimentos
- ✅ Traduzir idiomas
- ✅ Sugerir melhorias em código
- ✅ Responder perguntas complexas
- ✅ Classificar/categorizar informações

**Importante:** Sampling consome tokens da IA do cliente!

---

### 9. **Logging e Notifications (Logs e Notificações)**

**O que é:** Sistema para enviar mensagens de log e notificar o cliente sobre mudanças no servidor.

**Onde funciona:** Implementado no **servidor**, recebido pelo **cliente**.

**Analogia:** Como notificações do WhatsApp avisando sobre novas mensagens.

#### Logging (Registros de Log)

```python
from mcp.server.fastmcp import Context, FastMCP
from mcp.server.session import ServerSession

mcp = FastMCP("Processador de Dados")

@mcp.tool()
async def processar_dados(
    arquivo: str,
    ctx: Context[ServerSession, None]
) -> str:
    """Processa um arquivo com logs detalhados"""
    
    # 🐛 DEBUG: Para desenvolvimento/diagnóstico
    await ctx.debug(f"Iniciando processamento de '{arquivo}'")
    await ctx.debug(f"Memória disponível: 2GB")
    
    # ℹ️ INFO: Informações gerais
    await ctx.info(f"📂 Abrindo arquivo: {arquivo}")
    await ctx.info("✨ Aplicando filtros...")
    
    # ⚠️ WARNING: Avisos importantes (não são erros)
    await ctx.warning("⚠️ Arquivo grande, pode demorar")
    await ctx.warning("⚠️ Recurso experimental em uso")
    
    # ❌ ERROR: Erros que aconteceram (mas não param a execução)
    await ctx.error("❌ Linha 42 tem formato inválido, pulando...")
    
    # 📝 LOG PERSONALIZADO: Com nível e nome de logger customizados
    await ctx.log(
        level="CRITICAL",
        message="🚨 Situação crítica detectada!",
        logger_name="processador.validador"
    )
    
    # Processar dados aqui...
    
    await ctx.info("✅ Processamento concluído!")
    
    return f"Arquivo {arquivo} processado com sucesso"
```

**Níveis de Log:**
- `debug()` - Informações técnicas detalhadas
- `info()` - Informações gerais
- `warning()` - Avisos importantes
- `error()` - Erros que ocorreram
- `log(level, msg)` - Nível personalizado

#### Notifications (Notificações de Mudanças)

Avisar o cliente quando algo mudou no servidor:

```python
@mcp.tool()
async def adicionar_documento(
    nome: str,
    conteudo: str,
    ctx: Context[ServerSession, None]
) -> str:
    """Adiciona um novo documento"""
    
    # 1. Salvar o documento
    salvar_documento(nome, conteudo)
    
    # 2. NOTIFICAR que um recurso específico mudou
    await ctx.session.send_resource_updated(
        AnyUrl(f"docs://{nome}")
    )
    
    # 3. NOTIFICAR que a lista de recursos mudou
    # (porque adicionamos um novo documento)
    await ctx.session.send_resource_list_changed()
    
    return f"✅ Documento '{nome}' adicionado"


@mcp.tool()
async def criar_ferramenta_dinamica(
    nome: str,
    ctx: Context[ServerSession, None]
) -> str:
    """Cria uma nova ferramenta dinamicamente"""
    
    # Criar a ferramenta...
    
    # NOTIFICAR que a lista de ferramentas mudou
    await ctx.session.send_tool_list_changed()
    
    return f"✅ Ferramenta '{nome}' criada"


@mcp.tool()
async def adicionar_prompt_template(
    nome: str,
    ctx: Context[ServerSession, None]
) -> str:
    """Adiciona um novo template de prompt"""
    
    # Adicionar o prompt...
    
    # NOTIFICAR que a lista de prompts mudou
    await ctx.session.send_prompt_list_changed()
    
    return f"✅ Prompt '{nome}' adicionado"
```

**Tipos de Notificações:**

| Método | Quando usar |
|--------|-------------|
| `send_resource_updated(uri)` | Quando um recurso específico foi modificado |
| `send_resource_list_changed()` | Quando recursos foram adicionados/removidos |
| `send_tool_list_changed()` | Quando ferramentas foram adicionadas/removidas |
| `send_prompt_list_changed()` | Quando prompts foram adicionados/removidos |

**Por que notificar?**
- ✅ Cliente pode atualizar sua interface
- ✅ Cliente pode recarregar a lista de recursos/ferramentas
- ✅ Mantém cliente e servidor sincronizados
- ✅ Melhora a experiência do usuário

---

### 10. **Authentication (Autenticação)**

**O que é:** Sistema para proteger recursos do servidor, exigindo que o cliente apresente um token válido.

**Onde funciona:** Implementado no **servidor**, validado em cada requisição do **cliente**.

**Analogia:** Como mostrar seu RG na entrada de um prédio - só entra quem tem autorização.

#### Arquitetura OAuth 2.1

O MCP segue o padrão OAuth 2.1 com três componentes:

```
┌─────────────┐         ┌──────────────────┐         ┌─────────────┐
│   Cliente   │────────▶│ Servidor de      │────────▶│  Servidor   │
│   (Claude)  │  1.Pede │ Autorização (AS) │ 2.Token │  MCP (RS)   │
│             │  token  │                  │         │             │
└─────────────┘         └──────────────────┘         └─────────────┘
                                                             ▲
                                                             │
                                                      3. Valida token
```

**Papéis:**
1. **Cliente**: Quem quer acessar os recursos (ex: Claude)
2. **Authorization Server (AS)**: Quem emite os tokens (ex: seu servidor OAuth)
3. **Resource Server (RS)**: Seu servidor MCP que valida tokens

#### Implementação Básica

```python
from pydantic import AnyHttpUrl
from mcp.server.auth.provider import AccessToken, TokenVerifier
from mcp.server.auth.settings import AuthSettings
from mcp.server.fastmcp import FastMCP, Context
from mcp.server.session import ServerSession

# 1. CRIAR VERIFICADOR DE TOKENS
class MeuVerificadorDeToken(TokenVerifier):
    """Valida tokens de acesso"""
    
    async def verify_token(self, token: str) -> AccessToken | None:
        """
        Verifica se o token é válido
        
        Returns:
            AccessToken se válido
            None se inválido
        """
        # Aqui você implementaria a validação real:
        # - Verificar assinatura JWT
        # - Consultar banco de dados
        # - Verificar expiração
        # - Validar scopes/permissões
        
        if token == "token-secreto-123":
            # Token válido!
            return AccessToken(
                token=token,
                scopes=["user", "admin"],  # Permissões
                expires_in=3600,  # Expira em 1 hora
                user_id="usuario123"
            )
        
        # Token inválido
        return None


# 2. CONFIGURAR SERVIDOR COM AUTENTICAÇÃO
mcp = FastMCP(
    "Serviço do Clima",
    # Verificador de tokens
    token_verifier=MeuVerificadorDeToken(),
    # Configurações de autenticação (RFC 9728)
    auth=AuthSettings(
        # URL do servidor de autorização
        issuer_url=AnyHttpUrl("https://auth.exemplo.com"),
        # URL deste servidor
        resource_server_url=AnyHttpUrl("http://localhost:3001"),
        # Permissões necessárias para usar este servidor
        required_scopes=["user"]
    )
)


# 3. FERRAMENTAS PROTEGIDAS
@mcp.tool()
async def obter_clima(
    cidade: str,
    ctx: Context[ServerSession, None]
) -> dict:
    """
    Obtém dados do clima (PROTEGIDO)
    
    Esta ferramenta só funciona se o cliente enviar token válido!
    """
    # O token já foi validado automaticamente
    # Você pode acessar informações do token via contexto
    
    return {
        "cidade": cidade,
        "temperatura": "22°C",
        "condicao": "Parcialmente nublado",
        "umidade": "65%"
    }


@mcp.tool()
async def obter_clima_premium(
    cidade: str,
    ctx: Context[ServerSession, None]
) -> dict:
    """
    Obtém dados detalhados do clima (REQUER PERMISSÃO ADMIN)
    """
    # Verificar se o usuário tem permissão "admin"
    # (você precisaria implementar esta verificação)
    
    return {
        "cidade": cidade,
        "temperatura": "22°C",
        "condicao": "Parcialmente nublado",
        "umidade": "65%",
        "vento": "15 km/h",
        "previsao_7_dias": [...],  # Dados extras
        "alertas": [...]
    }


if __name__ == "__main__":
    mcp.run(transport="streamable-http", json_response=True)
```

#### Verificador de Token Real (Exemplo com JWT)

```python
import jwt
from datetime import datetime

class VerificadorJWT(TokenVerifier):
    """Verifica tokens JWT"""
    
    def __init__(self, chave_secreta: str):
        self.chave_secreta = chave_secreta
    
    async def verify_token(self, token: str) -> AccessToken | None:
        try:
            # Decodificar e validar JWT
            payload = jwt.decode(
                token,
                self.chave_secreta,
                algorithms=["HS256"]
            )
            
            # Verificar expiração
            exp = payload.get("exp")
            if exp and datetime.fromtimestamp(exp) < datetime.now():
                return None  # Token expirado
            
            # Token válido!
            return AccessToken(
                token=token,
                scopes=payload.get("scopes", []),
                expires_in=exp - int(datetime.now().timestamp()) if exp else None,
                user_id=payload.get("user_id")
            )
            
        except jwt.InvalidTokenError:
            # Token inválido
            return None


# Usar o verificador JWT
mcp = FastMCP(
    "API Segura",
    token_verifier=VerificadorJWT(chave_secreta="minha-chave-super-secreta"),
    auth=AuthSettings(
        issuer_url=AnyHttpUrl("https://auth.exemplo.com"),
        resource_server_url=AnyHttpUrl("http://localhost:3001"),
        required_scopes=["api"]
    )
)
```

#### Como o Cliente Usa

```python
# Cliente precisa obter token primeiro
token = "token-obtido-do-servidor-oauth"

# Ao fazer requisições ao servidor MCP, incluir o token
# O framework MCP cuida disso automaticamente
```

**Quando usar Authentication:**
- ✅ APIs que acessam dados privados
- ✅ Ferramentas que modificam recursos importantes
- ✅ Serviços pagos/premium
- ✅ Proteção contra uso não autorizado
- ✅ Controle de acesso por permissões (scopes)

**Fluxo Completo:**
1. Cliente pede token ao Authorization Server
2. Authorization Server valida credenciais e emite token
3. Cliente envia token ao Servidor MCP em cada requisição
4. Servidor MCP valida token usando TokenVerifier
5. Se válido, processa a requisição
6. Se inválido, rejeita com erro de autenticação

---

## 🎯 Resumo para Começar

### Passo 1: Instalar
```bash
uv init meu-projeto-mcp
cd meu-projeto-mcp
uv add "mcp[cli]"
```

### Passo 2: Criar arquivo `servidor.py`
```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Meu Primeiro Servidor")

@mcp.tool()
def ola_mundo(nome: str) -> str:
    """Diz olá para alguém"""
    return f"Olá, {nome}!"

if __name__ == "__main__":
    mcp.run(transport="streamable-http", json_response=True)
```

### Passo 3: Executar
```bash
uv run servidor.py
```

### Passo 4: Conectar no Claude Code
```bash
claude mcp add --transport http meu-servidor http://localhost:8000/mcp
```

---

## 📖 Glossário

- **FastMCP**: Classe principal para criar servidores MCP
- **@mcp.tool()**: Decorador para criar ferramentas (ações)
- **@mcp.resource()**: Decorador para criar recursos (leitura)
- **@mcp.prompt()**: Decorador para criar prompts (templates)
- **Context**: Objeto que fornece capacidades especiais (logs, progresso, etc)
- **Transport**: Forma de comunicação (HTTP, stdio, SSE)
- **Lifespan**: Gerenciamento de recursos durante a vida do servidor

---

## 🚀 Próximos Passos

1. ✅ Comece com exemplos simples (calculadora)
2. ✅ Adicione recursos para ler arquivos/configs
3. ✅ Crie ferramentas que façam ações úteis
4. ✅ Experimente com contexto e progresso
5. ✅ Explore recursos avançados (elicitation, imagens, etc)

**Boa sorte! Agora você está pronto para criar seus próprios servidores MCP! 🎉**