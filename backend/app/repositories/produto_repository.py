# ============================================================
# REPOSITORY DE PRODUTO
# ============================================================
# O repository é responsável APENAS pelo acesso ao banco.
# Não tem regra de negócio — só queries.
# Equivalente ao JpaRepository do Spring Data.
#
# Por que separar do Service?
# - Service tem regras de negócio (validar, calcular, notificar)
# - Repository tem acesso a dados (buscar, criar, atualizar, deletar)
# - Facilita trocar o banco sem mudar a regra de negócio
# - Facilita testes (você pode mockar o repository)
# ============================================================

from typing import Optional, List
from sqlalchemy.orm import Session, joinedload
from app.models import Produto
from app.schemas import ProdutoCreate, ProdutoUpdate


class ProdutoRepository:

    def buscar_por_id(self, db: Session, produto_id: int) -> Optional[Produto]:
        """
        Busca produto pelo ID.
        joinedload carrega a categoria junto — evita o problema N+1.

        Sem joinedload: 1 query para produto + 1 query para categoria = N+1
        Com joinedload: 1 query com JOIN já traz tudo
        """
        return (
            db.query(Produto)
            .options(joinedload(Produto.categoria))  # JOIN com categorias
            .filter(Produto.id == produto_id)
            .first()  # retorna o primeiro ou None
        )

    def listar(
        self,
        db: Session,
        pagina: int = 1,
        limite: int = 20,
        categoria_id: Optional[int] = None,
        ativo: Optional[bool] = True,
        busca: Optional[str] = None,
    ) -> tuple[List[Produto], int]:
        """
        Lista produtos com paginação e filtros.
        Retorna uma tupla: (lista de produtos, total de registros)

        Paginação funciona assim:
        - Página 1, limite 20: registros 1-20
        - Página 2, limite 20: registros 21-40
        - offset = (pagina - 1) * limite
        """
        # Começa a query base
        query = db.query(Produto).options(joinedload(Produto.categoria))

        # Aplica filtros condicionalmente
        if ativo is not None:
            query = query.filter(Produto.ativo == ativo)

        if categoria_id:
            query = query.filter(Produto.categoria_id == categoria_id)

        if busca:
            # ilike = LIKE case-insensitive
            # %busca% = contém o texto em qualquer posição
            query = query.filter(Produto.nome.ilike(f"%{busca}%"))

        # Conta o total ANTES de paginar
        total = query.count()

        # Aplica paginação
        offset = (pagina - 1) * limite
        produtos = query.offset(offset).limit(limite).all()

        return produtos, total

    def criar(self, db: Session, dados: ProdutoCreate) -> Produto:
        """
        Cria um novo produto no banco.
        model_dump() converte o schema Pydantic em dicionário.
        """
        produto = Produto(**dados.model_dump())
        db.add(produto)
        db.commit()
        db.refresh(produto)  # atualiza o objeto com dados do banco (ex: id gerado)
        return produto

    def atualizar(self, db: Session, produto: Produto, dados: ProdutoUpdate) -> Produto:
        """
        Atualiza apenas os campos enviados (PATCH).
        exclude_unset=True = ignora campos que não foram enviados na requisição
        """
        dados_dict = dados.model_dump(exclude_unset=True)
        for campo, valor in dados_dict.items():
            setattr(produto, campo, valor)  # atualiza cada campo
        db.commit()
        db.refresh(produto)
        return produto

    def deletar(self, db: Session, produto: Produto) -> None:
        """
        Deleta o produto do banco.
        Soft delete seria melhor em produção (apenas marca como inativo).
        """
        db.delete(produto)
        db.commit()

    def existe_por_nome(self, db: Session, nome: str, excluir_id: Optional[int] = None) -> bool:
        """
        Verifica se já existe produto com esse nome.
        excluir_id: ignora o próprio produto na verificação (usado na atualização)
        """
        query = db.query(Produto).filter(Produto.nome == nome)
        if excluir_id:
            query = query.filter(Produto.id != excluir_id)
        return query.first() is not None


# Instância única — importada pelo service
# Equivalente ao @Repository do Spring
produto_repository = ProdutoRepository()
