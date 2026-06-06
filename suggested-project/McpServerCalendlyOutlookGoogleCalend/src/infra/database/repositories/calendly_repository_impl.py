from typing import Optional, List
from sqlalchemy.orm import Session
from domain.entities.calendly_token import CalendlyToken
from domain.repositories.calendly_repository import CalendlyRepository
from ..models.calendly_token_model import CalendlyTokenModel


class CalendlyRepositoryImpl(CalendlyRepository):
    
    def __init__(self, db: Session):
        self.db = db
    
    def save(self, token: CalendlyToken) -> CalendlyToken:
        db_token = CalendlyTokenModel.from_entity(token)
        self.db.add(db_token)
        self.db.commit()
        # Return the entity with the database-generated ID
        return CalendlyToken(
            id=db_token.id,
            personal_access_token=db_token.personal_access_token,
            created_at=db_token.created_at,
            updated_at=db_token.updated_at
        )
    
    def find_by_id(self, token_id: int) -> Optional[CalendlyToken]:
        db_token = self.db.query(CalendlyTokenModel).filter(CalendlyTokenModel.id == token_id).first()
        return db_token.to_entity() if db_token else None
    
    def find_all(self) -> List[CalendlyToken]:
        db_tokens = self.db.query(CalendlyTokenModel).all()
        return [token.to_entity() for token in db_tokens]
    
    def update(self, token: CalendlyToken) -> CalendlyToken:
        db_token = self.db.query(CalendlyTokenModel).filter(CalendlyTokenModel.id == token.id).first()
        if db_token:
            db_token.personal_access_token = token.personal_access_token
            db_token.updated_at = token.updated_at
            self.db.commit()
            return db_token.to_entity()
        raise ValueError(f"Token with id {token.id} not found")
    
    def delete(self, token_id: int) -> bool:
        db_token = self.db.query(CalendlyTokenModel).filter(CalendlyTokenModel.id == token_id).first()
        if db_token:
            self.db.delete(db_token)
            self.db.commit()
            return True
        return False
    
    def find_latest(self) -> Optional[CalendlyToken]:
        db_token = self.db.query(CalendlyTokenModel).order_by(CalendlyTokenModel.created_at.desc()).first()
        return db_token.to_entity() if db_token else None