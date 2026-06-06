from abc import ABC, abstractmethod
from typing import Optional
from ..entities.google_calendar_token import GoogleCalendarToken


class GoogleCalendarRepository(ABC):
    
    @abstractmethod
    def save(self, token: GoogleCalendarToken) -> GoogleCalendarToken:
        pass
    
    @abstractmethod
    def find_by_id(self, token_id: int) -> Optional[GoogleCalendarToken]:
        pass
    
    @abstractmethod
    def find_by_client_id(self, client_id: str) -> Optional[GoogleCalendarToken]:
        pass
    
    @abstractmethod
    def find_all(self) -> list[GoogleCalendarToken]:
        pass
    
    @abstractmethod
    def update(self, token: GoogleCalendarToken) -> GoogleCalendarToken:
        pass
    
    @abstractmethod
    def delete(self, token_id: int) -> bool:
        pass
    
    @abstractmethod
    def find_latest(self) -> Optional[GoogleCalendarToken]:
        pass