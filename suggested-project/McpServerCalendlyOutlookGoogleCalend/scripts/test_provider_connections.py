"""
=============================================================================
SCRIPT DE TESTE: Conexão com Providers Universal MCP
=============================================================================

OBJETIVO:
    Validar se é possível instanciar e chamar tools dos providers
    (Calendly, Google Calendar, Outlook) passando credenciais diretamente,
    SEM banco de dados e SEM fluxo OAuth interativo.
Teste 1 — Importação: confirma se os 3 pacotes estão instalados corretamente após você clonar e fazer pip install -e.
Teste 2 — Instanciação: tenta criar o CalendlyApp, GoogleCalendarApp e OutlookApp injetando credenciais diretamente (sem OAuth interativo). Também já lista as tools disponíveis em cada provider.
Teste 3 — Assinatura das Integrations: inspeciona automaticamente os parâmetros reais do ApiKeyIntegration e OAuthIntegration, porque a documentação pode estar desatualizada.
Teste 4 — Smoke Test: tenta chamar uma tool real. Se retornar 401 Unauthorized, é ótimo — significa que a integração funcionou e só o token estava errado.
Teste 5 — Mapeamento: mostra o template exato de como montar a tool_fn para encaixar no seu ActionDefinition + BaseExecutor.
COMO USAR:
    1. Clone os 3 repos na pasta providers/:
        mkdir providers
        git clone https://github.com/universal-mcp/calendly providers/calendly
        git clone https://github.com/universal-mcp/google-calendar providers/google_calendar
        git clone https://github.com/universal-mcp/outlook providers/outlook

    2. Instale os providers como pacotes locais:
        pip install -e providers/calendly
        pip install -e providers/google_calendar
        pip install -e providers/outlook
        pip install universal-mcp

    3. Preencha as credenciais nas seções abaixo (use tokens reais de teste)

    4. Execute:
        python scripts/test_providers_connection.py

RESULTADO ESPERADO:
    ✅ Provider importado com sucesso
    ✅ App instanciado com credenciais
    ✅ Tool chamada (mesmo que a API retorne 401, a integração funcionou)
=============================================================================
"""

import sys
import os
import asyncio
import traceback
from typing import Optional

# ===========================================================================
# 🔧 CORREÇÃO DE IMPORTAÇÃO - Adiciona caminhos necessários ao Python path
# ===========================================================================

# Adiciona virtual environment site-packages ao Python path
venv_path = r"C:\Users\corre\OneDrive\Documents\StudiesWork\suggested-project\McpServerCalendlyOutlookGoogleCalend\venv"
site_packages_path = os.path.join(venv_path, "Lib", "site-packages")

if os.path.exists(site_packages_path):
    if site_packages_path not in sys.path:
        sys.path.insert(0, site_packages_path)

# Adiciona manualmente os diretórios source dos providers (o que os arquivos .pth deveriam fazer)
provider_paths = [
    os.path.join(os.getcwd(), "..", "providers", "calendly", "src"),
    os.path.join(os.getcwd(), "..", "providers", "google_calendar", "src"),
    os.path.join(os.getcwd(), "..", "providers", "outlook", "src")
]

for path in provider_paths:
    abs_path = os.path.abspath(path)
    if os.path.exists(abs_path):
        if abs_path not in sys.path:
            sys.path.insert(0, abs_path)

# ===========================================================================
# 🔧 CREDENCIAIS DE TESTE
# Preencha com valores reais para testar autenticação completa.
# Pode deixar como string vazia para testar apenas importação/instanciação.
# ===========================================================================

CALENDLY_CONFIG = {
    "personal_access_token": os.getenv("CALENDLY_TOKEN", "SEU_TOKEN_AQUI"),
}

