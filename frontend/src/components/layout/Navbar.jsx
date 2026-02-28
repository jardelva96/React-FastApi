// ============================================================
// COMPONENTE: Navbar
// ============================================================
// Barra de navegação superior presente em todas as páginas.
// Mostra links de navegação e opção de logout.
// ============================================================

import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'

export default function Navbar() {
  const { usuario, logout, estaLogado } = useAuth()
  const navigate = useNavigate()

  function handleLogout() {
    logout()
    navigate('/login')
  }

  return (
    <nav className="navbar">
      {/* Logo / Brand */}
      <Link to="/" className="navbar-brand">
        📦 Gestão de Produtos
      </Link>

      {/* Links de navegação — só aparece se estiver logado */}
      {estaLogado && (
        <ul className="navbar-nav">
          <li><Link to="/">Dashboard</Link></li>
          <li><Link to="/produtos">Produtos</Link></li>
          <li><Link to="/categorias">Categorias</Link></li>
        </ul>
      )}

      {/* Info do usuário e logout */}
      {estaLogado && (
        <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
          <span style={{ color: '#ccc', fontSize: 14 }}>
            {/* optional chaining (?.) — não quebra se usuario for null */}
            Olá, {usuario?.nome}
          </span>
          <button className="btn btn-secondary" onClick={handleLogout}>
            Sair
          </button>
        </div>
      )}
    </nav>
  )
}
