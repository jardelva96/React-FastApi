# ============================================================
# ROUTER DE PRODUTO
# ============================================================

from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import ProdutoCreate, ProdutoUpdate, ProdutoResponse, MensagemResponse
from app.services import produto_service, obter_admin
from app.models import Usuario

router = APIRouter()


@router.get(
    "/",
    summary="Listar produtos com paginacao e filtros",
)
def listar_produtos(
    pagina: int = Query(1, ge=1, description="Numero da pagina"),
    limite: int = Query(20, ge=1, le=100, description="Registros por pagina"),
    categoria_id: Optional[int] = Query(None, description="Filtrar por categoria"),
    busca: Optional[str] = Query(None, description="Buscar por nome"),
    db: Session = Depends(get_db),
):
    return produto_service.listar(
        db, pagina=pagina, limite=limite,
        categoria_id=categoria_id, busca=busca
    )


@router.get(
    "/{produto_id}",
    response_model=ProdutoResponse,
    summary="Buscar produto por ID",
)
def buscar_produto(
    produto_id: int,
    db: Session = Depends(get_db),
):
    return produto_service.buscar_por_id(db, produto_id)


@router.post(
    "/",
    response_model=ProdutoResponse,
    status_code=201,
    summary="Criar produto",
)
def criar_produto(
    dados: ProdutoCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_admin),
):
    return produto_service.criar(db, dados)


@router.patch(
    "/{produto_id}",
    response_model=ProdutoResponse,
    summary="Atualizar produto parcialmente",
)
def atualizar_produto(
    produto_id: int,
    dados: ProdutoUpdate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_admin),
):
    return produto_service.atualizar(db, produto_id, dados)


@router.delete(
    "/{produto_id}",
    response_model=MensagemResponse,
    summary="Deletar produto",
)
def deletar_produto(
    produto_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_admin),
):
    produto_service.deletar(db, produto_id)
    return MensagemResponse(mensagem=f"Produto {produto_id} deletado com sucesso")
