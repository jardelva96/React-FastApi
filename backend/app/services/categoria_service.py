from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import Categoria
from app.repositories import categoria_repository
from app.schemas import CategoriaCreate, CategoriaUpdate


class CategoriaService:

    def listar(self, db: Session):
        return categoria_repository.listar(db)

    def buscar_por_id(self, db: Session, categoria_id: int) -> Categoria:
        categoria = categoria_repository.buscar_por_id(db, categoria_id)
        if not categoria:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Categoria {categoria_id} nao encontrada",
            )
        return categoria

    def criar(self, db: Session, dados: CategoriaCreate) -> Categoria:
        if categoria_repository.buscar_por_nome(db, dados.nome):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Ja existe uma categoria com o nome '{dados.nome}'",
            )
        return categoria_repository.criar(db, dados)

    def atualizar(self, db: Session, categoria_id: int, dados: CategoriaUpdate) -> Categoria:
        categoria = self.buscar_por_id(db, categoria_id)

        if dados.nome:
            existente = categoria_repository.buscar_por_nome(db, dados.nome)
            if existente and existente.id != categoria.id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Ja existe uma categoria com o nome '{dados.nome}'",
                )

        return categoria_repository.atualizar(db, categoria, dados)

    def deletar(self, db: Session, categoria_id: int) -> Categoria:
        categoria = self.buscar_por_id(db, categoria_id)
        return categoria_repository.inativar(db, categoria)


categoria_service = CategoriaService()
