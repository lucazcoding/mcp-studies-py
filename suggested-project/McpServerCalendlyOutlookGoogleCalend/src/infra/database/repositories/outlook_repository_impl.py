from typing import Optional, List
from sqlalchemy.orm import Session
from domain.entities.outlook_token import OutlookToken
from domain.repositories.outlook_repository import OutlookRepository
from ..models.outlook_token_model import OutlookTokenModel


class OutlookRepositoryImpl(OutlookRepository):
    
    def __init__(self, db: Session):
        self.db = db
    
    def save(self, token: OutlookToken) -> OutlookToken:
        db_token = OutlookTokenModel.from_entity(token)
        self.db.add(db_token)
        self.db.commit()
        # Return the entity with the database-generated ID
        return OutlookToken(
            id=db_token.id,
            access_token=db_token.access_token,
            refresh_token=db_token.refresh_token,
            client_id=db_token.client_id,
            client_secret=db_token.client_secret,
            tenant_id=db_token.tenant_id,
            created_at=db_token.created_at,
            updated_at=db_token.updated_at
        )
    
    def find_by_id(self, token_id: int) -> Optional[OutlookToken]:
        db_token = self.db.query(OutlookTokenModel).filter(OutlookTokenModel.id == token_id).first()
        return db_token.to_entity() if db_token else None
    
    def find_by_client_id(self, client_id: str) -> Optional[OutlookToken]:
        db_token = self.db.query(OutlookTokenModel).filter(OutlookTokenModel.client_id == client_id).first()
        return db_token.to_entity() if db_token else None
    
    def find_by_tenant_id(self, tenant_id: str) -> Optional[OutlookToken]:
        db_token = self.db.query(OutlookTokenModel).filter(OutlookTokenModel.tenant_id == tenant_id).first()
        return db_token.to_entity() if db_token else None
    
    def find_all(self) -> List[OutlookToken]:
        db_tokens = self.db.query(OutlookTokenModel).all()
        return [token.to_entity() for token in db_tokens]
    
    def update(self, token: OutlookToken) -> OutlookToken:
        db_token = self.db.query(OutlookTokenModel).filter(OutlookTokenModel.id == token.id).first()
        if db_token:
            db_token.access_token = token.access_token
            db_token.refresh_token = token.refresh_token
            db_token.client_id = token.client_id
            db_token.client_secret = token.client_secret
            db_token.tenant_id = token.tenant_id
            db_token.updated_at = token.updated_at
            self.db.commit()
            return db_token.to_entity()
        raise ValueError(f"Token with id {token.id} not found")
    
    def delete(self, token_id: int) -> bool:
        db_token = self.db.query(OutlookTokenModel).filter(OutlookTokenModel.id == token_id).first()
        if db_token:
            self.db.delete(db_token)
            self.db.commit()
            return True
        return False
    
    def find_latest(self) -> Optional[OutlookToken]:
        db_token = self.db.query(OutlookTokenModel).order_by(OutlookTokenModel.created_at.desc()).first()
        return db_token.to_entity() if db_token else None