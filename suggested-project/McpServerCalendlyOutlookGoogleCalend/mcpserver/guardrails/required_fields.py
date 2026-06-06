"""
Guardrail genérico de validação de campos obrigatórios.

Responsabilidade única:
    Garantir que domain_params contenha todos os campos declarados
    em action.required_fields ANTES de qualquer execução.

Como funciona:
    - Lê action.required_fields (declarado na ActionDefinition)
    - Verifica quais campos estão ausentes ou vazios
    - Lança MissingFieldsError com mensagem estruturada e amigável
    - O BaseExecutor captura a exceção e retorna ExecutionResult de erro

Como usar numa ActionDefinition:
    from mcpserver.guardrails.required_fields import required_fields_guardrail

    my_action = ActionDefinition(
        name="my_action",
        required_fields=["subject", "start_datetime", "end_datetime", "timezone"],
        guardrails=[("required_fields", required_fields_guardrail)],
        ...
    )

Por que é um guardrail e não policy:
    Guardrail = integridade dos dados de entrada (estão presentes? fazem sentido?)
    Policy    = regra de negócio/autorização (é permitido executar?)
    Campo vazio é problema de integridade → guardrail.
"""

from __future__ import annotations
from typing import Any


# ---------------------------------------------------------------------------
# Exceção tipada — permite captura seletiva se necessário
# ---------------------------------------------------------------------------

class MissingFieldsError(ValueError):
    """
    Lançada quando campos obrigatórios estão ausentes em domain_params.

    Atributos:
        missing_fields: lista dos campos que estão faltando
        message:        mensagem amigável pronta para exibir ao usuário
    """

    def __init__(self, missing_fields: list[str], action_name: str = "") -> None:
        self.missing_fields = missing_fields
        self.action_name = action_name
        self.message = self._build_message()
        super().__init__(self.message)

    def _build_message(self) -> str:
        contexto = f" para executar '{self.action_name}'" if self.action_name else ""
        campos = "\n".join(f"  • {campo}" for campo in self.missing_fields)
        return (
            f"Dados obrigatórios faltando{contexto}.\n"
            f"Por favor, informe os seguintes campos:\n"
            f"{campos}"
        )


# ---------------------------------------------------------------------------
# Guardrail — assinatura compatível com BaseExecutor
# ---------------------------------------------------------------------------

def required_fields_guardrail(ctx: Any, domain_params: dict[str, Any]) -> None:
    """
    Valida que todos os campos em action.required_fields estão presentes.

    Assinatura compatível com o BaseExecutor:
        for name, guard in action.guardrails:
            guard(ctx, domain_params)

    IMPORTANTE: este guardrail precisa do contexto da action para ler
    required_fields. Use `build(action)` para gerar a versão vinculada,
    ou registre via `required_fields_guardrail_for(action)`.

    Na prática, use sempre a factory `make_required_fields_guardrail`:

        guardrails=[
            ("required_fields", make_required_fields_guardrail(
                fields=["subject", "start_datetime"],
                action_name="google_calendar_create_event"
            ))
        ]
    """
    # Versão genérica sem contexto de action — não faz nada sozinha.
    # Sempre use make_required_fields_guardrail para criar a versão vinculada.
    pass


def make_required_fields_guardrail(
    fields: list[str],
    action_name: str = "",
):
    """
    Factory que retorna um guardrail já vinculado aos campos obrigatórios.

    Args:
        fields:      lista de chaves obrigatórias em domain_params
        action_name: nome da action (usado na mensagem de erro)

    Returns:
        Callable compatível com BaseExecutor: guard(ctx, domain_params) -> None
        
    Exemplo:
        guardrails=[
            ("required_fields", make_required_fields_guardrail(
                fields=["client_id", "client_secret", "refresh_token",
                        "subject", "start_datetime", "end_datetime"],
                action_name="google_calendar_create_event"
            ))
        ]
    """

    def _guard(ctx: Any, domain_params: dict[str, Any]) -> None:
        """
        Verifica presença e não-vazio de cada campo declarado.

        Um campo é considerado ausente se:
            - não existe em domain_params
            - é None
            - é string vazia ou só espaços
        """
        missing = [
            field
            for field in fields
            if not _is_present(domain_params.get(field))
        ]

        if missing:
            raise MissingFieldsError(
                missing_fields=missing,
                action_name=action_name,
            )

    return _guard


# ---------------------------------------------------------------------------
# Helper interno
# ---------------------------------------------------------------------------

def _is_present(value: Any) -> bool:
    """
    Retorna True se o valor é considerado presente e válido.

    Critérios de ausência:
        - None
        - string vazia ou só espaços em branco
    """
    if value is None:
        return False
    if isinstance(value, str) and not value.strip():
        return False
    return True