"""
Actions do Outlook Calendar no padrão ActionDefinition do projeto.
Duas actions para o MVP:
  - outlook_list_calendar_events
  - outlook_create_calendar_event

Fluxo:
  register_tools → ActionDefinition → BaseExecutor
    → guardrail valida campos obrigatórios  (bloqueia se faltar dado)
    → tool_fn executa                       (dados garantidamente presentes)

Diferença para o google_calendar_actions:
  - app.user_list_calendar_events() em vez de app.list_events()
  - app.user_create_calendar_event() em vez de app.add_an_event()
  - suporta attendees (lista de emails de participantes)
  - timezone passado diretamente como string (não como dict)
"""

from typing import Optional, List
from mcp.server.fastmcp import Context
from mcpserver.actions.base import ActionDefinition
from mcpserver.guardrails.required_fields import make_required_fields_guardrail
from providers.outlook.src.universal_mcp_outlook.app import OutlookApp
from mcpserver.integrations.outlook_integration import OutlookOAuthIntegration


# ===========================================================================
# HELPER
# ===========================================================================

def _build_app(client_id: str, client_secret: str, refresh_token: str) -> OutlookApp:
    """
    Constrói a instância do OutlookApp com as credenciais OAuth do usuário.

    Por que existe:
        Evita repetir a criação da integração em cada tool_fn.
        Centraliza a lógica de autenticação em um único lugar.

    Parâmetros:
        client_id     → ID do app registrado no Azure AD
        client_secret → segredo do app registrado no Azure AD
        refresh_token → token de atualização OAuth do usuário

    Retorna:
        OutlookApp pronto para chamar os métodos de calendário.
    """
    integration = OutlookOAuthIntegration(
        client_id=client_id,
        client_secret=client_secret,
        refresh_token=refresh_token,
    )
    return OutlookApp(integration=integration)


# ===========================================================================
# TOOL FNS — só executam, nunca validam nem coletam
# ===========================================================================

async def outlook_list_calendar_events_fn(
    ctx: Context,
    client_id: str,
    client_secret: str,
    refresh_token: str,
    max_results: int = 10,
    start: Optional[str] = None,
    end: Optional[str] = None,
    timezone: str = "UTC",
) -> dict:
    """
    Lista eventos do calendário do Outlook.

    Só executa — nunca valida, nunca coleta dados.
    O guardrail já garantiu que client_id, client_secret e refresh_token
    estão presentes antes desta função ser chamada.

    Parâmetros:
        ctx           → contexto MCP (não usado diretamente, exigido pelo protocolo)
        client_id     → ID do app Azure AD
        client_secret → segredo do app Azure AD
        refresh_token → token OAuth do usuário
        max_results   → quantidade máxima de eventos a retornar (padrão: 10)
        start         → data/hora de início do filtro (ISO 8601, opcional)
        end           → data/hora de fim do filtro (ISO 8601, opcional)
        timezone      → fuso horário para exibição (padrão: UTC)

    Retorna:
        dict com lista de eventos.
    """
    app = _build_app(client_id, client_secret, refresh_token)
    events = app.user_list_calendar_events(
        start=start,
        end=end,
        top=max_results or 10,
    )
    return {"events": events}


async def outlook_create_calendar_event_fn(
    ctx: Context,
    client_id: str,
    client_secret: str,
    refresh_token: str,
    subject: str,
    start_datetime: str,
    end_datetime: str,
    timezone: str = "America/Sao_Paulo",
    description: Optional[str] = None,
    location: Optional[str] = None,
    attendees: Optional[List[str]] = None,
) -> dict:
    """
    Cria um evento no calendário do Outlook.

    Só executa — nunca valida, nunca coleta dados.
    O guardrail já garantiu que todos os campos obrigatórios
    estão presentes antes desta função ser chamada.

    Parâmetros:
        ctx            → contexto MCP (não usado diretamente, exigido pelo protocolo)
        client_id      → ID do app Azure AD
        client_secret  → segredo do app Azure AD
        refresh_token  → token OAuth do usuário
        subject        → título do evento
        start_datetime → data/hora de início (ISO 8601, ex: 2026-03-15T10:00:00)
        end_datetime   → data/hora de fim   (ISO 8601, ex: 2026-03-15T11:00:00)
        timezone       → fuso horário do evento (padrão: America/Sao_Paulo)
        description    → descrição/corpo do evento (opcional)
        location       → local do evento (opcional)
        attendees      → lista de emails dos participantes (opcional)

    Retorna:
        dict com ID do evento, título, início e fim confirmados pela API.
    """
    app = _build_app(client_id, client_secret, refresh_token)
    event = app.user_create_calendar_event(
        subject=subject,
        start=start_datetime,
        end=end_datetime,
        timezone=timezone or "America/Sao_Paulo",
        attendees=attendees or [],
        location=location,
    )
    return {
        "event_id": event.get("id"),
        "subject":  event.get("subject"),
        "start":    event.get("start", {}).get("dateTime"),
        "end":      event.get("end",   {}).get("dateTime"),
    }


# ===========================================================================
# ACTION DEFINITIONS
#
# Guardrail garante dados válidos antes de qualquer execução.
# tool_fn só executa — nunca valida, nunca coleta.
#
# elicitation=[] porque a coleta de dados e confirmação são feitas
# pela camada de scheduling (scheduling_actions.py), não aqui.
# Estas actions são sub-actions chamadas apenas pelo scheduling_create_event_fn
# quando os dados já estão completos e confirmados.
# ===========================================================================

outlook_list_calendar_events_action = ActionDefinition(
    name="outlook_list_calendar_events",
    guardrails=[
        ("required_fields", make_required_fields_guardrail(
            fields=["client_id", "client_secret", "refresh_token"],
            action_name="outlook_list_calendar_events",
        )),
    ],
    policies=[],
    elicitation=[],
    tool_fn=outlook_list_calendar_events_fn,
    sampling=[],
)

outlook_create_calendar_event_action = ActionDefinition(
    name="outlook_create_calendar_event",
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
            action_name="outlook_create_calendar_event",
        )),
    ],
    policies=[],
    elicitation=[],
    tool_fn=outlook_create_calendar_event_fn,
    sampling=[],
)