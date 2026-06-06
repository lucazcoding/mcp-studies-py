from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from ..config import Base


class GoogleCalendarTokenModel(Base):
    __tablename__ = "google_calendar_tokens"
    
    id = Column(Integer, primary_key=True, index=True)
    access_token = Column(String(1000), nullable=False)
    refresh_token = Column(String(500), nullable=False)
    client_id = Column(String(500), nullable=False)
    client_secret = Column(String(500), nullable=False)
    token_expiry = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    def to_entity(self):
        from domain.entities.google_calendar_token import GoogleCalendarToken
        return GoogleCalendarToken(
            id=self.id,
            access_token=self.access_token,
            refresh_token=self.refresh_token,
            client_id=self.client_id,
            client_secret=self.client_secret,
            token_expiry=self.token_expiry,
            created_at=self.created_at,
            updated_at=self.updated_at
        )
    
    @classmethod
    def from_entity(cls, entity):
        return cls(
            id=entity.id,
            access_token=entity.access_token,
            refresh_token=entity.refresh_token,
            client_id=entity.client_id,
            client_secret=entity.client_secret,
            token_expiry=entity.token_expiry,
            created_at=entity.created_at,
            updated_at=entity.updated_at
        )