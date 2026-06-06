"""
Teste direto das tools do Calendly.
Lê credenciais do .env automaticamente.

Como rodar:
    python scripts/test_calendly_tools.py
"""

import asyncio
import sys
import os
from dotenv import load_dotenv

# ==========================================================
# 1️⃣ Carrega variáveis do .env (ex: CALENDLY_TOKEN)
# ==========================================================
load_dotenv()

# Garante que a raiz do projeto esteja no sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# ==========================================================
# 2️⃣ Força o site-packages do venv do projeto no sys.path
# (robusto mesmo se executar com o Python do sistema)
# ==========================================================
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
project_venv_site_packages = os.path.join(project_root, "venv", "Lib", "site-packages")
if os.path.exists(project_venv_site_packages) and project_venv_site_packages not in sys.path:
    sys.path.insert(0, project_venv_site_packages)

# Token do Calendly vindo do .env
CALENDLY_TOKEN = os.getenv("CALENDLY_TOKEN")


# ==========================================================
# Helpers visuais para o terminal
# ==========================================================
def print_ok(msg):
    print(f"  ✅ {msg}")

def print_fail(msg):
    print(f"  ❌ {msg}")

def print_info(msg):
    print(f"  ℹ️  {msg}")

def print_sep(title):
    print(f"\n{'='*50}\n  {title}\n{'='*50}")


# ==========================================================
# Valida se o token existe antes de rodar os testes
# ==========================================================
def validate_credentials() -> bool:
    if not CALENDLY_TOKEN:
        print("\n❌ CALENDLY_TOKEN não encontrado no .env")
        print("   Adicione: CALENDLY_TOKEN=seu_token")
        return False

    print_ok(f"CALENDLY_TOKEN detectado: {CALENDLY_TOKEN[:20]}...")
    return True


# ==========================================================
# TESTE 1 — Verifica se o token é válido
# Busca usuário atual na API do Calendly
# ==========================================================
async def test_get_current_user():
    print_sep("TESTE 1: Validar Token / Usuário Atual")

    try:
        from universal_mcp_calendly.app import CalendlyApp
        from mcpserver.integrations.calendly_integration import CalendlyApiKeyIntegration
        

        # Inicializa app com integração baseada em API Key
        app = CalendlyApp(
            integration=CalendlyApiKeyIntegration(CALENDLY_TOKEN)
        )

        # Chama endpoint de usuário atual
        result = app.get_current_user()

        resource = result.get("resource", {})

        print_ok(f"Nome:  {resource.get('name')}")
        print_ok(f"Email: {resource.get('email')}")
        print_ok(f"URI:   {resource.get('uri')}")

        return result

    except Exception as e:
        print_fail(f"Erro: {e}")
        import traceback
        traceback.print_exc()
        return None


# ==========================================================
# TESTE 2 — Lista tipos de evento do usuário
# ==========================================================
async def test_list_event_types(user_uri: str):
    print_sep("TESTE 2: Listar Tipos de Reunião")

    try:
        from mcpserver.integrations.calendly_integration import CalendlyApiKeyIntegration
        from universal_mcp_calendly.app import CalendlyApp

        app = CalendlyApp(
            integration=CalendlyApiKeyIntegration(CALENDLY_TOKEN)
        )

        # Lista até 5 tipos de evento
        result = app.list_user_sevent_types(
            user=user_uri,
            count="5"
        )

        items = result.get("collection", [])

        print_ok(f"Encontrou {len(items)} tipo(s) de evento")

        for item in items:
            print_info(f"  → {item.get('name')} | URI: {item.get('uri')}")

        return items

    except Exception as e:
        print_fail(f"Erro: {e}")
        import traceback
        traceback.print_exc()
        return []


# ==========================================================
# TESTE 3 — Lista eventos agendados ativos
# ==========================================================
async def test_list_events(user_uri: str):
    print_sep("TESTE 3: Listar Eventos Agendados")

    try:
        from mcpserver.integrations.calendly_integration import CalendlyApiKeyIntegration
        from universal_mcp_calendly.app import CalendlyApp

        app = CalendlyApp(
            integration=CalendlyApiKeyIntegration(CALENDLY_TOKEN)
        )

        result = app.list_events(
            user=user_uri,
            count="5",
            status="active"
        )

        items = result.get("collection", [])

        print_ok(f"Encontrou {len(items)} evento(s) agendado(s)")

        for item in items:
            print_info(f"  → {item.get('name')} | {item.get('start_time')}")

        return True

    except Exception as e:
        print_fail(f"Erro: {e}")
        import traceback
        traceback.print_exc()
        return False


