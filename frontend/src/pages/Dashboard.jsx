import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'

import { useAuth } from '../context/AuthContext'
import { dashboardService } from '../services/api'

export default function Dashboard() {
  const { usuario } = useAuth()

  const {
    data: metricas,
    isLoading,
    error,
  } = useQuery({
    queryKey: ['dashboard', 'resumo'],
    queryFn: dashboardService.resumo,
  })

  if (isLoading) return <div className="loading">Carregando dashboard...</div>

  if (error) {
    return (
      <div className="page">
        <div className="alert alert-error">Falha ao carregar metricas: {error.message}</div>
      </div>
    )
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1 className="page-title">Dashboard</h1>
          <p style={{ color: '#666', marginTop: 4 }}>Bem-vindo de volta, {usuario?.nome}.</p>
        </div>
      </div>

      <div className="metric-grid">
        <MetricaCard titulo="Total de Produtos" valor={metricas.total_produtos} icone="P" cor="#e8a000" />
        <MetricaCard titulo="Produtos Ativos" valor={metricas.produtos_ativos} icone="A" cor="#17a2b8" />
        <MetricaCard titulo="Categorias" valor={metricas.total_categorias} icone="C" cor="#28a745" />
        <MetricaCard titulo="Estoque Total" valor={metricas.estoque_total} icone="E" cor="#6c63ff" />
      </div>

      <div className="card" style={{ marginBottom: 24 }}>
        <h2 style={{ marginBottom: 10, fontSize: 18 }}>Valor estimado em estoque</h2>
        <p style={{ fontSize: 30, fontWeight: 700, color: '#1a1a2e' }}>
          {formatarMoeda(metricas.valor_total_estoque)}
        </p>
      </div>

      <div className="card">
        <h2 style={{ marginBottom: 16, fontSize: 18 }}>Acesso Rapido</h2>
        <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}>
          <Link to="/produtos" className="btn btn-primary">Gerenciar Produtos</Link>
          <Link to="/categorias" className="btn btn-secondary">Gerenciar Categorias</Link>
        </div>
      </div>
    </div>
  )
}

function MetricaCard({ titulo, valor, icone, cor }) {
  return (
    <div className="card" style={{ borderTop: `4px solid ${cor}` }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
        <span style={{ fontSize: 32 }}>{icone}</span>
        <div>
          <p style={{ color: '#777', fontSize: 13 }}>{titulo}</p>
          <p style={{ fontSize: 30, fontWeight: 700, color: cor }}>{valor}</p>
        </div>
      </div>
    </div>
  )
}

function formatarMoeda(valor) {
  return new Intl.NumberFormat('pt-BR', {
    style: 'currency',
    currency: 'BRL',
  }).format(valor || 0)
}
