# ============================================================
# SCHEMAS (DTOs) — Validação e Serialização de Dados
# ============================================================
# Schemas são os DTOs do FastAPI.
# Equivalente aos DTOs / Records do Java.
#
# DIFERENÇA ENTRE MODEL E SCHEMA:
# Model (SQLAlchemy) = representa a TABELA no banco
# Schema (Pydantic)  = representa os DADOS que entram e saem da API
#
# Por que separar?
# O banco tem colunas que não devem ser expostas (ex: senha_hash)
# A API aceita dados diferentes do que está no banco (ex: senha ≠ senha_hash)
# ============================================================

from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, List
from datetime import datetime


# ============================================================
# SCHEMAS DE AUTENTICAÇÃO
# ============================================================

class LoginRequest(BaseModel):
    """DTO de ENTRADA para o login — o que o cliente manda"""
    email: EmailStr                    # valida formato de email automaticamente
    senha: str = Field(min_length=6)  # mínimo 6 caracteres


class TokenResponse(BaseModel):
    """DTO de SAÍDA do login — o que a API retorna"""
    access_token: str    # o token JWT
    token_type: str      # sempre "bearer"


# ============================================================
# SCHEMAS DE USUÁRIO
# ============================================================

class UsuarioCreate(BaseModel):
    """DTO de ENTRADA para criar usuário"""
    nome: str = Field(min_length=3, max_length=100)
    email: EmailStr
    senha: str = Field(min_length=6, max_length=100)

    # Validator customizado — roda antes de salvar
    @field_validator("nome")
    @classmethod
    def nome_nao_pode_ser_vazio(cls, v):
        if not v.strip():
            raise ValueError("Nome não pode ser vazio")
        return v.strip()  # remove espaços das bordas


class UsuarioResponse(BaseModel):
    """DTO de SAÍDA do usuário — o que a API retorna
    OBSERVE: senha_hash NÃO está aqui — nunca retornamos a senha"""
    id: int
    nome: str
    email: str
    role: str
    ativo: bool
    criado_em: datetime

    # Permite converter objeto SQLAlchemy direto para o schema
    # Sem isso, o Pydantic não sabe ler atributos de objetos ORM
    model_config = {"from_attributes": True}


# ============================================================
# SCHEMAS DE CATEGORIA
# ============================================================

class CategoriaCreate(BaseModel):
    """DTO de ENTRADA para criar categoria"""
    nome: str = Field(min_length=2, max_length=100)
    descricao: Optional[str] = Field(None, max_length=500)


class CategoriaUpdate(BaseModel):
    """DTO de ENTRADA para atualizar categoria — todos opcionais
    Partial update = PATCH — só atualiza o que foi enviado"""
    nome: Optional[str] = Field(None, min_length=2, max_length=100)
    descricao: Optional[str] = None
    ativo: Optional[bool] = None


class CategoriaResponse(BaseModel):
    """DTO de SAÍDA da categoria"""
    id: int
    nome: str
    descricao: Optional[str]
    ativo: bool
    criado_em: datetime

    model_config = {"from_attributes": True}


# ============================================================
# SCHEMAS DE PRODUTO
# ============================================================

class ProdutoCreate(BaseModel):
    """DTO de ENTRADA para criar produto"""
    nome: str = Field(min_length=3, max_length=200)
    descricao: Optional[str] = Field(None, max_length=1000)

    # gt=0 = greater than 0 — preço precisa ser positivo
    preco: float = Field(gt=0, description="Preço em R$")

    # ge=0 = greater or equal 0 — estoque pode ser 0
    estoque: int = Field(ge=0, default=0)

    # Categoria é opcional — produto pode não ter categoria
    categoria_id: Optional[int] = None


class ProdutoUpdate(BaseModel):
    """DTO de ENTRADA para atualizar produto — todos opcionais"""
    nome: Optional[str] = Field(None, min_length=3, max_length=200)
    descricao: Optional[str] = None
    preco: Optional[float] = Field(None, gt=0)
    estoque: Optional[int] = Field(None, ge=0)
    ativo: Optional[bool] = None
    categoria_id: Optional[int] = None


class ProdutoResponse(BaseModel):
    """DTO de SAÍDA do produto"""
    id: int
    nome: str
    descricao: Optional[str]
    preco: float
    estoque: int
    ativo: bool
    criado_em: datetime
    categoria_id: Optional[int]

    # Retorna o nome da categoria junto — evita N+1 no frontend
    categoria: Optional[CategoriaResponse] = None

    model_config = {"from_attributes": True}


# ============================================================
# SCHEMAS DE PEDIDO
# ============================================================

class ItemPedidoCreate(BaseModel):
    """DTO de ENTRADA para adicionar item ao pedido"""
    produto_id: int
    quantidade: int = Field(gt=0)  # quantidade precisa ser maior que 0


class PedidoCreate(BaseModel):
    """DTO de ENTRADA para criar pedido"""
    itens: List[ItemPedidoCreate]  # lista de itens do pedido


class ItemPedidoResponse(BaseModel):
    """DTO de SAÍDA do item do pedido"""
    id: int
    produto_id: int
    quantidade: int
    preco_unitario: float
    subtotal: float
    produto: Optional[ProdutoResponse] = None

    model_config = {"from_attributes": True}


class PedidoResponse(BaseModel):
    """DTO de SAÍDA do pedido"""
    id: int
    status: str
    total: float
    criado_em: datetime
    usuario_id: int
    itens: List[ItemPedidoResponse] = []

    model_config = {"from_attributes": True}


# ============================================================
# SCHEMAS GENÉRICOS
# ============================================================

class MensagemResponse(BaseModel):
    """Resposta simples com mensagem — usada em DELETE e operações sem retorno"""
    mensagem: str


class PaginacaoResponse(BaseModel):
    """Wrapper de paginação — encapsula qualquer lista com metadados"""
    total: int          # total de registros no banco
    pagina: int         # página atual
    limite: int         # registros por página
    paginas: int        # total de páginas


class DashboardStatsResponse(BaseModel):
    """Resumo de indicadores para dashboard"""
    total_produtos: int
    produtos_ativos: int
    total_categorias: int
    estoque_total: int
    valor_total_estoque: float
