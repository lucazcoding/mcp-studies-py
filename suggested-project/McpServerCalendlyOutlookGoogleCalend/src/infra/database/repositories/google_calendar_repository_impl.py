from typing import Optional, List
from sqlalchemy.orm import Session
from domain.entities.google_calendar_token import GoogleCalendarToken
from domain.repositories.google_calendar_repository import GoogleCalendarRepository
from ..models.google_calendar_token_model import GoogleCalendarTokenModel


class GoogleCalendarRepositoryImpl(GoogleCalendarRepository):
    
    def __init__(self, db: Session):
        self.db = db
    
    def save(self, token: GoogleCalendarToken) -> GoogleCalendarToken:
        db_token = GoogleCalendarTokenModel.from_entity(token)
        self.db.add(db_token)
        self.db.commit()
        # Return the entity with the database-generated ID
        return GoogleCalendarToken(
            id=db_token.id,
            access_token=db_token.access_token,
            refresh_token=db_token.refresh_token,
            client_id=db_token.client_id,
            client_secret=db_token.client_secret,
            token_expiry=db_token.token_expiry,
            created_at=db_token.created_at,
            updated_at=db_token.updated_at
        )
    
    def find_by_id(self, token_id: int) -> Optional[GoogleCalendarToken]:
        db_token = self.db.query(GoogleCalendarTokenModel).filter(GoogleCalendarTokenModel.id == token_id).first()
        return db_token.to_entity() if db_token else None
    
    def find_by_client_id(self, client_id: str) -> Optional[GoogleCalendarToken]:
        db_token = self.db.query(GoogleCalendarTokenModel).filter(GoogleCalendarTokenModel.client_id == client_id).first()
        return db_token.to_entity() if db_token else None
    
    def find_all(self) -> List[GoogleCalendarToken]:
        db_tokens = self.db.query(GoogleCalendarTokenModel).all()
        return [token.to_entity() for token in db_tokens]
    
    def update(self, token: GoogleCalendarToken) -> GoogleCalendarToken:
        db_token = self.db.query(GoogleCalendarTokenModel).filter(GoogleCalendarTokenModel.id == token.id).first()
        if db_token:
            db_token.access_token = token.access_token
            db_token.refresh_token = token.refresh_token
            db_token.client_id = token.client_id
            db_token.client_secret = token.client_secret
            db_token.token_expiry = token.token_expiry
            db_token.updated_at = token.updated_at
            self.db.commit()
            return db_token.to_entity()
        raise ValueError(f"Token with id {token.id} not found")
    
    def delete(self, token_id: int) -> bool:
        db_token = self.db.query(GoogleCalendarTokenModel).filter(GoogleCalendarTokenModel.id == token_id).first()
        if db_token:
            self.db.delete(db_token)
            self.db.commit()
            return True
        return False
    
    def find_latest(self) -> Optional[GoogleCalendarToken]:
        db_token = self.db.query(GoogleCalendarTokenModel).order_by(GoogleCalendarTokenModel.created_at.desc()).first()
        return db_token.to_entity() if db_token else None