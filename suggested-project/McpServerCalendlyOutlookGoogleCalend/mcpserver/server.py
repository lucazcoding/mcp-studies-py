from mcp.server.fastmcp import FastMCP
from config.configuracao import settings
from mcpserver.tools.register_tools import register_tools
from mcpserver.prompts.register_prompts import register_prompt
from mcpserver.resources.register_resources import register_resources
from mcpserver.tools.register_tools import register_google_calendar_tools
from mcpserver.tools.register_tools import register_calendly_tools
from mcpserver.tools.register_tools import register_outlook_calendar_tools
from mcpserver.tools.register_tools import register_scheduling_tools




#colocar lifespan quando viver banco de dados
mcp = FastMCP(name=settings.SERVER_NAME, port=settings.SERVER_PORT)



# Registrar resources
register_resources(mcp)
register_tools(mcp)
register_prompt(mcp)
# register_google_calendar_tools(mcp)
# register_calendly_tools(mcp)
# register_outlook_calendar_tools(mcp)
register_scheduling_tools(mcp)



if __name__ == "__main__":
    # inicia servidor
    mcp.run('streamable-http')