"""
Actions do Calendly no padrão ActionDefinition do projeto.

Actions disponíveis para o MVP:
  - calendly_get_current_user       → valida token e retorna dados do usuário
  - calendly_list_events            → lista eventos agendados
  - calendly_list_event_types       → lista tipos de reunião disponíveis
  - calendly_create_scheduling_link → gera link para convidado agendar
"""

from typing import Optional
from mcp.server.fastmcp import Context

from mcpserver.actions.base import ActionDefinition
from mcpserver.integrations.calendly_integration import CalendlyApiKeyIntegration

from mcpserver.elicitation.ConfirmaExec import ConfirmExec


# ===========================================================================
# HELPER
# ===========================================================================

def _get_calendly_app_class():
    try:
        from universal_mcp_calendly.app import CalendlyApp
        return CalendlyApp
    except Exception:
        from providers.calendly.src.universal_mcp_calendly.app import CalendlyApp
        return CalendlyApp


def _build_app(personal_access_token: str):
    CalendlyApp = _get_calendly_app_class()
    integration = CalendlyApiKeyIntegration(
        personal_access_token=personal_access_token
    )
    return CalendlyApp(integration=integration)


# ===========================================================================
# TOOL FNS
# ===========================================================================

async def calendly_get_current_user_fn(
    ctx: Context,
    personal_access_token: str,
):
    """Valida o token e retorna dados do usuário atual do Calendly."""
    app = _build_app(personal_access_token)
    return app.get_current_user()


async def calendly_list_events_fn(
    ctx: Context,
    personal_access_token: str,
    count: Optional[str] = "20",
    status: Optional[str] = None,
    min_start_time: Optional[str] = None,
    max_start_time: Optional[str] = None,
):
    """
    Lista eventos agendados do usuário.
    Precisa do URI do usuário — obtido via get_current_user.
    """
    app = _build_app(personal_access_token)

    # Pega o URI do usuário atual automaticamente
    user_info = app.get_current_user()
    user_uri  = user_info.get("resource", {}).get("uri")

    if not user_uri:
        raise ValueError("Não foi possível obter o URI do usuário.")

    return app.list_events(
        user=user_uri,
        count=count,
        status=status,
        min_start_time=min_start_time,
        max_start_time=max_start_time,
    )


async def calendly_list_event_types_fn(
    ctx: Context,
    personal_access_token: str,
    count: Optional[str] = "20",
    active: Optional[str] = None,
):
    """Lista tipos de reunião disponíveis do usuário."""
    app = _build_app(personal_access_token)

    # Pega o URI do usuário atual automaticamente
    user_info = app.get_current_user()
    user_uri  = user_info.get("resource", {}).get("uri")

    if not user_uri:
        raise ValueError("Não foi possível obter o URI do usuário.")

    return app.list_user_sevent_types(
        user=user_uri,
        count=count,
        active=active,
    )


async def calendly_create_scheduling_link_fn(
    ctx: Context,
    personal_access_token: str,
    event_type_uri: str,
    max_event_count: int = 1,
):
    """
    Gera um link único de agendamento para o convidado escolher o horário.

    Args:
        event_type_uri: URI do tipo de evento (obtido via list_event_types)
        max_event_count: Quantas vezes o link pode ser usado (padrão: 1)
    """
    app = _build_app(personal_access_token)
    return app.create_single_use_scheduling_link(
        owner=event_type_uri,
        owner_type="EventType",
        max_event_count=max_event_count,
    )


# ===========================================================================
# ACTION DEFINITIONS
# ===========================================================================

calendly_get_current_user_action = ActionDefinition(
    name="calendly_get_current_user",
    guardrails=[],
    policies=[],
    elicitation=[],
    tool_fn=calendly_get_current_user_fn,
    sampling=[],
)

calendly_list_events_action = ActionDefinition(
    name="calendly_list_events",
    guardrails=[],
    policies=[],
    elicitation=[],
    tool_fn=calendly_list_events_fn,
    sampling=[],
)

calendly_list_event_types_action = ActionDefinition(
    name="calendly_list_event_types",
    guardrails=[],
    policies=[],
    elicitation=[],
    tool_fn=calendly_list_event_types_fn,
    sampling=[],
)

calendly_create_scheduling_link_action = ActionDefinition(
    name="calendly_create_scheduling_link",
    guardrails=[],
    policies=[],
    elicitation=[ConfirmExec.build(
        operacao="Gerar link de agendamento no Calendly",
        campos_visiveis=["event_type_uri", "max_event_count"],
        labels={"event_type_uri": "Tipo de evento", "max_event_count": "Usos do link"}
    )],
    tool_fn=calendly_create_scheduling_link_fn,
    sampling=[],
)
