"""
Scheduling Actions — camada genérica de agendamento multi-provedor.

Responsabilidade:
    Expor duas tools MCP genéricas (create / list) que funcionam
    sobre Google Calendar, Outlook e Calendly com uma única interface.

Fluxo por ActionDefinition:
    guardrails  → valida que provider_type está presente
    elicitation → coleta campos faltantes conforme o provedor  (condicional)
                → confirma com o usuário                       (sempre)
    tool_fn     → roteia para a action do provedor correto     (só executa)
"""

from typing import Any, Dict

from mcpserver.actions.base import ActionDefinition
from mcpserver.executor.result_executor import ExecutionResult
from mcpserver.executor.base_executor import BaseExecutor
from mcpserver.providers.types import ProviderType
from mcpserver.guardrails.required_fields import make_required_fields_guardrail
from mcpserver.elicitation.ConsultaDados import ConsultaDados
from mcpserver.elicitation.ConfirmaExec import ConfirmExec

from mcpserver.actions.google_calendar_actions import (
    google_calendar_create_event_action,
    google_calendar_list_events_action,
)
from mcpserver.actions.outlook_actions import (
    outlook_create_calendar_event_action,
    outlook_list_calendar_events_action,
)
from mcpserver.actions.calendly_actions import (
    calendly_create_scheduling_link_action,
    calendly_list_events_action,
)


# ===========================================================================
# LABELS E EXEMPLOS — conhecimento de domínio declarado aqui
# ===========================================================================

_LABELS_EVENTO = {
    "provider_type":  "provedor (google_calendar, outlook ou calendly)",
    "subject":        "título do evento",
    "start_datetime": "data e hora de início (ex: 2026-03-15T10:00:00)",
    "end_datetime":   "data e hora de fim   (ex: 2026-03-15T11:00:00)",
    "timezone":       "fuso horário (ex: America/Sao_Paulo)",
}

_LABELS_CALENDLY = {
    "personal_access_token": "token de acesso pessoal do Calendly",
    "event_type_uri":        "URI do tipo de evento (use calendly_list_event_types para obter)",
}

_EXEMPLO_EVENTO = {
    "subject":        "Reunião de alinhamento",
    "start_datetime": "2026-03-15T10:00:00",
    "end_datetime":   "2026-03-15T11:00:00",
    "timezone":       "America/Sao_Paulo",
}

_EXEMPLO_CALENDLY = {
    "event_type_uri": "https://api.calendly.com/event_types/XXXXXXXX",
}


# ===========================================================================
# ELICITATION CONDICIONAL
# Decide quais campos coletar baseado no provider_type em runtime.
# Resolve o problema de ter dois ConsultaDados na lista — o BaseExecutor
# executaria ambos independente do provedor, pedindo campos irrelevantes.
# ===========================================================================

def make_scheduling_create_elicitation():
    """
    Retorna um callable de elicitation que inspeciona provider_type
    e delega para o ConsultaDados correto.

    Google/Outlook → coleta: subject, start_datetime, end_datetime, timezone
    Calendly       → coleta: personal_access_token, event_type_uri
    """

    _consulta_google_outlook = ConsultaDados.build(
        campos_obrigatorios=[
            "subject",
            "start_datetime",
            "end_datetime",
            "timezone",
        ],
        contexto="para criar o evento",
        labels=_LABELS_EVENTO,
        exemplo=_EXEMPLO_EVENTO,
    )

    _consulta_calendly = ConsultaDados.build(
        campos_obrigatorios=[
            "personal_access_token",
            "event_type_uri",
        ],
        contexto="para gerar o link no Calendly",
        labels=_LABELS_CALENDLY,
        exemplo=_EXEMPLO_CALENDLY,
    )

    async def _elicitation_condicional(ctx: Any, domain_params: Dict[str, Any]) -> bool:
        provider_raw = domain_params.get("provider_type", "")

        try:
            provider = ProviderType(provider_raw)
        except ValueError:
            # Se provider_type inválido, deixa o guardrail tratar
            return True

        # --- Proteção: se tudo já está cheio, pula o ConsultaDados ---
        # Para Google/Outlook
        if provider == ProviderType.GOOGLE_CALENDAR or provider == ProviderType.OUTLOOK:
            obrigatorios = ["subject", "start_datetime", "end_datetime"]
            if all(domain_params.get(k) for k in obrigatorios):
                # Tudo já preenchido → pula o ConsultaDados e vai direto pros próximos elicitations
                return True

        # Para Calendly
        if provider == ProviderType.CALENDLY:
            obrigatorios = ["personal_access_token", "event_type_uri"]
            if all(domain_params.get(k) for k in obrigatorios):
                return True
        # ---

        # Se chega aqui, ainda falta algo → chama o ConsultaDados correto
        if provider == ProviderType.CALENDLY:
            return await _consulta_calendly(ctx, domain_params)
        else:
            return await _consulta_google_outlook(ctx, domain_params)

    return _elicitation_condicional