GOOGLE_CALENDAR_CONFIG = {
    "access_token":    os.getenv("GOOGLE_ACCESS_TOKEN",  "SEU_ACCESS_TOKEN"),
    "refresh_token":   os.getenv("GOOGLE_REFRESH_TOKEN", "SEU_REFRESH_TOKEN"),
    "client_id":       os.getenv("GOOGLE_CLIENT_ID",     "SEU_CLIENT_ID"),
    "client_secret":   os.getenv("GOOGLE_CLIENT_SECRET", "SEU_CLIENT_SECRET"),
}

OUTLOOK_CONFIG = {
    "access_token":    os.getenv("OUTLOOK_ACCESS_TOKEN",  "SEU_ACCESS_TOKEN"),
    "refresh_token":   os.getenv("OUTLOOK_REFRESH_TOKEN", "SEU_REFRESH_TOKEN"),
    "client_id":       os.getenv("OUTLOOK_CLIENT_ID",     "SEU_CLIENT_ID"),
    "client_secret":   os.getenv("OUTLOOK_CLIENT_SECRET", "SEU_CLIENT_SECRET"),
    "tenant_id":       os.getenv("OUTLOOK_TENANT_ID",     "SEU_TENANT_ID"),
}

# Configurações adicionais para as integrations
API_KEY_INTEGRATION_CONFIG = {
    "name": "calendly_integration",
    "store": None,  # Pode ser None para testes
}

OAUTH_INTEGRATION_CONFIG = {
    "name": "oauth_integration", 
    "store": None,  # Pode ser None para testes
    "auth_url": None,  # Será preenchido automaticamente se necessário
    "token_url": None, # Será preenchido automaticamente se necessário
    "scope": None,     # Será preenchido automaticamente se necessário
}

# ===========================================================================
# HELPERS
# ===========================================================================

def print_header(title: str):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

def print_ok(msg: str):
    print(f"  ✅ {msg}")

def print_fail(msg: str):
    print(f"  ❌ {msg}")

def print_warn(msg: str):
    print(f"  ⚠️  {msg}")

def print_info(msg: str):
    print(f"  ℹ️  {msg}")


# ===========================================================================
# TESTE 1: IMPORTAÇÃO DOS PROVIDERS
# Valida se os pacotes estão instalados e importáveis
# ===========================================================================

def test_imports() -> dict:
    """Testa se consegue importar os módulos dos 3 providers."""
    print_header("TESTE 1: Importação dos Providers")
    results = {}

    # --- Calendly ---
    try:
        from universal_mcp_calendly.app import CalendlyApp
        print_ok("CalendlyApp importado com sucesso")
        results["calendly_import"] = True
        results["CalendlyApp"] = CalendlyApp
    except ImportError as e:
        print_fail(f"CalendlyApp NÃO encontrado: {e}")
        print_info("Execute: pip install -e providers/calendly")
        results["calendly_import"] = False
        results["CalendlyApp"] = None

    # --- Google Calendar ---
    try:
        from universal_mcp_google_calendar.app import GoogleCalendarApp
        print_ok("GoogleCalendarApp importado com sucesso")
        results["google_import"] = True
        results["GoogleCalendarApp"] = GoogleCalendarApp
    except ImportError as e:
        print_fail(f"GoogleCalendarApp NÃO encontrado: {e}")
        print_info("Execute: pip install -e providers/google_calendar")
        results["google_import"] = False
        results["GoogleCalendarApp"] = None

    # --- Outlook ---
    try:
        from universal_mcp_outlook.app import OutlookApp
        print_ok("OutlookApp importado com sucesso")
        results["outlook_import"] = True
        results["OutlookApp"] = OutlookApp
    except ImportError as e:
        print_fail(f"OutlookApp NÃO encontrado: {e}")
        print_info("Execute: pip install -e providers/outlook")
        results["outlook_import"] = False
        results["OutlookApp"] = None

    # --- Universal MCP Integration ---
    try:
        from universal_mcp.integrations import ApiKeyIntegration, OAuthIntegration
        print_ok("universal_mcp.integrations importado com sucesso")
        results["umcp_import"] = True
        results["ApiKeyIntegration"] = ApiKeyIntegration
        results["OAuthIntegration"] = OAuthIntegration
    except ImportError as e:
        print_fail(f"universal_mcp NÃO encontrado: {e}")
        print_info("Execute: pip install universal-mcp")
        results["umcp_import"] = False

    return results


