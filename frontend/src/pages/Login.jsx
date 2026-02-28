// ============================================================
// PÁGINA: Login
// ============================================================
// Formulário de login que chama a API do FastAPI.
// Ao fazer login, salva o token e redireciona para o dashboard.
// ============================================================

import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function PaginaLogin() {
  const [form, setForm] = useState({ email: '', senha: '' })
  const [carregando, setCarregando] = useState(false)
  const [erro, setErro] = useState('')

  const { login } = useAuth()
  const navigate = useNavigate()

  function handleChange(e) {
    setForm(prev => ({ ...prev, [e.target.name]: e.target.value }))
  }

  async function handleSubmit(e) {
    e.preventDefault()
    setErro('')
    setCarregando(true)

    try {
      await login(form.email, form.senha)
      navigate('/')
    } catch (err) {
      setErro(err.message)
    } finally {
      setCarregando(false)
    }
  }

  return (
    <div style={{
      minHeight: '100vh',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      background: '#1a1a2e'
    }}>
      <div className="card" style={{ width: '100%', maxWidth: 420 }}>
        {/* Header */}
        <div style={{ textAlign: 'center', marginBottom: 28 }}>
          <div style={{ fontSize: 48, marginBottom: 8 }}>📦</div>
          <h1 style={{ color: '#1a1a2e', fontSize: 24 }}>Gestão de Produtos</h1>
          <p style={{ color: '#999', fontSize: 14, marginTop: 4 }}>
            Faça login para continuar
          </p>
        </div>

        {erro && <div className="alert alert-error">{erro}</div>}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>Email</label>
            <input
              type="email"
              name="email"
              value={form.email}
              onChange={handleChange}
              className="form-control"
              placeholder="seu@email.com"
              required
            />
          </div>

          <div className="form-group">
            <label>Senha</label>
            <input
              type="password"
              name="senha"
              value={form.senha}
              onChange={handleChange}
              className="form-control"
              placeholder="Sua senha"
              required
            />
          </div>

          <button
            type="submit"
            className="btn btn-primary"
            style={{ width: '100%', padding: '12px' }}
            disabled={carregando}
          >
            {carregando ? 'Entrando...' : 'Entrar'}
          </button>
        </form>

        <p style={{ textAlign: 'center', marginTop: 16, fontSize: 14, color: '#999' }}>
          Não tem conta?{' '}
          <Link to="/cadastro" style={{ color: '#e8a000' }}>Cadastre-se</Link>
        </p>

        <div style={{
          marginTop: 20, padding: 12,
          background: '#f8f9fa', borderRadius: 6,
          fontSize: 12, color: '#666'
        }}>
          <strong>Dados de teste (após rodar o seed):</strong><br />
          Admin: admin@local.test / admin123<br />
          User: user@local.test / user123
        </div>
      </div>
    </div>
  )
}
