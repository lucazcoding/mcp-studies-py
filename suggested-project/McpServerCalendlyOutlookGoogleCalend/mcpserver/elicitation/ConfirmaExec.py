"""
ConfirmExec — Elicitation genérico para qualquer ActionDefinition.

Funciona com o BaseExecutor que chama: elicitation_fn(ctx, domain_params)

Uso nas ActionDefinitions:
    from mcpserver.elicitation.confirm_exec import ConfirmExec

    minha_action = ActionDefinition(
        name="minha_action",
        elicitation=[ConfirmExec.build(
            operacao="Criar evento no Google Calendar",
            campos_visiveis=["summary", "start_datetime", "end_datetime", "location"],
            campos_sensiveis=["client_id", "client_secret", "refresh_token"],
        )],
        tool_fn=minha_tool_fn,
        ...
    )
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from fastmcp import Context


# ===========================================================================
# SCHEMA
# ===========================================================================

class ConfirmExecSchema(BaseModel):
    confirmar: bool = Field(
        ...,
        description="Confirmar a execução com os dados informados?"
    )


# ===========================================================================
# CONFIRM EXEC GENÉRICO
# ===========================================================================

class ConfirmExec:
    """
    Elicitation genérico e puramente determinístico.

    NÃO interpreta, NÃO avalia confiança, NÃO usa IA.
    Apenas exibe os parâmetros relevantes e pede confirmação.

    Compatível com o BaseExecutor:
        for elicitation_fn in action.elicitation:
            confirmado = await elicitation_fn(ctx, domain_params)
    """

    @staticmethod
    def build(
        operacao: str,
        campos_visiveis: Optional[List[str]] = None,
        campos_sensiveis: Optional[List[str]] = None,
        labels: Optional[Dict[str, str]] = None,
    ):
        """
        Fábrica que retorna um callable compatível com o BaseExecutor.

        Args:
            operacao:         Nome da operação exibido ao usuário.
                              Ex: "Criar evento no Google Calendar"

            campos_visiveis:  Lista de chaves do domain_params a exibir.
                              Se None, exibe todos exceto os sensíveis.
                              Ex: ["summary", "start_datetime", "end_datetime"]

            campos_sensiveis: Chaves a OCULTAR sempre (nunca exibir).
                              Ex: ["client_id", "client_secret", "refresh_token",
                                   "personal_access_token", "api_key"]

            labels:           Mapa de chave → label amigável para exibição.
                              Ex: {"start_datetime": "Início", "summary": "Título"}

        Returns:
            Callable async compatível com BaseExecutor:
                async def elicitation_fn(ctx, domain_params) -> bool
        """
        _sensiveis = set(campos_sensiveis or [
            "client_id", "client_secret", "refresh_token",
            "personal_access_token", "api_key", "access_token",
        ])
        _labels = labels or {}

        async def _confirmar(ctx: Context, domain_params: Dict[str, Any]) -> bool:
            # Decide quais campos mostrar
            if campos_visiveis:
                campos = {
                    k: domain_params[k]
                    for k in campos_visiveis
                    if k in domain_params and domain_params[k] is not None
                }
            else:
                campos = {
                    k: v
                    for k, v in domain_params.items()
                    if k not in _sensiveis and v is not None
                }

            # Formata os parâmetros visíveis
            if campos:
                params_lista = "\n".join(
                    f"  • {_labels.get(k, k)}: {v}"
                    for k, v in campos.items()
                )
                params_info = f"\n\n📌 Parâmetros:\n{params_lista}"
            else:
                params_info = ""

            result = await ctx.elicit(
                message=(
                    f"🧠 Confirma a execução?\n\n"
                    f"🔧 Operação: {operacao}"
                    f"{params_info}\n\n"
                    f"✅ Confirme para prosseguir."
                ),
                schema=ConfirmExecSchema,
            )

            if not result or not result.data:
                return False
            return bool(result.data.confirmar)

        return _confirmar