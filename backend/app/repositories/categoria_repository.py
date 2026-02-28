from typing import Optional, List

from sqlalchemy.orm import Session

from app.models import Categoria
from app.schemas import CategoriaCreate, CategoriaUpdate


class CategoriaRepository:

    def buscar_por_id(self, db: Session, categoria_id: int) -> Optional[Categoria]:
        return db.query(Categoria).filter(Categoria.id == categoria_id).first()

    def buscar_por_nome(self, db: Session, nome: str) -> Optional[Categoria]:
        return db.query(Categoria).filter(Categoria.nome == nome).first()

    def listar(self, db: Session, ativo: Optional[bool] = True) -> List[Categoria]:
        query = db.query(Categoria)
        if ativo is not None:
            query = query.filter(Categoria.ativo == ativo)
        return query.order_by(Categoria.nome).all()

    def criar(self, db: Session, dados: CategoriaCreate) -> Categoria:
        categoria = Categoria(**dados.model_dump())
        db.add(categoria)
        db.commit()
        db.refresh(categoria)
        return categoria

    def atualizar(self, db: Session, categoria: Categoria, dados: CategoriaUpdate) -> Categoria:
        dados_dict = dados.model_dump(exclude_unset=True)
        for campo, valor in dados_dict.items():
            setattr(categoria, campo, valor)
        db.commit()
        db.refresh(categoria)
        return categoria

    def inativar(self, db: Session, categoria: Categoria) -> Categoria:
        categoria.ativo = False
        db.commit()
        db.refresh(categoria)
        return categoria


categoria_repository = CategoriaRepository()
