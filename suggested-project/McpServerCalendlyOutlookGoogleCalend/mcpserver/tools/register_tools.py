"""
register_tools.py — Registro de todas as tools MCP do servidor.

Princípio crítico das assinaturas MCP:
    Todos os parâmetros de negócio devem ser Optional com default None.
    A IA não deve ver campos obrigatórios — caso contrário, ela inventa
    valores para preenchê-los antes de chamar o servidor, contornando
    guardrails e elicitations.

    Quem decide o que é obrigatório é o pipeline interno:
        guardrails → elicitation (ConsultaDados) → tool_fn
"""

from typing import List, Literal, Optional
from mcp.server.fastmcp import FastMCP, Context

from mcpserver.executor.base_executor import BaseExecutor
from mcpserver.helpers.result_helper import ResultHelper
from mcpserver.actions.somar_action import somar_action


# ===========================================================================
# TOOLS DE TESTE
# ===========================================================================

def register_tools(mcp: FastMCP):
    print("🧩 register_tools EXECUTANDO")

    @mcp.tool(name="teste_tool", description="Tool inicial para teste de funcionalidades")
    def teste_tool():
        return {"ok": True}

    @mcp.tool(name="somar_teste", description="Tool inicial para teste de funcionalidades")
    async def somar_teste(n1: int, n2: int, ctx: Context):
        domain_params = {"n1": n1, "n2": n2}
        execution_result = await BaseExecutor.execute_action(
            ctx=ctx,
            action=somar_action,
            domain_params=domain_params,
        )
        return ResultHelper.unwrap_result(execution_result)


# ===========================================================================
# GOOGLE CALENDAR
# ===========================================================================

from mcpserver.actions.google_calendar_actions import (
    google_calendar_list_events_action,
    google_calendar_create_event_action,
)


def register_google_calendar_tools(mcp: FastMCP):

    @mcp.tool(
        name="google_calendar_list_events",
        description=(
            "Lista eventos do Google Calendar. "
            "Requer client_id, client_secret e refresh_token do usuário."
        ),
    )
    async def google_calendar_list_events(
        ctx: Context,
        client_id: str,
        client_secret: str,
        refresh_token: str,
        max_results: int = 10,
        time_min: Optional[str] = None,
        time_max: Optional[str] = None,
    ):
        domain_params = {
            "client_id":     client_id,
            "client_secret": client_secret,
            "refresh_token": refresh_token,
            "max_results":   max_results,
            "time_min":      time_min,
            "time_max":      time_max,
        }
        execution_result = await BaseExecutor.execute_action(
            ctx=ctx,
            action=google_calendar_list_events_action,
            domain_params=domain_params,
        )
        return ResultHelper.unwrap_result(execution_result)

    @mcp.tool(
        name="google_calendar_create_event",
        description=(
            "Cria um evento no Google Calendar. "
            "Requer client_id, client_secret e refresh_token do usuário."
        ),
    )
    async def google_calendar_create_event(
        ctx: Context,
        client_id: str,
        client_secret: str,
        refresh_token: str,
        summary: str,
        start_datetime: str,
        end_datetime: str,
        time_zone: str = "America/Sao_Paulo",
        description: Optional[str] = None,
        location: Optional[str] = None,
    ):
        domain_params = {
            "client_id":      client_id,
            "client_secret":  client_secret,
            "refresh_token":  refresh_token,
            "subject":        summary,
            "start_datetime": start_datetime,
            "end_datetime":   end_datetime,
            "time_zone":      time_zone,
            "description":    description,
            "location":       location,
        }
        execution_result = await BaseExecutor.execute_action(
            ctx=ctx,
            action=google_calendar_create_event_action,
            domain_params=domain_params,
        )
        return ResultHelper.unwrap_result(execution_result)


# ===========================================================================
# CALENDLY
# ===========================================================================

from mcpserver.actions.calendly_actions import (
    calendly_get_current_user_action,
    calendly_list_events_action,
    calendly_list_event_types_action,
    calendly_create_scheduling_link_action,
)


