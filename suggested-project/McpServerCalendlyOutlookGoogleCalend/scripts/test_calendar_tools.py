"""
Teste direto das tools do Google Calendar.
Lê credenciais do .env automaticamente.

Como rodar:
    python scripts/test_google_calendar_tools.py
"""

import asyncio
import sys
import os
from dotenv import load_dotenv

# Carrega o .env da raiz do projeto
load_dotenv()

# Adiciona o projeto no path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# ===========================================================================
# CREDENCIAIS — lidas do .env
# ===========================================================================

CLIENT_ID     = os.getenv("GOOGLE_CLIENT_ID")
CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
REFRESH_TOKEN = os.getenv("GOOGLE_REFRESH_TOKEN")

# ===========================================================================
# HELPERS
# ===========================================================================

def print_ok(msg):    print(f"  ✅ {msg}")
def print_fail(msg):  print(f"  ❌ {msg}")
def print_info(msg):  print(f"  ℹ️  {msg}")
def print_sep(title): print(f"\n{'='*50}\n  {title}\n{'='*50}")


def validate_credentials() -> bool:
    missing = []
    if not CLIENT_ID:     missing.append("GOOGLE_CLIENT_ID")
    if not CLIENT_SECRET: missing.append("GOOGLE_CLIENT_SECRET")
    if not REFRESH_TOKEN: missing.append("GOOGLE_REFRESH_TOKEN")

    if missing:
        print(f"\n❌ Variáveis faltando no .env: {', '.join(missing)}")
        return False

    print_ok(f"GOOGLE_CLIENT_ID:     {CLIENT_ID[:20]}...")
    print_ok(f"GOOGLE_CLIENT_SECRET: {CLIENT_SECRET[:10]}...")
    print_ok(f"GOOGLE_REFRESH_TOKEN: {REFRESH_TOKEN[:20]}...")
    return True


# ===========================================================================
# TESTES
# ===========================================================================

async def test_list_events():
    print_sep("TESTE 1: Listar Eventos")
    try:
        from mcpserver.integrations.google_calendar_integration import GoogleCalendarOAuthIntegration
        try:
            from universal_mcp_google_calendar.app import GoogleCalendarApp
        except ImportError:
            from providers.google_calendar.src.universal_mcp_google_calendar.app import GoogleCalendarApp

        integration = GoogleCalendarOAuthIntegration(
            client_id=CLIENT_ID,
            client_secret=CLIENT_SECRET,
            refresh_token=REFRESH_TOKEN,
        )
        app = GoogleCalendarApp(integration=integration)

        print_info("Chamando list_events...")
        result = app.list_events(max_results=5)

        events = result.get("items", [])
        print_ok(f"Retornou {len(events)} evento(s)")
        for event in events:
            summary = event.get("summary", "(sem título)")
            start   = event.get("start", {}).get("dateTime", event.get("start", {}).get("date", "?"))
            print_info(f"  → {summary} | {start}")

        return True

    except Exception as e:
        print_fail(f"Erro: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_create_event():
    print_sep("TESTE 2: Criar Evento")
    try:
        from mcpserver.integrations.google_calendar_integration import GoogleCalendarOAuthIntegration
        try:
            from universal_mcp_google_calendar.app import GoogleCalendarApp
        except ImportError:
            from providers.google_calendar.src.universal_mcp_google_calendar.app import GoogleCalendarApp

        integration = GoogleCalendarOAuthIntegration(
            client_id=CLIENT_ID,
            client_secret=CLIENT_SECRET,
            refresh_token=REFRESH_TOKEN,
        )
        app = GoogleCalendarApp(integration=integration)

        print_info("Chamando add_an_event...")
        result = app.add_an_event(
            summary="Teste MCP Server",
            start={"dateTime": "2026-03-05T10:00:00", "timeZone": "America/Sao_Paulo"},
            end={"dateTime":   "2026-03-05T11:00:00", "timeZone": "America/Sao_Paulo"},
            description="Evento criado pelo teste do MCP Server",
        )

        event_id   = result.get("id", "?")
        event_link = result.get("htmlLink", "?")
        print_ok(f"Evento criado! ID: {event_id}")
        print_info(f"Link: {event_link}")
        return True

    except Exception as e:
        print_fail(f"Erro: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_action_definition():
    print_sep("TESTE 3: Fluxo completo ActionDefinition → BaseExecutor")
    try:
        from mcpserver.executor.base_executor import BaseExecutor
        from mcpserver.actions.google_calendar_actions import (
            google_calendar_list_events_action,
            google_calendar_create_event_action,
        )

        print_info("Testando list via BaseExecutor...")
        result = await BaseExecutor.execute_action(
            ctx=None,
            action=google_calendar_list_events_action,
            domain_params={
                "client_id":     CLIENT_ID,
                "client_secret": CLIENT_SECRET,
                "refresh_token": REFRESH_TOKEN,
                "max_results":   3,
            }
        )

        if result.is_success():
            print_ok(f"list OK → status: {result.status}")
        else:
            print_fail(f"list falhou → {result.get_error_details()}")
            return False

        print_info("Testando create via BaseExecutor...")
        result = await BaseExecutor.execute_action(
            ctx=None,
            action=google_calendar_create_event_action,
            domain_params={
                "client_id":      CLIENT_ID,
                "client_secret":  CLIENT_SECRET,
                "refresh_token":  REFRESH_TOKEN,
                "summary":        "Teste via BaseExecutor",
                "start_datetime": "2025-03-11T14:00:00",
                "end_datetime":   "2025-03-11T15:00:00",
                "time_zone":      "America/Sao_Paulo",
            }
        )

        if result.is_success():
            print_ok(f"create OK → status: {result.status}")
        else:
            print_fail(f"create falhou → {result.get_error_details()}")
            return False

        return True

    except Exception as e:
        print_fail(f"Erro: {e}")
        import traceback
        traceback.print_exc()
        return False


# ===========================================================================
# MAIN
# ===========================================================================

async def main():
    print("\n🗓️  TESTE GOOGLE CALENDAR TOOLS")

    if not validate_credentials():
        return

    r1 = await test_list_events()
    r2 = await test_create_event()
    r3 = await test_action_definition()

    print_sep("RESUMO")
    print_ok("Listar eventos")         if r1 else print_fail("Listar eventos")
    print_ok("Criar evento")           if r2 else print_fail("Criar evento")
    print_ok("Fluxo ActionDefinition") if r3 else print_fail("Fluxo ActionDefinition")

    if all([r1, r2, r3]):
        print("\n🎉 Tudo funcionando! Pode integrar no servidor principal.")
    else:
        print("\n⚠️  Corrija os erros acima antes de integrar.")


if __name__ == "__main__":
    asyncio.run(main())
