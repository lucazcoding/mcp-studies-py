"""
ConsultaDados — Elicitation genérico de coleta de dados faltantes.

Responsabilidade única:
    Detectar campos ausentes em domain_params, abrir ctx.elicit() pedindo
    apenas os que faltam, injetar os valores recebidos e retornar True/False.

O que este módulo NÃO sabe e NÃO deve saber:
    - Quais campos existem em qualquer domínio
    - Labels, exemplos ou contexto de nenhuma tool específica
    - Nada sobre calendário, Calendly, Google, Outlook ou qualquer provedor

Quem fornece o contexto de domínio:
    A ActionDefinition de cada action, via parâmetros do build().

Uso:
    from mcpserver.elicitation.consulta_dados import ConsultaDados

    ConsultaDados.build(
        campos_obrigatorios=["subject", "start_datetime", "end_datetime"],
        contexto="para criar o evento no Google Calendar",
        labels={
            "subject":        "título do evento",
            "start_datetime": "data e hora de início (ex: 2026-03-15T10:00:00)",
            "end_datetime":   "data e hora de fim   (ex: 2026-03-15T11:00:00)",
        },
        exemplo={
            "subject":        "Reunião de alinhamento",
            "start_datetime": "2026-03-15T10:00:00",
            "end_datetime":   "2026-03-15T11:00:00",
        },
    )

Posição no pipeline:
    ActionDefinition(
        guardrails=[("required_fields", make_required_fields_guardrail(...))],
        elicitation=[
            ConsultaDados.build(...),  # 1º: coleta o que falta
            ConfirmExec.build(...),    # 2º: confirma com o usuário
        ],
        tool_fn=...,
    )
"""

from __future__ import annotations

from pydantic import BaseModel, Field, create_model
from typing import Any, Callable, Dict, List, Optional
from fastmcp import Context
from mcp.server.elicitation import CancelledElicitation, DeclinedElicitation


# ---------------------------------------------------------------------------
# Schema base para modo texto (linhas chave:valor)
# ---------------------------------------------------------------------------

class ConsultaDadosSchema(BaseModel):
    message: str = Field(
        ...,
        description="Preencha com os dados solicitados no formato chave:valor"
    )


# ---------------------------------------------------------------------------
# ConsultaDados
# ---------------------------------------------------------------------------