# ==========================================================
# TESTE 4 — Cria link de agendamento single-use
# ==========================================================
async def test_create_scheduling_link(event_type_uri: str):
    print_sep("TESTE 4: Gerar Link de Agendamento")

    try:
        from mcpserver.integrations.calendly_integration import CalendlyApiKeyIntegration
        from universal_mcp_calendly.app import CalendlyApp

        app = CalendlyApp(
            integration=CalendlyApiKeyIntegration(CALENDLY_TOKEN)
        )

        # Gera link válido para apenas 1 agendamento
        result = app.create_single_use_scheduling_link(
            owner=event_type_uri,
            owner_type="EventType",
            max_event_count=1,
        )

        link = result.get("resource", {}).get("booking_url")

        print_ok(f"Link gerado: {link}")

        return True

    except Exception as e:
        print_fail(f"Erro: {e}")
        import traceback
        traceback.print_exc()
        return False


# ==========================================================
# TESTE 5 — Executa via ActionDefinition + BaseExecutor
# (Simula como funcionará dentro do MCP Server)
# ==========================================================
async def test_action_definition():
    print_sep("TESTE 5: Fluxo completo ActionDefinition → BaseExecutor")

    try:
        from mcpserver.executor.base_executor import BaseExecutor
        from mcpserver.actions.calendly_actions import (
            calendly_get_current_user_action,
            calendly_list_events_action,
        )

        # Executa get_current_user via executor
        print_info("Testando get_current_user via BaseExecutor...")

        result = await BaseExecutor.execute_action(
            ctx=None,
            action=calendly_get_current_user_action,
            domain_params={
                "personal_access_token": CALENDLY_TOKEN
            }
        )

        if result.is_success():
            print_ok(f"get_current_user OK → status: {result.status}")
        else:
            print_fail(f"Falhou → {result.get_error_details()}")
            return False

        # Executa list_events via executor
        print_info("Testando list_events via BaseExecutor...")

        result = await BaseExecutor.execute_action(
            ctx=None,
            action=calendly_list_events_action,
            domain_params={
                "personal_access_token": CALENDLY_TOKEN,
                "count": "5",
            }
        )

        if result.is_success():
            print_ok(f"list_events OK → status: {result.status}")
        else:
            print_fail(f"Falhou → {result.get_error_details()}")
            return False

        return True

    except Exception as e:
        print_fail(f"Erro: {e}")
        import traceback
        traceback.print_exc()
        return False


# ==========================================================
# Função principal que executa todos os testes
# ==========================================================
async def main():
    print("\n📅 TESTE CALENDLY TOOLS")

    if not validate_credentials():
        return

    # Teste 1 — valida token
    user_result = await test_get_current_user()
    if not user_result:
        print("\n⚠️ Token inválido. Corrija antes de continuar.")
        return

    user_uri = user_result.get("resource", {}).get("uri")

    # Teste 2 — lista tipos de evento
    event_types = await test_list_event_types(user_uri)

    # Teste 3 — lista eventos
    await test_list_events(user_uri)

    # Teste 4 — gera link se houver tipo de evento
    if event_types:
        first_event_type_uri = event_types[0].get("uri")
        await test_create_scheduling_link(first_event_type_uri)
    else:
        print_sep("TESTE 4: Gerar Link de Agendamento")
        print_info("Pulando — nenhum tipo de evento encontrado.")

    # Teste 5 — fluxo via ActionDefinition
    r5 = await test_action_definition()

    # Resumo final
    print_sep("RESUMO")
    print_ok("Token válido") if user_result else print_fail("Token válido")
    print_ok("Listar tipos de reunião") if event_types is not None else print_fail("Listar tipos de reunião")
    print_ok("Fluxo ActionDefinition") if r5 else print_fail("Fluxo ActionDefinition")

    print(
        "\n🎉 Tudo OK! Pode integrar no register_tools.py."
        if all([user_result, r5])
        else "\n⚠️ Corrija os erros acima."
    )


if __name__ == "__main__":
    asyncio.run(main())
