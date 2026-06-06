from mcpserver.actions.base import ActionDefinition
from mcpserver.deterministic.somar_deterministic import somar

somar_action = ActionDefinition(
    name="somar_teste",
    guardrails=[],
    policies=[],
    elicitation=[],
    tool_fn=somar,
    sampling=[]
)