# ===========================================================================
# TESTE 2: INSTANCIAÇÃO COM CREDENCIAIS
# Valida se consegue criar o App injetando credenciais do banco (simulado)
# ===========================================================================

def test_instantiation(imports: dict) -> dict:
    """Testa se consegue instanciar os Apps com credenciais injetadas."""
    print_header("TESTE 2: Instanciação com Credenciais")
    results = {}

    if not imports.get("umcp_import"):
        print_fail("Pulando: universal_mcp não importado")
        return results

    ApiKeyIntegration = imports["ApiKeyIntegration"]
    OAuthIntegration  = imports["OAuthIntegration"]

    # --- Calendly ---
    if imports.get("CalendlyApp"):
        try:
            CalendlyApp = imports["CalendlyApp"]
            # Para ApiKeyIntegration, precisamos usar um store com as credenciais
            from universal_mcp.stores import MemoryStore
            store = MemoryStore()
            store.set("calendly_integration", {"api_key": CALENDLY_CONFIG["personal_access_token"]})
            
            integration = ApiKeyIntegration(name="calendly_integration", store=store)
            app = CalendlyApp(integration=integration)
            print_ok(f"CalendlyApp instanciado | integration: {type(integration).__name__}")
            
            # Inspeciona tools disponíveis
            tools = _get_tools(app)
            print_info(f"Tools disponíveis: {tools}")
            results["calendly_app"] = app
        except Exception as e:
            print_fail(f"Falha ao instanciar CalendlyApp: {e}")
            traceback.print_exc()
            results["calendly_app"] = None

    # --- Google Calendar ---
    if imports.get("GoogleCalendarApp"):
        try:
            GoogleCalendarApp = imports["GoogleCalendarApp"]
            # Para OAuthIntegration, também precisamos do store
            from universal_mcp.stores import MemoryStore
            store = MemoryStore()
            store.set("google_calendar_integration", GOOGLE_CALENDAR_CONFIG)
            
            integration = OAuthIntegration(name="google_calendar_integration", store=store)
            app = GoogleCalendarApp(integration=integration)
            print_ok(f"GoogleCalendarApp instanciado | integration: {type(integration).__name__}")
            
            tools = _get_tools(app)
            print_info(f"Tools disponíveis: {tools}")
            results["google_app"] = app
        except Exception as e:
            print_fail(f"Falha ao instanciar GoogleCalendarApp: {e}")
            print_warn("OAuthIntegration pode ter assinatura diferente — veja TESTE 4")
            results["google_app"] = None

    # --- Outlook ---
    if imports.get("OutlookApp"):
        try:
            OutlookApp = imports["OutlookApp"]
            # Para OAuthIntegration, também precisamos do store
            from universal_mcp.stores import MemoryStore
            store = MemoryStore()
            store.set("outlook_integration", OUTLOOK_CONFIG)
            
            integration = OAuthIntegration(name="outlook_integration", store=store)
            app = OutlookApp(integration=integration)
            print_ok(f"OutlookApp instanciado | integration: {type(integration).__name__}")
            
            tools = _get_tools(app)
            print_info(f"Tools disponíveis: {tools}")
            results["outlook_app"] = app
        except Exception as e:
            print_fail(f"Falha ao instanciar OutlookApp: {e}")
            print_warn("OAuthIntegration pode ter assinatura diferente — veja TESTE 4")
            results["outlook_app"] = None

    return results


def _get_tools(app) -> list:
    """Tenta listar os métodos/tools do App."""
    # Tenta diferentes formas que o Universal MCP pode expor tools
    if hasattr(app, "list_tools"):
        return app.list_tools()
    if hasattr(app, "tools"):
        return list(app.tools.keys()) if isinstance(app.tools, dict) else app.tools
    # Fallback: métodos públicos que parecem tools
    return [m for m in dir(app) if not m.startswith("_") and callable(getattr(app, m))]


