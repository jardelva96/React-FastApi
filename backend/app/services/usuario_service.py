from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.repositories import usuario_repository
from app.schemas import UsuarioCreate, TokenResponse
from app.services.auth_service import hash_senha, verificar_senha, gerar_token


class UsuarioService:

    def cadastrar(self, db: Session, dados: UsuarioCreate):
        """Cadastra novo usuário com senha criptografada"""
        # Verifica se email já existe
        if usuario_repository.existe_por_email(db, dados.email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email já cadastrado"
            )

        # Criptografa a senha ANTES de salvar
        # Nunca salvamos a senha em texto puro
        senha_criptografada = hash_senha(dados.senha)

        return usuario_repository.criar(
            db,
            nome=dados.nome,
            email=dados.email,
            senha_hash=senha_criptografada  # salva o hash, não a senha
        )

    def login(self, db: Session, email: str, senha: str) -> TokenResponse:
        """
        Valida credenciais e retorna token JWT.

        Processo:
        1. Busca usuário pelo email
        2. Verifica se a senha bate com o hash do banco
        3. Gera e retorna o token JWT
        """
        # Busca o usuário
        usuario = usuario_repository.buscar_por_email(db, email)

        # Usamos a mesma mensagem de erro para email e senha inválidos
        # Isso evita que o atacante descubra se o email existe ou não
        if not usuario or not verificar_senha(senha, usuario.senha_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Email ou senha incorretos"
            )

        if not usuario.ativo:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Usuário inativo"
            )

        # Gera o token JWT com os dados do usuário
        token = gerar_token(usuario.id, usuario.email)

        return TokenResponse(access_token=token, token_type="bearer")


usuario_service = UsuarioService()
