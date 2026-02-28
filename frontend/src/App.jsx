// ============================================================
// APP.JSX — Componente Raiz
// ============================================================
// Define as rotas da aplicação e envolve tudo com o AuthProvider.
// Equivalente ao arquivo de configuração de rotas do React Router.
// ============================================================

import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider } from './context/AuthContext'
import RotaProtegida from './components/ui/RotaProtegida'
import Navbar from './components/layout/Navbar'

// Importação das páginas
import PaginaLogin from './pages/Login'
import PaginaCadastro from './pages/Cadastro'
import Dashboard from './pages/Dashboard'
import PaginaProdutos from './pages/Produtos'
import PaginaCategorias from './pages/Categorias'

export default function App() {
  return (
    // BrowserRouter: habilita o roteamento no React
    <BrowserRouter>
      {/* AuthProvider: disponibiliza o estado de autenticação para toda a aplicação */}
      <AuthProvider>
        {/* Navbar fica fora das rotas para aparecer em todas as páginas */}
        <Navbar />

        {/* Routes: define as rotas da aplicação */}
        <Routes>
          {/* Rota pública — qualquer um pode acessar */}
          <Route path="/login" element={<PaginaLogin />} />
          <Route path="/cadastro" element={<PaginaCadastro />} />

          {/* Rotas protegidas — só acessa se estiver logado */}
          <Route path="/" element={
            <RotaProtegida>
              <Dashboard />
            </RotaProtegida>
          } />

          <Route path="/produtos" element={
            <RotaProtegida>
              <PaginaProdutos />
            </RotaProtegida>
          } />

          <Route path="/categorias" element={
            <RotaProtegida>
              <PaginaCategorias />
            </RotaProtegida>
          } />

          {/* Qualquer rota não encontrada — redireciona para home */}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  )
}
