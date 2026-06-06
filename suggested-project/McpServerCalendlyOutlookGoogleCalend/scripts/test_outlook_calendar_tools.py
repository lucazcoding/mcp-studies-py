"""
Teste direto das tools do Outlook Calendar.
Lê credenciais do .env automaticamente.
"""

import asyncio
import sys
import os
from dotenv import load_dotenv


# Carrega variáveis do .env
load_dotenv()

# Garante que a raiz do projeto esteja no sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Lendo variáveis
OUTLOOK_CLIENT_ID = os.getenv("OUTLOOK_CLIENT_ID")
OUTLOOK_CLIENT_SECRET = os.getenv("OUTLOOK_CLIENT_SECRET")
OUTLOOK_REFRESH_TOKEN = os.getenv("OUTLOOK_REFRESH_TOKEN")

async def test_list_calendar_events():
    print("TESTE 1: Outlook — Listar eventos do calendário")
    from mcpserver.executor.base_executor import BaseExecutor
    from mcpserver.actions.outlook_actions import outlook_list_calendar_events_action

    result = await BaseExecutor.execute_action(
        ctx=None,
        action=outlook_list_calendar_events_action,
        domain_params={
            "client_id": OUTLOOK_CLIENT_ID,
            "client_secret": OUTLOOK_CLIENT_SECRET,
            "refresh_token": OUTLOOK_REFRESH_TOKEN,
            "max_results": 10,
            "start": None,
            "end": None,
            "timezone": "America/Sao_Paulo",
        },
    )

    if result.is_success():
        data = result.result
        raw_events = data.get("events")
        if isinstance(raw_events, dict):
            events_list = raw_events.get("value", [])
        elif isinstance(raw_events, list):
            events_list = raw_events
        else:
            events_list = []
        print(f"Listou {len(events_list)} eventos")
        for event in events_list:
            summary = event.get("subject") or "Sem assunto"
            start = event.get("start", {}).get("dateTime")
            print(f"  → {summary} ({start})")
    else:
        print(f"Erro: {result.get_error_details()}")

async def test_create_calendar_event():
    print("TESTE 2: Outlook — Criar evento no calendário")
    from mcpserver.executor.base_executor import BaseExecutor
    from mcpserver.actions.outlook_actions import outlook_create_calendar_event_action

    from datetime import datetime, timedelta
    now = datetime.now()
    start = (now + timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%S")
    end = (now + timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M:%S")

    result = await BaseExecutor.execute_action(
        ctx=None,
        action=outlook_create_calendar_event_action,
        domain_params={
            "client_id": OUTLOOK_CLIENT_ID,
            "client_secret": OUTLOOK_CLIENT_SECRET,
            "refresh_token": OUTLOOK_REFRESH_TOKEN,
            "subject": "Teste do MCP + Outlook",
            "start_datetime": start,
            "end_datetime": end,
            "timezone": "America/Sao_Paulo",
            "description": "Evento criado pelo script de teste do MCP.",
            "location": "Sala virtual",
        },
    )

    if result.is_success():
        event = result.result
        print(f"Evento criado com ID: {event.get('event_id')}")
    else:
        print(f"Erro: {result.get_error_details()}")

if __name__ == "__main__":
    asyncio.run(test_list_calendar_events())
    asyncio.run(test_create_calendar_event())
