from abc import ABC, abstractmethod
from typing import Optional
from ..entities.calendly_token import CalendlyToken


class CalendlyRepository(ABC):
    
    @abstractmethod
    def save(self, token: CalendlyToken) -> CalendlyToken:
        pass
    
    @abstractmethod
    def find_by_id(self, token_id: int) -> Optional[CalendlyToken]:
        pass
    
    @abstractmethod
    def find_all(self) -> list[CalendlyToken]:
        pass
    
    @abstractmethod
    def update(self, token: CalendlyToken) -> CalendlyToken:
        pass
    
    @abstractmethod
    def delete(self, token_id: int) -> bool:
        pass
    
    @abstractmethod
    def find_latest(self) -> Optional[CalendlyToken]:
        pass