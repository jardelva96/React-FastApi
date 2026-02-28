# ============================================================
# TESTES DO ENDPOINT DE PRODUTOS
# ============================================================
# Pytest descobre automaticamente arquivos test_*.py
# Execute: pytest tests/ -v
# ============================================================

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db
from app.models.models import Usuario, Categoria, Produto
from app.services.auth_service import hash_senha, gerar_token

# ---- Banco de dados em memória para testes ----
# SQLite em memória — não precisa do PostgreSQL para testar
# Cada execução de teste começa com banco limpo
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine_test = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
SessionTeste = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)


@pytest.fixture(scope="function")
def db():
    """
    Fixture que cria um banco limpo para cada teste.
    yield = entrega o banco para o teste usar.
    Após o teste, apaga todas as tabelas.
    """
    Base.metadata.create_all(bind=engine_test)
    session = SessionTeste()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine_test)


@pytest.fixture(scope="function")
def client(db):
    """
    Fixture do TestClient — simula requisições HTTP sem servidor real.
    Substitui a conexão de banco pela de teste.
    """
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def usuario_e_token(db):
    """
    Fixture que cria um usuário e retorna o token JWT.
    Usado em testes que precisam de autenticação.
    """
    usuario = Usuario(
        nome="Teste",
        email="teste@teste.com",
        senha_hash=hash_senha("teste123"),
        role="admin"
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    token = gerar_token(usuario.id, usuario.email)
    return usuario, token


@pytest.fixture
def categoria(db):
    """Fixture que cria uma categoria de teste"""
    cat = Categoria(nome="Cervejas", descricao="Teste")
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


@pytest.fixture
def produto(db, categoria):
    """Fixture que cria um produto de teste"""
    prod = Produto(nome="Brahma", preco=4.50, estoque=100, categoria_id=categoria.id)
    db.add(prod)
    db.commit()
    db.refresh(prod)
    return prod


# ============================================================
# TESTES DE AUTENTICAÇÃO
# ============================================================

def test_cadastrar_usuario(client):
    """Testa cadastro de novo usuário"""
    response = client.post("/api/v1/auth/cadastro", json={
        "nome": "Jardel",
        "email": "jardel@teste.com",
        "senha": "senha123"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "jardel@teste.com"
    assert data["nome"] == "Jardel"
    # Garante que a senha NÃO voltou na resposta
    assert "senha" not in data
    assert "senha_hash" not in data


def test_cadastrar_email_duplicado(client, usuario_e_token):
    """Testa que não permite dois usuários com mesmo email"""
    usuario, _ = usuario_e_token
    response = client.post("/api/v1/auth/cadastro", json={
        "nome": "Outro",
        "email": usuario.email,  # mesmo email
        "senha": "senha123"
    })
    assert response.status_code == 409  # Conflict


def test_login_credenciais_corretas(client, usuario_e_token):
    """Testa login com credenciais corretas"""
    usuario, _ = usuario_e_token
    response = client.post("/api/v1/auth/login", json={
        "email": usuario.email,
        "senha": "teste123"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_senha_errada(client, usuario_e_token):
    """Testa que senha errada retorna 401"""
    usuario, _ = usuario_e_token
    response = client.post("/api/v1/auth/login", json={
        "email": usuario.email,
        "senha": "senhaerrada"
    })
    assert response.status_code == 401


# ============================================================
# TESTES DE PRODUTO
# ============================================================

def test_listar_produtos_publico(client, produto):
    """Endpoint de listagem é público — não precisa de token"""
    response = client.get("/api/v1/produtos/")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1


def test_buscar_produto_existente(client, produto):
    """Busca produto que existe"""
    response = client.get(f"/api/v1/produtos/{produto.id}")
    assert response.status_code == 200
    assert response.json()["nome"] == "Brahma"


def test_buscar_produto_nao_existente(client):
    """Busca produto que não existe — deve retornar 404"""
    response = client.get("/api/v1/produtos/99999")
    assert response.status_code == 404


def test_criar_produto_autenticado(client, usuario_e_token, categoria):
    """Criar produto requer autenticação"""
    _, token = usuario_e_token
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post("/api/v1/produtos/", json={
        "nome": "Skol 350ml",
        "preco": 4.20,
        "estoque": 100,
        "categoria_id": categoria.id
    }, headers=headers)

    assert response.status_code == 201
    data = response.json()
    assert data["nome"] == "Skol 350ml"
    assert data["preco"] == 4.20


def test_criar_produto_sem_autenticacao(client):
    """Criar produto SEM token deve retornar 401"""
    response = client.post("/api/v1/produtos/", json={
        "nome": "Teste",
        "preco": 5.00,
    })
    assert response.status_code == 401


def test_criar_produto_preco_invalido(client, usuario_e_token):
    """Preço negativo deve ser rejeitado pelo Pydantic — 422"""
    _, token = usuario_e_token
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post("/api/v1/produtos/", json={
        "nome": "Produto Inválido",
        "preco": -10.0,  # preço negativo — inválido
    }, headers=headers)

    assert response.status_code == 422  # Unprocessable Entity


def test_atualizar_produto(client, usuario_e_token, produto):
    """Atualiza parcialmente um produto"""
    _, token = usuario_e_token
    headers = {"Authorization": f"Bearer {token}"}

    response = client.patch(f"/api/v1/produtos/{produto.id}", json={
        "preco": 5.00  # só atualiza o preço
    }, headers=headers)

    assert response.status_code == 200
    assert response.json()["preco"] == 5.00
    assert response.json()["nome"] == "Brahma"  # nome não mudou


def test_deletar_produto(client, usuario_e_token, produto):
    """Deleta um produto"""
    _, token = usuario_e_token
    headers = {"Authorization": f"Bearer {token}"}

    response = client.delete(f"/api/v1/produtos/{produto.id}", headers=headers)
    assert response.status_code == 200

    # Verifica que o produto foi deletado
    response = client.get(f"/api/v1/produtos/{produto.id}")
    assert response.status_code == 404


def test_criar_produto_com_usuario_nao_admin(client, db, categoria):
    """Usuario role=user nao pode criar produto"""
    # cria usuario comum
    usuario = Usuario(
        nome="User comum",
        email="user@teste.com",
        senha_hash=hash_senha("user123"),
        role="user",
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)

    token = gerar_token(usuario.id, usuario.email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post("/api/v1/produtos/", json={
        "nome": "Produto Bloqueado",
        "preco": 10.0,
        "estoque": 10,
        "categoria_id": categoria.id
    }, headers=headers)

    assert response.status_code == 403


def test_dashboard_stats_autenticado(client, usuario_e_token, produto):
    """Dashboard stats deve retornar resumo quando autenticado"""
    _, token = usuario_e_token
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/stats/dashboard", headers=headers)
    assert response.status_code == 200

    data = response.json()
    assert "total_produtos" in data
    assert "total_categorias" in data
    assert "estoque_total" in data


def test_inativar_categoria(client, usuario_e_token, categoria):
    """DELETE de categoria deve inativar e remover da listagem ativa"""
    _, token = usuario_e_token
    headers = {"Authorization": f"Bearer {token}"}

    response = client.delete(f"/api/v1/categorias/{categoria.id}", headers=headers)
    assert response.status_code == 200

    lista = client.get("/api/v1/categorias/")
    assert lista.status_code == 200
    assert all(cat["id"] != categoria.id for cat in lista.json())


def test_criar_categoria_com_usuario_nao_admin(client, db):
    """Usuario comum nao pode criar categoria"""
    usuario = Usuario(
        nome="User comum",
        email="usercat@teste.com",
        senha_hash=hash_senha("user123"),
        role="user",
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)

    token = gerar_token(usuario.id, usuario.email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post("/api/v1/categorias/", json={
        "nome": "Restrita",
        "descricao": "Deve negar",
    }, headers=headers)

    assert response.status_code == 403
