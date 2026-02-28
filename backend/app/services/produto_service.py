# ============================================================
# SERVICE DE PRODUTO
# ============================================================

import math

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import Produto
from app.repositories import categoria_repository, produto_repository
from app.schemas import ProdutoCreate, ProdutoUpdate


class ProdutoService:

    def listar(
        self,
        db: Session,
        pagina: int = 1,
        limite: int = 20,
        categoria_id=None,
        busca=None,
    ) -> dict:
        produtos, total = produto_repository.listar(
            db,
            pagina=pagina,
            limite=limite,
            categoria_id=categoria_id,
            busca=busca,
        )

        total_paginas = math.ceil(total / limite) if total > 0 else 1

        return {
            "items": produtos,
            "total": total,
            "pagina": pagina,
            "limite": limite,
            "paginas": total_paginas,
        }

    def buscar_por_id(self, db: Session, produto_id: int) -> Produto:
        produto = produto_repository.buscar_por_id(db, produto_id)
        if not produto:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Produto {produto_id} nao encontrado",
            )
        return produto

    def criar(self, db: Session, dados: ProdutoCreate) -> Produto:
        if produto_repository.existe_por_nome(db, dados.nome):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Ja existe um produto com o nome '{dados.nome}'",
            )

        self._validar_categoria(db, dados.categoria_id)

        return produto_repository.criar(db, dados)

    def atualizar(self, db: Session, produto_id: int, dados: ProdutoUpdate) -> Produto:
        produto = self.buscar_por_id(db, produto_id)

        if dados.nome and produto_repository.existe_por_nome(db, dados.nome, excluir_id=produto_id):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Ja existe um produto com o nome '{dados.nome}'",
            )

        if "categoria_id" in dados.model_dump(exclude_unset=True):
            self._validar_categoria(db, dados.categoria_id)

        return produto_repository.atualizar(db, produto, dados)

    def deletar(self, db: Session, produto_id: int) -> None:
        produto = self.buscar_por_id(db, produto_id)
        produto_repository.deletar(db, produto)

    def _validar_categoria(self, db: Session, categoria_id: int | None) -> None:
        if categoria_id is None:
            return

        categoria = categoria_repository.buscar_por_id(db, categoria_id)
        if not categoria or not categoria.ativo:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Categoria invalida ou inativa",
            )


produto_service = ProdutoService()
