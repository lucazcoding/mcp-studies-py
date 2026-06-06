"""
Integração OAuth para Outlook (Microsoft Graph) sem banco de dados.
Recebe credenciais via parâmetros e renova o access_token automaticamente.
Idêntico em padrão ao GoogleCalendarOAuthIntegration.
"""
import requests
from typing import Dict
from universal_mcp.integrations import Integration


class OutlookOAuthIntegration(Integration):
    """
    Integration que recebe as 3 credenciais via parâmetros:
        - client_id
        - client_secret
        - refresh_token

    O access_token é obtido e renovado automaticamente.
    Nenhum banco de dados, nenhum arquivo, nenhum fluxo interativo.
    """

    TOKEN_URL = "https://login.microsoftonline.com/common/oauth2/v2.0/token"

    def __init__(self, client_id: str, client_secret: str, refresh_token: str):
        self.name = "outlook_integration"
        self.type = "oauth"
        self.store = None

        self.client_id = client_id
        self.client_secret = client_secret
        self.refresh_token = refresh_token
        self._access_token: str | None = None

    def _fetch_access_token(self) -> str:
        """Troca o refresh_token por um novo access_token."""
        response = requests.post(
            self.TOKEN_URL,
            data={
                "grant_type":    "refresh_token",
                "client_id":     self.client_id,
                "client_secret": self.client_secret,
                "refresh_token": self.refresh_token,
            },
        )
        response.raise_for_status()
        self._access_token = response.json()["access_token"]
        return self._access_token

    def get_credentials(self) -> Dict[str, str]:
        """
        Fornece o dicionário de credenciais no formato esperado pelos Applications
        da universal_mcp.
        """
        return {
            "access_token": self.get_token()
        }

    def get_headers(self) -> Dict[str, str]:
        """Retorna headers com Bearer token — renova se necessário."""
        if not self._access_token:
            self._fetch_access_token()
        return {
            "Authorization": f"Bearer {self._access_token}",
            "Content-Type":  "application/json",
        }

    def get_token(self) -> str:
        if not self._access_token:
            self._fetch_access_token()
        return self._access_token
