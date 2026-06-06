from abc import ABC, abstractmethod
from typing import Optional
from ..entities.outlook_token import OutlookToken


class OutlookRepository(ABC):
    
    @abstractmethod
    def save(self, token: OutlookToken) -> OutlookToken:
        pass
    
    @abstractmethod
    def find_by_id(self, token_id: int) -> Optional[OutlookToken]:
        pass
    
    @abstractmethod
    def find_by_client_id(self, client_id: str) -> Optional[OutlookToken]:
        pass
    
    @abstractmethod
    def find_by_tenant_id(self, tenant_id: str) -> Optional[OutlookToken]:
        pass
    
    @abstractmethod
    def find_all(self) -> list[OutlookToken]:
        pass
    
    @abstractmethod
    def update(self, token: OutlookToken) -> OutlookToken:
        pass
    
    @abstractmethod
    def delete(self, token_id: int) -> bool:
        pass
    
    @abstractmethod
    def find_latest(self) -> Optional[OutlookToken]:
        pass