# ===========================================================================
# TESTE 3: INSPECIONAR ASSINATURA DAS INTEGRATIONS
# Descobre os parâmetros reais do ApiKeyIntegration e OAuthIntegration
# ===========================================================================

def test_integration_signatures(imports: dict):
    """Inspeciona a assinatura real das classes de Integration."""
    print_header("TESTE 3: Assinatura das Integrations")

    if not imports.get("umcp_import"):
        print_fail("Pulando: universal_mcp não importado")
        return

    import inspect
    ApiKeyIntegration = imports["ApiKeyIntegration"]
    OAuthIntegration  = imports["OAuthIntegration"]

    for cls in [ApiKeyIntegration, OAuthIntegration]:
        try:
            sig = inspect.signature(cls.__init__)
            params = list(sig.parameters.keys())
            print_ok(f"{cls.__name__}.__init__ params: {params}")
        except Exception as e:
            print_fail(f"Não foi possível inspecionar {cls.__name__}: {e}")


# ===========================================================================
# TESTE 4: CHAMADA REAL DE UMA TOOL (SMOKE TEST)
# Valida end-to-end: instanciação → chamada de tool → resposta da API
# Esperado: pode falhar com 401 (credencial inválida), mas NÃO com ImportError
# ===========================================================================

async def test_tool_call(apps: dict):
    """Testa chamada real de uma tool simples (ex: listar calendários)."""
    print_header("TESTE 4: Chamada Real de Tool (Smoke Test)")

    # --- Calendly: listar event types ---
    if apps.get("calendly_app"):
        app = apps["calendly_app"]
        print_info("Tentando: CalendlyApp → listar event types...")
        try:
            # Descobre o método correto
            method = _find_method(app, ["list_event_types", "get_event_types", 
                                        "list_events", "get_current_user"])
            if method:
                result = await method() if asyncio.iscoroutinefunction(method) else method()
                print_ok(f"Chamada OK → {str(result)[:200]}")
            else:
                print_warn("Nenhum método conhecido encontrado. Tools disponíveis:")
                print_info(str(_get_tools(app)[:10]))
        except Exception as e:
            _handle_api_error("Calendly", e)

    # --- Google Calendar: listar calendários ---
    if apps.get("google_app"):
        app = apps["google_app"]
        print_info("Tentando: GoogleCalendarApp → listar calendários...")
        try:
            method = _find_method(app, ["list_calendars", "get_calendars",
                                        "calendars_list", "list_events"])
            if method:
                result = await method() if asyncio.iscoroutinefunction(method) else method()
                print_ok(f"Chamada OK → {str(result)[:200]}")
            else:
                print_warn("Nenhum método conhecido encontrado. Tools disponíveis:")
                print_info(str(_get_tools(app)[:10]))
        except Exception as e:
            _handle_api_error("Google Calendar", e)

    # --- Outlook: listar calendários ---
    if apps.get("outlook_app"):
        app = apps["outlook_app"]
        print_info("Tentando: OutlookApp → listar calendários...")
        try:
            method = _find_method(app, ["list_calendars", "get_calendars",
                                        "list_events", "get_events"])
            if method:
                result = await method() if asyncio.iscoroutinefunction(method) else method()
                print_ok(f"Chamada OK → {str(result)[:200]}")
            else:
                print_warn("Nenhum método conhecido encontrado. Tools disponíveis:")
                print_info(str(_get_tools(app)[:10]))
        except Exception as e:
            _handle_api_error("Outlook", e)


def _find_method(app, candidates: list):
    """Retorna o primeiro método encontrado da lista de candidatos."""
    for name in candidates:
        if hasattr(app, name):
            return getattr(app, name)
    return None


