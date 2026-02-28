from typing import Optional
from sqlalchemy.orm import Session
from app.models import Usuario


class UsuarioRepository:

    def buscar_por_id(self, db: Session, usuario_id: int) -> Optional[Usuario]:
        return db.query(Usuario).filter(Usuario.id == usuario_id).first()

    def buscar_por_email(self, db: Session, email: str) -> Optional[Usuario]:
        """Busca usuário pelo email — usado no login"""
        return db.query(Usuario).filter(Usuario.email == email).first()

    def criar(self, db: Session, nome: str, email: str, senha_hash: str) -> Usuario:
        usuario = Usuario(nome=nome, email=email, senha_hash=senha_hash)
        db.add(usuario)
        db.commit()
        db.refresh(usuario)
        return usuario

    def existe_por_email(self, db: Session, email: str) -> bool:
        return db.query(Usuario).filter(Usuario.email == email).first() is not None


usuario_repository = UsuarioRepository()