class ConsultaDados:

    @staticmethod
    def build(
        campos_obrigatorios: List[str],
        contexto: Optional[str] = None,
        labels: Optional[Dict[str, str]] = None,
        exemplo: Optional[Dict[str, str]] = None,
        input_mode: str = "text",
    ) -> Callable:
        """
        Fábrica que retorna callable compatível com BaseExecutor.

        Args:
            campos_obrigatorios: Campos que a action precisa.
                                 Só pergunta os que estiverem faltando.
                                 Se nenhum faltar, retorna True imediato.

            contexto:   Texto exibido ao usuário descrevendo a operação.
                        Ex: "para criar o evento no Google Calendar"
                        Fornecido pela ActionDefinition — não pelo ConsultaDados.

            labels:     Mapa chave → descrição amigável do campo.
                        Ex: {"subject": "título do evento"}
                        Se não fornecido, usa o nome do campo diretamente.
                        Fornecido pela ActionDefinition — não pelo ConsultaDados.

            exemplo:    Mapa chave → valor de exemplo para exibir ao usuário.
                        Ex: {"subject": "Reunião de alinhamento"}
                        Fornecido pela ActionDefinition — não pelo ConsultaDados.

            input_mode: "text"   → usuário responde com linhas chave:valor
                        "object" → schema dinâmico por campo (Pydantic)
        """
        _labels   = labels or {}
        _exemplo  = exemplo or {}
        _contexto = contexto or ""

        async def _consultar(ctx: Context, domain_params: Dict[str, Any]) -> bool:

            # ------------------------------------------------------------------
            # 1. Detecta campos faltantes em runtime
            # ------------------------------------------------------------------
            faltantes = [
                c for c in campos_obrigatorios
                if not _is_present(domain_params.get(c))
            ]

            # Tudo presente → passa direto sem abrir elicit
            if not faltantes:
                return True

            # ------------------------------------------------------------------
            # 2. Monta mensagem com labels fornecidos de fora
            # ------------------------------------------------------------------
            lista = "\n".join(
                f"  • {_labels.get(c, c)}"
                for c in faltantes
            )
            ctx_msg = f" {_contexto}" if _contexto else ""

            # ------------------------------------------------------------------
            # 3. Monta exemplo apenas com os campos que estão faltando
            # ------------------------------------------------------------------
            exemplo_linhas = "\n".join(
                f"{c}: {_exemplo[c]}"
                for c in faltantes
                if c in _exemplo
            )

            # ------------------------------------------------------------------
            # 4. Abre elicit conforme o modo
            # ------------------------------------------------------------------
            if input_mode == "object":
                fields = {
                    name: (str, Field(..., description=_labels.get(name, name)))
                    for name in faltantes
                }
                DynamicSchema = create_model("ConsultaDadosDynamicSchema", **fields)
                result = await ctx.elicit(
                    message=(
                        f"Para continuar{ctx_msg}, preciso dos seguintes dados:\n\n"
                        f"📌 Dados necessários:\n{lista}"
                    ),
                    schema=DynamicSchema,
                )
            else:
                mensagem = (
                    f"Para continuar{ctx_msg}, preciso dos seguintes dados:\n\n"
                    f"📌 Dados necessários:\n{lista}\n\n"
                    f"Envie como linhas chave:valor."
                )
                if exemplo_linhas:
                    mensagem += f"\n\nExemplo:\n{exemplo_linhas}"

                result = await ctx.elicit(
                    message=mensagem,
                    schema=ConsultaDadosSchema,
                )

            # ------------------------------------------------------------------
            # 5. Trata os três estados possíveis do ElicitationResult
            # ------------------------------------------------------------------
            if isinstance(result, (CancelledElicitation, DeclinedElicitation)):
                return False

            if not result or not result.data:
                return False

            # ------------------------------------------------------------------
            # 6. Extrai e injeta os valores em domain_params
            # ------------------------------------------------------------------
            if input_mode == "object":
                data_dict = _extract_dict(result)
                if not data_dict:
                    return False
                for k in faltantes:
                    val = data_dict.get(k)
                    if not _is_present(val):
                        return False
                    domain_params[k] = val

            else:
                text = _extract_text(result)
                if not text:
                    return False
                parsed = _parse_key_value(text)
                for k in faltantes:
                    val = parsed.get(k)
                    if not _is_present(val):
                        return False
                    domain_params[k] = val

            return True

        return _consultar


# ---------------------------------------------------------------------------
# Helpers internos — sem conhecimento de domínio
# ---------------------------------------------------------------------------

def _is_present(value: Any) -> bool:
    """Retorna True se o valor é considerado presente e não-vazio."""
    if value is None:
        return False
    if isinstance(value, str) and not value.strip():
        return False
    return True


def _extract_dict(result: Any) -> Dict[str, Any]:
    """Extrai dict do ElicitationResult no modo object."""
    try:
        if hasattr(result, "data") and hasattr(result.data, "model_dump"):
            return result.data.model_dump()
        if hasattr(result, "model_dump"):
            return result.model_dump()
        if isinstance(result, dict):
            return result
    except Exception:
        pass
    return {}


def _extract_text(result: Any) -> str:
    """Extrai o campo 'message' do ElicitationResult no modo text."""
    try:
        if hasattr(result, "data") and hasattr(result.data, "model_dump"):
            return result.data.model_dump().get("message", "")
        if hasattr(result, "data") and isinstance(result.data, dict):
            return result.data.get("message", "")
        if hasattr(result, "model_dump"):
            return result.model_dump().get("message", "")
        if isinstance(result, dict):
            return result.get("message", "")
    except Exception:
        pass
    return ""


def _parse_key_value(text: str) -> Dict[str, str]:
    """Parseia linhas no formato 'chave: valor' em dict."""
    parsed: Dict[str, str] = {}
    for line in text.splitlines():
        line = line.strip()
        if ":" in line:
            key, _, val = line.partition(":")
            key = key.strip()
            val = val.strip()
            if key and val:
                parsed[key] = val
    return parsed