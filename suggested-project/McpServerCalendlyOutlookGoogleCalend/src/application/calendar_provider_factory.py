from universal_mcp.integrations import ApiKeyIntegration, OAuthIntegration

from domain.enums.calendar_provider import CalendarProvider
from infra.database.repositories.calendly_repository_impl import CalendlyRepositoryImpl
from infra.database.repositories.google_calendar_repository_impl import GoogleCalendarRepositoryImpl
from infra.database.repositories.outlook_repository_impl import OutlookRepositoryImpl

class CalendarProviderFactory:
    def __init__(self, db_session):
        self.db = db_session

    def get_provider(self, provider: CalendarProvider, token_id: int):
        """
        Retorna um objeto de provedor de calendario dado o tipo de provedor e o id do token.

        Par metros:
            provider (CalendarProvider): O tipo de provedor de calend rio.
            token_id (int): O id do token a ser usado para autentica o.

        Retorna:
            providers.base.CalendarProviderApp: O objeto de provedor de calend rio.
        """
        if provider == CalendarProvider.GOOGLE_CALENDAR:
            repo = GoogleCalendarRepositoryImpl(self.db)
            token = repo.find_by_id(token_id)
            integration = OAuthIntegration(
                access_token=token.access_token,
                refresh_token=token.refresh_token,
                client_id=token.client_id,
                client_secret=token.client_secret,
            )
            from providers.google_calendar.src.universal_mcp_google_calendar.app import GoogleCalendarApp
            return GoogleCalendarApp(integration=integration)

        elif provider == CalendarProvider.OUTLOOK:
            repo = OutlookRepositoryImpl(self.db)
            token = repo.find_by_id(token_id)
            integration = OAuthIntegration(
                access_token=token.access_token,
                refresh_token=token.refresh_token,
                client_id=token.client_id,
                client_secret=token.client_secret,
                tenant_id=token.tenant_id,
            )
            from providers.outlook.src.universal_mcp_outlook.app import OutlookApp
            return OutlookApp(integration=integration)

        elif provider == CalendarProvider.CALENDLY:
            repo = CalendlyRepositoryImpl(self.db)
            token = repo.find_by_id(token_id)
            integration = ApiKeyIntegration(
                api_key=token.personal_access_token
            )
            from providers.calendly.src.universal_mcp_calendly.app import CalendlyApp
            return CalendlyApp(integration=integration)