// ============================================================
// COMPONENTE: RotaProtegida
// ============================================================
// Protege rotas que exigem autenticação.
// Se o usuário não estiver logado, redireciona para /login.
//
// Uso:
// <RotaProtegida>
//   <PaginaProdutos />
// </RotaProtegida>
// ============================================================

import { Navigate } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'

export default function RotaProtegida({ children }) {
  const { estaLogado, carregando } = useAuth()

  // Enquanto verifica o localStorage, mostra loading
  // Sem isso, haveria um flash de redirecionamento para login
  if (carregando) {
    return <div className="loading">Carregando...</div>
  }

  // Se não estiver logado, redireciona para login
  // Navigate = componente de redirecionamento do React Router
  if (!estaLogado) {
    return <Navigate to="/login" replace />
  }

  // Está logado — renderiza a página normalmente
  return children
}
