# ============================================================
# SERVIÇO DE AUTENTICAÇÃO
# ============================================================
# Responsável por:
# 1. Criptografar e verificar senhas (passlib + bcrypt)
# 2. Gerar e validar tokens JWT (python-jose)
# 3. Dependency Injection para proteger endpoints
# ============================================================

from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import Usuario


# ============================================================
# CONFIGURAÇÃO DO BCRYPT
# ============================================================
# CryptContext define qual algoritmo usar para hash de senha
# bcrypt é o padrão atual — intencionalmente lento para dificultar ataques
# "deprecated=auto" atualiza automaticamente hashes antigos
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ============================================================
# CONFIGURAÇÃO DO OAUTH2
# ============================================================
# OAuth2PasswordBearer diz ao FastAPI onde buscar o token
# tokenUrl = endpoint de login
# Quando um endpoint usa Depends(oauth2_scheme), o FastAPI
# automaticamente pega o token do header Authorization: Bearer <token>
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


# ============================================================
# FUNÇÕES DE SENHA
# ============================================================

def hash_senha(senha: str) -> str:
    """
    Transforma a senha em hash bcrypt.
    Chamado no cadastro do usuário.

    Exemplo:
    "minhasenha123" → "$2b$12$xK9Lm3pQr8vN2wZ1..."
    """
    return pwd_context.hash(senha)


def verificar_senha(senha_digitada: str, hash_do_banco: str) -> bool:
    """
    Compara a senha digitada com o hash salvo no banco.
    Chamado no login.

    O bcrypt recalcula o hash da senha digitada e compara.
    Nunca reverte o hash — só compara.

    Retorna True se a senha estiver correta, False caso contrário.
    """
    return pwd_context.verify(senha_digitada, hash_do_banco)


# ============================================================
# FUNÇÕES DE TOKEN JWT
# ============================================================

def gerar_token(usuario_id: int, email: str) -> str:
    """
    Gera um token JWT com os dados do usuário.
    Chamado após login bem sucedido.

    O token contém:
    - sub: identificador do usuário (subject)
    - email: email do usuário
    - exp: quando o token expira
    """
    # Dados que ficam dentro do token
    # Esses dados são VISÍVEIS — não coloque dados sensíveis aqui
    payload = {
        "sub": str(usuario_id),      # quem é o dono do token
        "email": email,
        "exp": datetime.utcnow() + timedelta(
            minutes=settings.access_token_expire_minutes
        ),
    }

    # jwt.encode assina o payload com a SECRET_KEY
    # Qualquer alteração no token torna a assinatura inválida
    token = jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)
    return token


def validar_token(token: str) -> dict:
    """
    Valida o token JWT e retorna o payload.
    Levanta HTTPException 401 se o token for inválido ou expirado.
    """
    try:
        # jwt.decode verifica a assinatura e a expiração
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm]
        )
        return payload
    except JWTError:
        # Token inválido, expirado ou adulterado
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido ou expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )


# ============================================================
# DEPENDENCY INJECTION — Proteger Endpoints
# ============================================================

def obter_usuario_atual(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> Usuario:
    """
    Dependency que protege endpoints autenticados.

    Como funciona:
    1. FastAPI pega o token do header Authorization: Bearer <token>
    2. Valida o token
    3. Busca o usuário no banco
    4. Retorna o usuário para o endpoint

    Uso no endpoint:
    @router.get("/meu-perfil")
    def meu_perfil(usuario = Depends(obter_usuario_atual)):
        return usuario
    """
    # Valida o token — levanta 401 se inválido
    payload = validar_token(token)

    # Pega o id do usuário do token
    usuario_id = payload.get("sub")
    if not usuario_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido"
        )

    # Busca o usuário no banco
    usuario = db.query(Usuario).filter(Usuario.id == int(usuario_id)).first()
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário não encontrado"
        )

    # Verifica se o usuário está ativo
    if not usuario.ativo:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuário inativo"
        )

    return usuario


def obter_admin(usuario: Usuario = Depends(obter_usuario_atual)) -> Usuario:
    """
    Dependency que exige que o usuário seja admin.
    Uso: endpoints que só admin pode acessar.

    Uso no endpoint:
    @router.delete("/usuarios/{id}")
    def deletar(admin = Depends(obter_admin)):
        ...
    """
    if usuario.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso permitido apenas para administradores"
        )
    return usuario
