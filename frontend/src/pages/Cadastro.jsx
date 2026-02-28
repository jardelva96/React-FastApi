import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { authService } from '../services/api'

export default function PaginaCadastro() {
  const [form, setForm] = useState({ nome: '', email: '', senha: '' })
  const [carregando, setCarregando] = useState(false)
  const [erro, setErro] = useState('')
  const navigate = useNavigate()

  function handleChange(e) {
    setForm(prev => ({ ...prev, [e.target.name]: e.target.value }))
  }

  async function handleSubmit(e) {
    e.preventDefault()
    setErro('')
    setCarregando(true)
    try {
      await authService.cadastrar(form.nome, form.email, form.senha)
      navigate('/login')
    } catch (err) {
      setErro(err.message)
    } finally {
      setCarregando(false)
    }
  }

  return (
    <div style={{
      minHeight: '100vh', display: 'flex',
      alignItems: 'center', justifyContent: 'center',
      background: '#1a1a2e'
    }}>
      <div className="card" style={{ width: '100%', maxWidth: 420 }}>
        <div style={{ textAlign: 'center', marginBottom: 28 }}>
          <div style={{ fontSize: 48, marginBottom: 8 }}>📦</div>
          <h1 style={{ fontSize: 24 }}>Criar Conta</h1>
        </div>

        {erro && <div className="alert alert-error">{erro}</div>}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>Nome</label>
            <input type="text" name="nome" value={form.nome}
              onChange={handleChange} className="form-control"
              placeholder="Seu nome completo" required />
          </div>
          <div className="form-group">
            <label>Email</label>
            <input type="email" name="email" value={form.email}
              onChange={handleChange} className="form-control"
              placeholder="seu@email.com" required />
          </div>
          <div className="form-group">
            <label>Senha</label>
            <input type="password" name="senha" value={form.senha}
              onChange={handleChange} className="form-control"
              placeholder="Mínimo 6 caracteres" required minLength={6} />
          </div>
          <button type="submit" className="btn btn-primary"
            style={{ width: '100%', padding: 12 }} disabled={carregando}>
            {carregando ? 'Cadastrando...' : 'Cadastrar'}
          </button>
        </form>

        <p style={{ textAlign: 'center', marginTop: 16, fontSize: 14, color: '#999' }}>
          Já tem conta?{' '}
          <Link to="/login" style={{ color: '#e8a000' }}>Entrar</Link>
        </p>
      </div>
    </div>
  )
}
