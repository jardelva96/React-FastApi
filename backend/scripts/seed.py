# ============================================================
# SEED — Popula o banco com dados iniciais
# ============================================================
# Roda uma vez para criar dados de exemplo.
# Execute: python scripts/seed.py
# ============================================================

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal, engine, Base
from app.models.models import Usuario, Categoria, Produto
from app.services.auth_service import hash_senha


def criar_tabelas():
    """Cria todas as tabelas — só para desenvolvimento"""
    print("Criando tabelas...")
    Base.metadata.create_all(bind=engine)
    print("Tabelas criadas!")


def seed():
    db = SessionLocal()
    try:
        # Verifica se já tem dados
        if db.query(Usuario).count() > 0:
            print("Banco já tem dados. Pulando seed.")
            return

        print("Populando banco com dados iniciais...")

        # ---- USUÁRIOS ----
        admin = Usuario(
            nome="Administrador",
            email="admin@local.test",
            senha_hash=hash_senha("admin123"),
            role="admin",
        )
        user = Usuario(
            nome="Usuário Padrão",
            email="user@local.test",
            senha_hash=hash_senha("user123"),
            role="user",
        )
        db.add_all([admin, user])
        db.commit()
        print("Usuários criados:")
        print("  admin@local.test / admin123 (admin)")
        print("  user@local.test / user123 (user)")

        # ---- CATEGORIAS ----
        categorias = [
            Categoria(nome="Cervejas", descricao="Cervejas e chopes"),
            Categoria(nome="Refrigerantes", descricao="Refrigerantes e sucos"),
            Categoria(nome="Energéticos", descricao="Bebidas energéticas"),
            Categoria(nome="Águas", descricao="Águas minerais e com gás"),
        ]
        db.add_all(categorias)
        db.commit()
        print(f"{len(categorias)} categorias criadas")

        # ---- PRODUTOS ----
        cerveja = db.query(Categoria).filter_by(nome="Cervejas").first()
        refri = db.query(Categoria).filter_by(nome="Refrigerantes").first()
        energetico = db.query(Categoria).filter_by(nome="Energéticos").first()

        produtos = [
            Produto(nome="Brahma 350ml", preco=4.50, estoque=500, categoria_id=cerveja.id),
            Produto(nome="Skol 350ml", preco=4.20, estoque=400, categoria_id=cerveja.id),
            Produto(nome="Budweiser 350ml", preco=6.00, estoque=300, categoria_id=cerveja.id),
            Produto(nome="Bohemia 600ml", preco=9.90, estoque=200, categoria_id=cerveja.id),
            Produto(nome="Guaraná Antarctica 2L", preco=8.50, estoque=350, categoria_id=refri.id),
            Produto(nome="Coca-Cola 2L", preco=9.00, estoque=300, categoria_id=refri.id),
            Produto(nome="Monster Energy 473ml", preco=12.00, estoque=150, categoria_id=energetico.id),
        ]
        db.add_all(produtos)
        db.commit()
        print(f"{len(produtos)} produtos criados")

        print("\nSeed concluído! Banco populado com sucesso.")

    except Exception as e:
        db.rollback()
        print(f"Erro no seed: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    criar_tabelas()
    seed()
