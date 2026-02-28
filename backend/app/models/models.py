# ============================================================
# MODELS — Representação das tabelas do banco
# ============================================================
# Models são classes que representam tabelas no PostgreSQL.
# Equivalente ao @Entity do JPA / Domain no Java.
#
# Cada atributo da classe = uma coluna na tabela
# Herdar de Base = dizer ao SQLAlchemy que é uma tabela
# ============================================================

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


# ============================================================
# MODEL: Usuario
# ============================================================
# Representa a tabela "usuarios" no banco
class Usuario(Base):
    # Nome da tabela no banco
    __tablename__ = "usuarios"

    # Colunas da tabela
    # primary_key=True → chave primária
    # index=True → cria índice automático (buscas por id ficam rápidas)
    id = Column(Integer, primary_key=True, index=True)

    # nullable=False → NOT NULL no banco (campo obrigatório)
    nome = Column(String(100), nullable=False)

    # unique=True → UNIQUE no banco (não permite email repetido)
    email = Column(String(255), nullable=False, unique=True, index=True)

    # Guardamos o HASH da senha, nunca a senha em texto puro
    # Veja app/services/auth_service.py para entender como isso funciona
    senha_hash = Column(String(255), nullable=False)

    # Role = papel do usuário no sistema (admin ou user)
    role = Column(String(50), nullable=False, default="user")

    # default=True → valor padrão quando não informado
    ativo = Column(Boolean, default=True, nullable=False)

    # server_default=func.now() → o banco gera automaticamente
    # Equivalente ao @CreatedDate do Spring
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)
    atualizado_em = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relacionamento — um usuario tem muitos pedidos
    # back_populates = nome do relacionamento no outro lado
    # Equivalente ao @OneToMany do JPA
    pedidos = relationship("Pedido", back_populates="usuario")

    # Representação em string — útil para debug
    def __repr__(self):
        return f"<Usuario id={self.id} email={self.email}>"


# ============================================================
# MODEL: Categoria
# ============================================================
class Categoria(Base):
    __tablename__ = "categorias"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False, unique=True)
    descricao = Column(Text, nullable=True)
    ativo = Column(Boolean, default=True)
    criado_em = Column(DateTime, server_default=func.now())

    # Um categoria tem muitos produtos
    produtos = relationship("Produto", back_populates="categoria")

    def __repr__(self):
        return f"<Categoria id={self.id} nome={self.nome}>"


# ============================================================
# MODEL: Produto
# ============================================================
class Produto(Base):
    __tablename__ = "produtos"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(200), nullable=False, index=True)
    descricao = Column(Text, nullable=True)

    # Float para preço — em sistemas financeiros reais use Numeric(10,2)
    preco = Column(Float, nullable=False)

    # Estoque — default 0
    estoque = Column(Integer, nullable=False, default=0)

    ativo = Column(Boolean, default=True, nullable=False)
    criado_em = Column(DateTime, server_default=func.now())
    atualizado_em = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Chave estrangeira — referencia a tabela categorias
    # Equivalente ao @ManyToOne do JPA
    # nullable=True → produto pode existir sem categoria
    categoria_id = Column(Integer, ForeignKey("categorias.id"), nullable=True)

    # Relacionamento inverso — muitos produtos para uma categoria
    categoria = relationship("Categoria", back_populates="produtos")

    # Um produto aparece em muitos itens de pedido
    itens = relationship("ItemPedido", back_populates="produto")

    def __repr__(self):
        return f"<Produto id={self.id} nome={self.nome}>"


# ============================================================
# MODEL: Pedido
# ============================================================
class Pedido(Base):
    __tablename__ = "pedidos"

    id = Column(Integer, primary_key=True, index=True)

    # Status do pedido — pendente, pago, cancelado, entregue
    status = Column(String(50), nullable=False, default="pendente")

    # Total calculado — soma dos itens
    total = Column(Float, nullable=False, default=0.0)

    criado_em = Column(DateTime, server_default=func.now())
    atualizado_em = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Chave estrangeira para usuario
    # nullable=False → pedido PRECISA ter um usuario
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)

    # Relacionamentos
    usuario = relationship("Usuario", back_populates="pedidos")
    itens = relationship("ItemPedido", back_populates="pedido", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Pedido id={self.id} status={self.status} total={self.total}>"


# ============================================================
# MODEL: ItemPedido
# ============================================================
# Tabela intermediária entre Pedido e Produto
# Equivalente à tabela de relacionamento N:N no banco
class ItemPedido(Base):
    __tablename__ = "itens_pedido"

    id = Column(Integer, primary_key=True, index=True)

    # Quantidade do produto no pedido
    quantidade = Column(Integer, nullable=False)

    # Preço no momento da compra
    # Guardamos o preço histórico pois o preço do produto pode mudar
    preco_unitario = Column(Float, nullable=False)

    # Subtotal = quantidade * preco_unitario
    subtotal = Column(Float, nullable=False)

    # Chaves estrangeiras
    pedido_id = Column(Integer, ForeignKey("pedidos.id"), nullable=False)
    produto_id = Column(Integer, ForeignKey("produtos.id"), nullable=False)

    # Relacionamentos
    pedido = relationship("Pedido", back_populates="itens")
    produto = relationship("Produto", back_populates="itens")

    def __repr__(self):
        return f"<ItemPedido pedido={self.pedido_id} produto={self.produto_id}>"
