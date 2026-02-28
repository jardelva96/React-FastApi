from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import Categoria, Produto
from app.schemas import DashboardStatsResponse


class DashboardService:
    def resumo(self, db: Session) -> DashboardStatsResponse:
        total_produtos = db.query(func.count(Produto.id)).scalar() or 0
        produtos_ativos = (
            db.query(func.count(Produto.id)).filter(Produto.ativo.is_(True)).scalar() or 0
        )
        total_categorias = db.query(func.count(Categoria.id)).scalar() or 0

        estoque_total = (
            db.query(func.coalesce(func.sum(Produto.estoque), 0))
            .filter(Produto.ativo.is_(True))
            .scalar()
            or 0
        )

        valor_total_estoque = (
            db.query(func.coalesce(func.sum(Produto.estoque * Produto.preco), 0.0))
            .filter(Produto.ativo.is_(True))
            .scalar()
            or 0.0
        )

        return DashboardStatsResponse(
            total_produtos=int(total_produtos),
            produtos_ativos=int(produtos_ativos),
            total_categorias=int(total_categorias),
            estoque_total=int(estoque_total),
            valor_total_estoque=float(valor_total_estoque),
        )


dashboard_service = DashboardService()