def _handle_api_error(provider: str, error: Exception):
    """Interpreta erros da API e dá feedback útil."""
    err_str = str(error).lower()
    if "401" in err_str or "unauthorized" in err_str:
        print_warn(f"{provider}: 401 Unauthorized — credenciais inválidas/expiradas")
        print_info("A integração funcionou! Só o token que está errado.")
    elif "403" in err_str or "forbidden" in err_str:
        print_warn(f"{provider}: 403 Forbidden — token válido mas sem permissão")
        print_info("Verifique os scopes do token.")
    elif "connection" in err_str or "network" in err_str:
        print_fail(f"{provider}: Erro de rede — sem conexão")
    else:
        print_fail(f"{provider}: Erro inesperado: {error}")
        traceback.print_exc()


# ===========================================================================
# TESTE 5: MAPEAMENTO PARA SUA ActionDefinition
# Mostra como montar a tool_fn correta para o seu BaseExecutor
# ===========================================================================

def test_action_definition_mapping(imports: dict):
    """Mostra como mapear uma tool do provider para sua ActionDefinition."""
    print_header("TESTE 5: Exemplo de Mapeamento para ActionDefinition")

    template = '''
# ---------------------------------------------------------------
# Como ficará a tool_fn para o seu BaseExecutor:
# ---------------------------------------------------------------

from universal_mcp_calendly.app import CalendlyApp
from universal_mcp.integrations import ApiKeyIntegration

async def calendly_list_event_types_tool_fn(ctx, token_id: int, **kwargs):
    """
    tool_fn que:
    1. Carrega token do banco pelo token_id
    2. Instancia o CalendlyApp com as credenciais
    3. Chama a tool do provider
    4. Retorna o resultado
    """
    # Carrega do banco (no executor real)
    from src.infra.database.config import get_db
    from src.infra.database.repositories.calendly_repository_impl import CalendlyRepositoryImpl
    
    with next(get_db()) as db:
        repo = CalendlyRepositoryImpl(db)
        token = repo.find_by_id(token_id)
    
    # Instancia com credenciais do banco
    integration = ApiKeyIntegration(api_key=token.personal_access_token)
    app = CalendlyApp(integration=integration)
    
    # Chama a tool do provider
    return await app.list_event_types()

# Na ActionDefinition:
calendly_action = ActionDefinition(
    name="calendly_list_event_types",
    guardrails=[],        # ex: validar que token_id existe
    policies=[],          # ex: verificar permissão do usuário
    elicitation=[],
    tool_fn=calendly_list_event_types_tool_fn,
    sampling=[]
)
'''
    print(template)


# ===========================================================================
# MAIN
# ===========================================================================

async def main():
    print("\n🔍 DIAGNÓSTICO DE CONEXÃO COM PROVIDERS UNIVERSAL MCP")
    print("=" * 60)
    print(f"Python: {sys.version}")
    print(f"Diretório: {os.getcwd()}")

    # Roda os testes em sequência
    imports      = test_imports()
    instances    = test_instantiation(imports)
    test_integration_signatures(imports)
    await test_tool_call(instances)
    test_action_definition_mapping(imports)

    # Resumo final
    print_header("RESUMO FINAL")
    checks = {
        "universal_mcp instalado":          imports.get("umcp_import", False),
        "Calendly importado":               imports.get("calendly_import", False),
        "Google Calendar importado":        imports.get("google_import", False),
        "Outlook importado":                imports.get("outlook_import", False),
        "Calendly instanciado":             bool(instances.get("calendly_app")),
        "Google Calendar instanciado":      bool(instances.get("google_app")),
        "Outlook instanciado":              bool(instances.get("outlook_app")),
    }

    all_ok = True
    for label, ok in checks.items():
        if ok:
            print_ok(label)
        else:
            print_fail(label)
            all_ok = False

    print()
    if all_ok:
        print("🎉 Tudo OK! Pode prosseguir com a integração no BaseExecutor.")
    else:
        print("⚠️  Corrija os itens ❌ acima antes de prosseguir.")
    print()


if __name__ == "__main__":
    asyncio.run(main())
