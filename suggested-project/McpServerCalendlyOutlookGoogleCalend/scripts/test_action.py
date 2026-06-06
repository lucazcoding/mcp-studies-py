
from typing import Any, Dict
from typing import Callable, Optional, List

class ActionDefinition:
    def __init__(
        self,
        *,
        name: str,
        guardrails: List[tuple],
        policies: List[tuple],
        elicitation: Optional[Callable],
        tool_fn: Callable,
        sampling: List[Callable] = [],
        parameters: Optional[Dict[str, Any]] = None
    ):
        self.name = name
        self.guardrails = guardrails
        self.policies = policies
        self.elicitation = elicitation
        self.tool_fn = tool_fn
        self.sampling = sampling
        self.parameters = parameters or {
            "type": "object",
            "properties": {},
            "required": [],
        }



test_action = ActionDefinition(
    name="test",
    tool_fn=lambda ctx: None,
    guardrails=[],
    policies=[],
    elicitation=None,
    sampling=[],
    parameters={
        "type": "object",
        "properties": {
            "name": {"type": "string"}
        },
        "required": ["name"]
    }
)


if __name__ == "__main__":
    print(test_action.parameters)