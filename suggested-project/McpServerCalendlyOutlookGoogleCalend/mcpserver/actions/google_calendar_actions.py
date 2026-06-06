"""
Actions do Google Calendar no padrão ActionDefinition do projeto.

Duas actions entregáveis para o MVP:
  - google_calendar_list_events
  - google_calendar_create_event

Fluxo:
  register_tools → ActionDefinition → BaseExecutor
    → guardrail valida campos obrigatórios  (bloqueia se faltar dado)
    → tool_fn executa                       (dados garantidamente presentes)
"""

from typing import Optional
from mcp.server.fastmcp import Context

from mcpserver.actions.base import ActionDefinition
from mcpserver.guardrails.required_fields import make_required_fields_guardrail

from providers.google_calendar.src.universal_mcp_google_calendar.app import GoogleCalendarApp
from mcpserver.integrations.google_calendar_integration import GoogleCalendarOAuthIntegration


# ===========================================================================
# HELPER
# ===========================================================================

def _build_app(client_id: str, client_secret: str, refresh_token: str) -> GoogleCalendarApp:
    integration = GoogleCalendarOAuthIntegration(
        client_id=client_id,
        client_secret=client_secret,
        refresh_token=refresh_token,
    )
    return GoogleCalendarApp(integration=integration)


# ===========================================================================
# TOOL FNS — só executam, nunca validam nem coletam
# ===========================================================================

async def google_calendar_list_events_fn(
    ctx: Context,
    client_id: str,
    client_secret: str,
    refresh_token: str,
    max_results: int = 10,
    time_min: Optional[str] = None,
    time_max: Optional[str] = None,
):
    app = _build_app(client_id, client_secret, refresh_token)
    return app.list_events(
        max_results=max_results,
        time_min=time_min,
        time_max=time_max,
    )


async def google_calendar_create_event_fn(
    ctx: Context,
    client_id: str,
    client_secret: str,
    refresh_token: str,
    subject: str,
    start_datetime: str,
    end_datetime: str,
    time_zone: str = "America/Sao_Paulo",
    description: Optional[str] = None,
    location: Optional[str] = None,
):
    app = _build_app(client_id, client_secret, refresh_token)

    start = {"dateTime": start_datetime, "timeZone": time_zone}
    end   = {"dateTime": end_datetime,   "timeZone": time_zone}

    return app.add_an_event(
        summary=subject,
        start=start,
        end=end,
        description=description,
        location=location,
    )


# ===========================================================================
# ACTION DEFINITIONS
# Guardrail garante dados válidos antes de qualquer execução.
# tool_fn só executa — nunca valida, nunca coleta.
# ===========================================================================

google_calendar_list_events_action = ActionDefinition(
    name="google_calendar_list_events",
    guardrails=[
        ("required_fields", make_required_fields_guardrail(
            fields=["client_id", "client_secret", "refresh_token"],
            action_name="google_calendar_list_events",
        )),
    ],
    policies=[],
    elicitation=[],
    tool_fn=google_calendar_list_events_fn,
    sampling=[],
)

google_calendar_create_event_action = ActionDefinition(
    name="google_calendar_create_event",
    guardrails=[
        ("required_fields", make_required_fields_guardrail(
            fields=[
                "client_id",
                "client_secret",
                "refresh_token",
                "subject",
                "start_datetime",
                "end_datetime",
            ],
            action_name="google_calendar_create_event",
        )),
    ],
    policies=[],
    elicitation=[],
    tool_fn=google_calendar_create_event_fn,
    sampling=[],
)