from dataclasses import dataclass
from typing import Any, Optional, Literal

Status = Literal[
    "success", 
    "blocked_by_policy", 
    "cancelled", 
    "guardrail_error",
    "error"
]

@dataclass(frozen=True)
class ExecutionResult:
    """
    Resultado tipado da execução de uma ação no pipeline.
    
    Problemas que resolve:
    - Elimina contratos dict frágeis ("status", "result", etc.)
    - Torna impossível acessar campos inexistentes
    - Fornece contrato explícito e type-safe
    - Permite extensão sem quebrar código existente
    """
    status: Status
    result: Optional[Any] = None
    policy: Optional[str] = None
    reason: Optional[str] = None
    error: Optional[str] = None
    
    def is_success(self) -> bool:
        """Verifica se a execução foi bem-sucedida."""
        return self.status == "success"
    
    def is_blocked(self) -> bool:
        """Verifica se foi bloqueado por policy."""
        return self.status == "blocked_by_policy"
    
    def is_cancelled(self) -> bool:
        """Verifica se foi cancelado por elicitation."""
        return self.status == "cancelled"
    
    def get_error_details(self) -> str:
        """Obtém detalhes do erro para exibição."""
        return self.policy or self.reason or "Unknown reason"
    
    def is_error(self) -> bool:
        return self.status == "error"
        
    def __str__(self) -> str:
        return f"ExecutionResult(status={self.status}, result={self.result})"

    @classmethod
    def make_error(cls, msg: str) -> "ExecutionResult":
        return cls(status="error", reason=msg)
