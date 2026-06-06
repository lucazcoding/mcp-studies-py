"""
Integração OAuth para Google Calendar sem banco de dados.
Recebe credenciais via parâmetros e renova o access_token automaticamente.
"""
import requests
from universal_mcp.integrations import Integration


class GoogleCalendarOAuthIntegration(Integration):
    """
    Integration que recebe as 3 credenciais via parâmetros:
        - client_id
        - client_secret
        - refresh_token

    O access_token é obtido e renovado automaticamente.
    Nenhum banco de dados, nenhum arquivo, nenhum fluxo interativo.
    """

    TOKEN_URL = "https://oauth2.googleapis.com/token"

    def __init__(self, client_id: str, client_secret: str, refresh_token: str):
        self.name = "google_calendar_integration"
        self.type = "oauth"
        self.store = None

        self.client_id = client_id
        self.client_secret = client_secret
        self.refresh_token = refresh_token
        self._access_token: str | None = None

    def _fetch_access_token(self) -> str:
        """Troca o refresh_token por um novo access_token."""
        response = requests.post(self.TOKEN_URL, data={
            "grant_type":    "refresh_token",
            "client_id":     self.client_id,
            "client_secret": self.client_secret,
            "refresh_token": self.refresh_token,
        })
        response.raise_for_status()
        self._access_token = response.json()["access_token"]
        return self._access_token

    def get_credentials(self) -> dict:
        """
        Fornece o dicionário de credenciais no formato esperado pelos Applications
        da universal_mcp (que invocam integration.get_credentials()).
        """
        return {
            "access_token": self.get_token()
        }

    def get_headers(self) -> dict:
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
