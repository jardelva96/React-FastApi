from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.schemas import CategoriaCreate, CategoriaUpdate, CategoriaResponse, MensagemResponse
from app.services import categoria_service, obter_admin
from app.models import Usuario

router = APIRouter()


@router.get("/", response_model=List[CategoriaResponse], summary="Listar categorias")
def listar_categorias(db: Session = Depends(get_db)):
    return categoria_service.listar(db)


@router.get("/{categoria_id}", response_model=CategoriaResponse, summary="Buscar categoria")
def buscar_categoria(categoria_id: int, db: Session = Depends(get_db)):
    return categoria_service.buscar_por_id(db, categoria_id)


@router.post("/", response_model=CategoriaResponse, status_code=201, summary="Criar categoria")
def criar_categoria(
    dados: CategoriaCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_admin),
):
    return categoria_service.criar(db, dados)


@router.patch("/{categoria_id}", response_model=CategoriaResponse, summary="Atualizar categoria")
def atualizar_categoria(
    categoria_id: int,
    dados: CategoriaUpdate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_admin),
):
    return categoria_service.atualizar(db, categoria_id, dados)


@router.delete("/{categoria_id}", response_model=MensagemResponse, summary="Inativar categoria")
def deletar_categoria(
    categoria_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_admin),
):
    categoria_service.deletar(db, categoria_id)
    return MensagemResponse(mensagem=f"Categoria {categoria_id} inativada com sucesso")
