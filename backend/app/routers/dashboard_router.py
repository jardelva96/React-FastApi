from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Usuario
from app.schemas import DashboardStatsResponse
from app.services import dashboard_service, obter_usuario_atual

router = APIRouter()


@router.get("/dashboard", response_model=DashboardStatsResponse, summary="Resumo do dashboard")
def dashboard_stats(
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_atual),
):
    return dashboard_service.resumo(db)
