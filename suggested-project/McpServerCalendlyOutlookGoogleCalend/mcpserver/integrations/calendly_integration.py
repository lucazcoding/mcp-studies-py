"""
Integração para Calendly via Personal Access Token.
Muito mais simples que OAuth — um único token.
"""
from universal_mcp.integrations import Integration


class CalendlyApiKeyIntegration(Integration):
    """
    Recebe o personal_access_token diretamente como parâmetro.
    Sem OAuth, sem refresh_token, sem fluxo interativo.
    """

    def __init__(self, personal_access_token: str):
        self.name = "calendly_integration"
        self.type = "api_key"
        self.store = None
        self.personal_access_token = personal_access_token

    def get_headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.personal_access_token}",
            "Content-Type":  "application/json",
        }

    def get_credentials(self) -> dict:
        return {"api_key": self.personal_access_token}

    def get_token(self) -> str:
        return self.personal_access_token
