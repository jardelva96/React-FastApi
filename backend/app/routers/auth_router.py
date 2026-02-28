# ============================================================
# ROUTER DE AUTENTICAÇÃO
# ============================================================
# O router recebe as requisições HTTP e chama o service.
# Não tem regra de negócio — só delega para o service.
# Equivalente ao @RestController do Spring Boot.
# ============================================================

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import LoginRequest, TokenResponse, UsuarioCreate, UsuarioResponse
from app.services import usuario_service, obter_usuario_atual
from app.models import Usuario

# Cria o router — equivalente ao @RequestMapping do Spring
router = APIRouter()


@router.post(
    "/cadastro",
    response_model=UsuarioResponse,  # DTO de saída — o que será retornado
    status_code=201,                  # 201 Created para criação
    summary="Cadastrar novo usuário",
)
def cadastrar(
    dados: UsuarioCreate,            # DTO de entrada — validado pelo Pydantic
    db: Session = Depends(get_db)    # sessão do banco injetada pelo FastAPI
):
    """
    Cadastra um novo usuário.

    - Valida email único
    - Criptografa a senha com bcrypt
    - Retorna o usuário criado (sem a senha)
    """
    return usuario_service.cadastrar(db, dados)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login — obtém token JWT",
)
def login(
    dados: LoginRequest,
    db: Session = Depends(get_db)
):
    """
    Autentica o usuário e retorna um token JWT.

    O token deve ser enviado nas próximas requisições:
    Header: Authorization: Bearer <token>
    """
    return usuario_service.login(db, dados.email, dados.senha)


@router.get(
    "/me",
    response_model=UsuarioResponse,
    summary="Retorna o usuário logado",
)
def meu_perfil(
    # Depends(obter_usuario_atual) = endpoint protegido
    # FastAPI valida o token automaticamente antes de entrar aqui
    usuario: Usuario = Depends(obter_usuario_atual)
):
    """
    Retorna os dados do usuário autenticado.
    Requer token JWT válido no header.
    """
    return usuario