# ===========================================================================
# TOOL FN: CRIAR EVENTO — só roteia
# ===========================================================================

async def scheduling_create_event_fn(ctx: Any, **domain_params: Any) -> Any:
    """
    Roteia a criação de evento para o provedor correto.
    Recebe domain_params já validados e coletados pelo pipeline.
    Não valida, não coleta, não decide — apenas roteia.
    """
    provider_raw = domain_params.get("provider_type", "")

    try:
        provider = ProviderType(provider_raw)
    except ValueError:
        return ExecutionResult.make_error(
            f"provider_type inválido: '{provider_raw}'. "
            f"Valores aceitos: google_calendar, outlook, calendly."
        )

    if provider == ProviderType.GOOGLE_CALENDAR:
        return await BaseExecutor.execute_action(
            ctx=ctx,
            action=google_calendar_create_event_action,
            domain_params={
                "client_id":      domain_params.get("client_id"),
                "client_secret":  domain_params.get("client_secret"),
                "refresh_token":  domain_params.get("refresh_token"),
                "subject":        domain_params.get("subject"),
                "start_datetime": domain_params.get("start_datetime"),
                "end_datetime":   domain_params.get("end_datetime"),
                "time_zone":      domain_params.get("timezone") or "America/Sao_Paulo",
                "description":    domain_params.get("description"),
                "location":       domain_params.get("location"),
            },
        )

    if provider == ProviderType.OUTLOOK:
        return await BaseExecutor.execute_action(
            ctx=ctx,
            action=outlook_create_calendar_event_action,
            domain_params={
                "client_id":      domain_params.get("client_id"),
                "client_secret":  domain_params.get("client_secret"),
                "refresh_token":  domain_params.get("refresh_token"),
                "subject":        domain_params.get("subject"),
                "start_datetime": domain_params.get("start_datetime"),
                "end_datetime":   domain_params.get("end_datetime"),
                "timezone":       domain_params.get("timezone") or "America/Sao_Paulo",
                "description":    domain_params.get("description"),
                "location":       domain_params.get("location"),
                "attendees":      domain_params.get("attendees"),
            },
        )

    if provider == ProviderType.CALENDLY:
        return await BaseExecutor.execute_action(
            ctx=ctx,
            action=calendly_create_scheduling_link_action,
            domain_params={
                "personal_access_token": domain_params.get("personal_access_token"),
                "event_type_uri":        domain_params.get("event_type_uri"),
                "max_event_count":       domain_params.get("max_event_count") or 1,
            },
        )

    return ExecutionResult.make_error(
        f"provider_type não suportado: '{provider_raw}'."
    )


# ===========================================================================
# TOOL FN: LISTAR EVENTOS — só roteia
# ===========================================================================