def register_calendly_tools(mcp: FastMCP):

    @mcp.tool(
        name="calendly_get_current_user",
        description="Valida o token do Calendly e retorna dados do usuário atual.",
    )
    async def calendly_get_current_user(
        ctx: Context,
        personal_access_token: str,
    ):
        execution_result = await BaseExecutor.execute_action(
            ctx=ctx,
            action=calendly_get_current_user_action,
            domain_params={"personal_access_token": personal_access_token},
        )
        return ResultHelper.unwrap_result(execution_result)

    @mcp.tool(
        name="calendly_list_events",
        description="Lista eventos agendados do usuário no Calendly.",
    )
    async def calendly_list_events(
        ctx: Context,
        personal_access_token: str,
        count: str = "20",
        status: Optional[str] = None,
        min_start_time: Optional[str] = None,
        max_start_time: Optional[str] = None,
    ):
        domain_params = {
            "personal_access_token": personal_access_token,
            "count":          count,
            "status":         status,
            "min_start_time": min_start_time,
            "max_start_time": max_start_time,
        }
        execution_result = await BaseExecutor.execute_action(
            ctx=ctx,
            action=calendly_list_events_action,
            domain_params=domain_params,
        )
        return ResultHelper.unwrap_result(execution_result)

    @mcp.tool(
        name="calendly_list_event_types",
        description="Lista os tipos de reunião disponíveis do usuário no Calendly.",
    )
    async def calendly_list_event_types(
        ctx: Context,
        personal_access_token: str,
        count: str = "20",
        active: Optional[str] = None,
    ):
        domain_params = {
            "personal_access_token": personal_access_token,
            "count":  count,
            "active": active,
        }
        execution_result = await BaseExecutor.execute_action(
            ctx=ctx,
            action=calendly_list_event_types_action,
            domain_params=domain_params,
        )
        return ResultHelper.unwrap_result(execution_result)

    @mcp.tool(
        name="calendly_create_scheduling_link",
        description="Gera um link único para o convidado agendar uma reunião no Calendly.",
    )
    async def calendly_create_scheduling_link(
        ctx: Context,
        personal_access_token: str,
        event_type_uri: str,
        max_event_count: int = 1,
    ):
        domain_params = {
            "personal_access_token": personal_access_token,
            "event_type_uri":        event_type_uri,
            "max_event_count":       max_event_count,
        }
        execution_result = await BaseExecutor.execute_action(
            ctx=ctx,
            action=calendly_create_scheduling_link_action,
            domain_params=domain_params,
        )
        return ResultHelper.unwrap_result(execution_result)


# ===========================================================================
# OUTLOOK
# ===========================================================================

from mcpserver.actions.outlook_actions import (
    outlook_list_calendar_events_action,
    outlook_create_calendar_event_action,
)


def register_outlook_calendar_tools(mcp: FastMCP):

    @mcp.tool(
        name="outlook_list_calendar_events",
        description=(
            "Lista eventos do calendário do Outlook. "
            "Requer client_id, client_secret e refresh_token."
        ),
    )
    async def outlook_list_calendar_events(
        ctx: Context,
        client_id: str,
        client_secret: str,
        refresh_token: str,
        max_results: int = 10,
        start: Optional[str] = None,
        end: Optional[str] = None,
        timezone: str = "UTC",
    ):
        domain_params = {
            "client_id":     client_id,
            "client_secret": client_secret,
            "refresh_token": refresh_token,
            "max_results":   max_results,
            "start":         start,
            "end":           end,
            "timezone":      timezone,
        }
        execution_result = await BaseExecutor.execute_action(
            ctx=ctx,
            action=outlook_list_calendar_events_action,
            domain_params=domain_params,
        )
        return ResultHelper.unwrap_result(execution_result)

    @mcp.tool(
        name="outlook_create_calendar_event",
        description=(
            "Cria um evento no calendário do Outlook. "
            "Requer client_id, client_secret e refresh_token."
        ),
    )
    async def outlook_create_calendar_event(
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
    ):
        domain_params = {
            "client_id":      client_id,
            "client_secret":  client_secret,
            "refresh_token":  refresh_token,
            "subject":        subject,
            "start_datetime": start_datetime,
            "end_datetime":   end_datetime,
            "timezone":       timezone,
            "description":    description,
            "location":       location,
            "attendees":      attendees or [],
        }
        execution_result = await BaseExecutor.execute_action(
            ctx=ctx,
            action=outlook_create_calendar_event_action,
            domain_params=domain_params,
        )
        return ResultHelper.unwrap_result(execution_result)


