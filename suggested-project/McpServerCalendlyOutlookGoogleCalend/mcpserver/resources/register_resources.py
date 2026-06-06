from sqlalchemy import text
from mcp.server.fastmcp import FastMCP, Context
from mcp.server.session import ServerSession



def register_resources(mcp: FastMCP):
    print("🧩 register_resources EXECUTANDO")
    @mcp.resource("db://mysql/teste")
    def mysql_resource():
        return {"MYSQL": True}
    
    
    
    