async def scheduling_list_events_fn(ctx: Any, **domain_params: Any) -> Any:
    """
    Roteia a listagem de eventos para o provedor correto.
    Recebe domain_params já validados e coletados pelo pipeline.
    Não valida, não coleta, não decide — apenas roteia.
    """
    provider_raw = domain_params.get("provider_type", "")

    try:
        provider = ProviderType(provider_raw)
    except ValueError:
        return ExecutionResult.make_error(
            f"provider_type inválido: '{provider_raw}'. "
            f"Valores aceitos: google_calendar, outlook, calendly."
        )

    if provider == ProviderType.GOOGLE_CALENDAR:
        return await BaseExecutor.execute_action(
            ctx=ctx,
            action=google_calendar_list_events_action,
            domain_params={
                "client_id":     domain_params.get("client_id"),
                "client_secret": domain_params.get("client_secret"),
                "refresh_token": domain_params.get("refresh_token"),
                "max_results":   domain_params.get("max_results") or 10,
                "time_min":      domain_params.get("time_min"),
                "time_max":      domain_params.get("time_max"),
            },
        )

    if provider == ProviderType.OUTLOOK:
        return await BaseExecutor.execute_action(
            ctx=ctx,
            action=outlook_list_calendar_events_action,
            domain_params={
                "client_id":     domain_params.get("client_id"),
                "client_secret": domain_params.get("client_secret"),
                "refresh_token": domain_params.get("refresh_token"),
                "max_results":   domain_params.get("max_results") or 10,
                "start":         domain_params.get("time_min"),
                "end":           domain_params.get("time_max"),
                "timezone":      domain_params.get("timezone") or "UTC",
            },
        )

    if provider == ProviderType.CALENDLY:
        return await BaseExecutor.execute_action(
            ctx=ctx,
            action=calendly_list_events_action,
            domain_params={
                "personal_access_token": domain_params.get("personal_access_token"),
                "count":                 domain_params.get("max_results") or 20,
                "status":                domain_params.get("status"),
                "min_start_time":        domain_params.get("time_min"),
                "max_start_time":        domain_params.get("time_max"),
            },
        )

    return ExecutionResult.make_error(
        f"provider_type não suportado: '{provider_raw}'."
    )


# ===========================================================================
# ACTION DEFINITIONS
# ===========================================================================

scheduling_create_event_action = ActionDefinition(
    name="scheduling_create_event",
    guardrails=[
        ("required_fields", make_required_fields_guardrail(
            fields=["provider_type"],
            action_name="scheduling_create_event",
        )),
    ],
    policies=[],
    elicitation=[
        # 1º — coleta campos conforme o provedor (condicional em runtime)
        make_scheduling_create_elicitation(),
        # 2º — confirma com o usuário antes de executar (sempre)
        ConfirmExec.build(
            operacao="Criar evento / gerar link de agendamento",
            campos_visiveis=[
                "provider_type",
                "subject",
                "start_datetime",
                "end_datetime",
                "timezone",
                "event_type_uri",
            ],
            campos_sensiveis=[
                "client_id",
                "client_secret",
                "refresh_token",
                "personal_access_token",
            ],
            labels={**_LABELS_EVENTO, **_LABELS_CALENDLY},
        ),
    ],
    tool_fn=scheduling_create_event_fn,
    sampling=[],
)


scheduling_list_events_action = ActionDefinition(
    name="scheduling_list_events",
    guardrails=[
        ("required_fields", make_required_fields_guardrail(
            fields=["provider_type"],
            action_name="scheduling_list_events",
        )),
    ],
    policies=[],
    elicitation=[
        ConfirmExec.build(
            operacao="Listar eventos de calendário",
            campos_visiveis=["provider_type", "max_results", "time_min", "time_max"],
            campos_sensiveis=[
                "client_id",
                "client_secret",
                "refresh_token",
                "personal_access_token",
            ],
            labels={**_LABELS_EVENTO, **_LABELS_CALENDLY},
        ),
    ],
    tool_fn=scheduling_list_events_fn,
    sampling=[],
)