# ===========================================================================
# SCHEDULING — TOOLS GENÉRICAS MULTI-PROVEDOR
#
# REGRA CRÍTICA: todos os parâmetros de negócio são Optional[str] = None.
# A IA envia o que sabe. O pipeline decide o que falta e coleta via elicitation.
# Campos obrigatórios na assinatura = IA inventa valores = guardrails inúteis.
# ===========================================================================

from mcpserver.actions.scheduling_actions import (
    scheduling_create_event_action,
    scheduling_list_events_action,
)


def register_scheduling_tools(mcp: FastMCP):

    @mcp.tool(
        name="scheduling_create_event",
        description=(
            "Cria um evento ou agendamento em qualquer provedor de calendário. "
            "Informe provider_type: 'google_calendar', 'outlook' ou 'calendly'. "
            "Envie apenas o que souber — os dados faltantes serão solicitados."
        ),
    )
    async def scheduling_create_event(
        ctx: Context,
        provider_type: str,
        # Credenciais OAuth (Google / Outlook)
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        refresh_token: Optional[str] = None,
        # Dados do evento (Google / Outlook)
        subject: Optional[str] = None,
        start_datetime: Optional[str] = None,
        end_datetime: Optional[str] = None,
        timezone: Optional[str] = None,
        description: Optional[str] = None,
        location: Optional[str] = None,
        # Calendly
        personal_access_token: Optional[str] = None,
        event_type_uri: Optional[str] = None,
        max_event_count: Optional[int] = None,
    ):
        domain_params = {
            "provider_type":         provider_type,
            "client_id":             client_id,
            "client_secret":         client_secret,
            "refresh_token":         refresh_token,
            "subject":               subject,
            "start_datetime":        start_datetime,
            "end_datetime":          end_datetime,
            "timezone":              timezone,
            "description":           description,
            "location":              location,
            "personal_access_token": personal_access_token,
            "event_type_uri":        event_type_uri,
            "max_event_count":       max_event_count,
        }
        execution_result = await BaseExecutor.execute_action(
            ctx=ctx,
            action=scheduling_create_event_action,
            domain_params=domain_params,
        )
        return ResultHelper.unwrap_result(execution_result)

    @mcp.tool(
        name="scheduling_list_events",
        description=(
            "Lista eventos ou agendamentos em qualquer provedor de calendário. "
            "Informe provider_type: 'google_calendar', 'outlook' ou 'calendly'. "
            "Envie apenas o que souber — os dados faltantes serão solicitados."
        ),
    )
    async def scheduling_list_events(
        ctx: Context,
        provider_type: str,
        # Credenciais OAuth (Google / Outlook)
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        refresh_token: Optional[str] = None,
        # Filtros comuns
        max_results: Optional[int] = None,
        time_min: Optional[str] = None,
        time_max: Optional[str] = None,
        timezone: Optional[str] = None,
        # Calendly
        personal_access_token: Optional[str] = None,
        status: Optional[str] = None,
    ):
        domain_params = {
            "provider_type":         provider_type,
            "client_id":             client_id,
            "client_secret":         client_secret,
            "refresh_token":         refresh_token,
            "max_results":           max_results,
            "time_min":              time_min,
            "time_max":              time_max,
            "timezone":              timezone,
            "personal_access_token": personal_access_token,
            "status":                status,
        }
        execution_result = await BaseExecutor.execute_action(
            ctx=ctx,
            action=scheduling_list_events_action,
            domain_params=domain_params,
        )
        return ResultHelper.unwrap_result(execution_result)