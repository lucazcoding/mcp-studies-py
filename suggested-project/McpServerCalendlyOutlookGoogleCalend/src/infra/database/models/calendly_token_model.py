from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from ..config import Base


class CalendlyTokenModel(Base):
    __tablename__ = "calendly_tokens"
    
    id = Column(Integer, primary_key=True, index=True)
    personal_access_token = Column(String(500), nullable=False)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    def to_entity(self):
        from domain.entities.calendly_token import CalendlyToken
        return CalendlyToken(
            id=self.id,
            personal_access_token=self.personal_access_token,
            created_at=self.created_at,
            updated_at=self.updated_at
        )
    
    @classmethod
    def from_entity(cls, entity):
        return cls(
            id=entity.id,
            personal_access_token=entity.personal_access_token,
            created_at=entity.created_at,
            updated_at=entity.updated_at
        )