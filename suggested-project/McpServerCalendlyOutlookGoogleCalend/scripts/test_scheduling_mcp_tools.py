# scripts/test_scheduling_mcp_tools.py

import asyncio
import os
import sys
from dotenv import load_dotenv

# Garante que a raiz do projeto esteja no sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from mcpserver.executor.base_executor import BaseExecutor
from mcpserver.providers.types import ProviderType
from mcpserver.actions.scheduling_actions import (
    scheduling_create_event_action,
    scheduling_list_events_action,
)


# Carrega as variáveis de ambiente
load_dotenv()


async def amar_testar_google(ctx: dict):
    print("\n🔐 TESTANDO GOOGLE CALENDAR (via scheduling_create_event)...")
    result = await BaseExecutor.execute_action(
        ctx=ctx,
        action=scheduling_create_event_action,
        domain_params={
            "provider_type": ProviderType.GOOGLE_CALENDAR.value,
            "client_id": os.getenv("GOOGLE_CLIENT_ID"),
            "client_secret": os.getenv("GOOGLE_CLIENT_SECRET"),
            "refresh_token": os.getenv("GOOGLE_REFRESH_TOKEN"),
            "subject": "Reunião Google (Teste de agendamento genérico)",
            "start_datetime": "2026-03-05T10:00:00",
            "end_datetime": "2026-03-05T11:00:00",
            "timezone": "America/Sao_Paulo",
        },
    )
    print("RESULTADO:", result.__dict__)


async def amar_testar_outlook(ctx: dict):
    print("\n🔐 TESTANDO OUTLOOK (via scheduling_create_event)...")
    result = await BaseExecutor.execute_action(
        ctx=ctx,
        action=scheduling_create_event_action,
        domain_params={
            "provider_type": ProviderType.OUTLOOK.value,
            "client_id": os.getenv("OUTLOOK_CLIENT_ID"),
            "client_secret": os.getenv("OUTLOOK_CLIENT_SECRET"),
            "refresh_token": os.getenv("OUTLOOK_REFRESH_TOKEN"),
            "subject": "Reunião Outlook (Teste de agendamento genérico)",
            "start_datetime": "2026-03-05T12:00:00",
            "end_datetime": "2026-03-05T13:00:00",
            "timezone": "America/Sao_Paulo",
        },
    )
    print("RESULTADO:", result.__dict__)


async def amar_testar_calendly(ctx: dict):
    print("\n📅 TESTANDO CALENDLY (via scheduling_create_event)...")
    result = await BaseExecutor.execute_action(
        ctx=ctx,
        action=scheduling_create_event_action,
        domain_params={
            "provider_type": ProviderType.CALENDLY.value,
            "api_key": os.getenv("CALENDLY_API_KEY"),
            "subject": "Reunião Calendly (Teste de agendamento genérico)",
            "event_type_uri": "https://api.calendly.com/event_types/COLOQUE_AQUI_ID_EVENT_TYPE",  # Substitua
            "max_event_count": 1,
        },
    )
    print("RESULTADO:", result.__dict__)


async def amar_testar_listar_eventos_google(ctx: dict):
    print("\n🔍 LISTANDO EVENTOS NO GOOGLE CALENDAR (scheduling_list_events)...")
    result = await BaseExecutor.execute_action(
        ctx=ctx,
        action=scheduling_list_events_action,
        domain_params={
            "provider_type": ProviderType.GOOGLE_CALENDAR.value,
            "client_id": os.getenv("GOOGLE_CLIENT_ID"),
            "client_secret": os.getenv("GOOGLE_CLIENT_SECRET"),
            "refresh_token": os.getenv("GOOGLE_REFRESH_TOKEN"),
            "max_results": 10,
        },
    )
    print("RESULTADO (lista eventos Google):", result.__dict__)


async def amar_testar_listar_eventos_outlook(ctx: dict):
    print("\n🔍 LISTANDO EVENTOS NO OUTLOOK (scheduling_list_events)...")
    result = await BaseExecutor.execute_action(
        ctx=ctx,
        action=scheduling_list_events_action,
        domain_params={
            "provider_type": ProviderType.OUTLOOK.value,
            "client_id": os.getenv("OUTLOOK_CLIENT_ID"),
            "client_secret": os.getenv("OUTLOOK_CLIENT_SECRET"),
            "refresh_token": os.getenv("OUTLOOK_REFRESH_TOKEN"),
            "max_results": 10,
        },
    )
    print("RESULTADO (lista eventos Outlook):", result.__dict__)


async def amar_testar_listar_eventos_calendly(ctx: dict):
    print("\n🔍 LISTANDO EVENTOS AGENDADOS NO CALENDLY (scheduling_list_events)...")
    result = await BaseExecutor.execute_action(
        ctx=ctx,
        action=scheduling_list_events_action,
        domain_params={
            "provider_type": ProviderType.CALENDLY.value,
            "api_key": os.getenv("CALENDLY_API_KEY"),
            "count": "20",
        },
    )
    print("RESULTADO (lista eventos Calendly):", result.__dict__)


async def main():
    # Contexto básico (você pode customizar como quiser)
    ctx = {"user_id": "test_user", "session_id": "test_session"}

    # Teste criação
    await amar_testar_google(ctx)
    await amar_testar_outlook(ctx)
    await amar_testar_calendly(ctx)

    # Teste listagem (se quiser)
    await amar_testar_listar_eventos_google(ctx)
    await amar_testar_listar_eventos_outlook(ctx)
    await amar_testar_listar_eventos_calendly(ctx)


if __name__ == "__main__":
    asyncio.run(main())
