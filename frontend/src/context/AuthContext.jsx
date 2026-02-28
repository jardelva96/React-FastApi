// ============================================================
// CONTEXTO DE AUTENTICAÇÃO
// ============================================================
// Gerencia o estado global de autenticação.
// Qualquer componente pode saber se o usuário está logado
// e acessar seus dados sem precisar passar por props.
//
// Equivalente a um store global de auth.
// ============================================================

import { createContext, useContext, useState, useEffect } from 'react'
import { authService } from '../services/api'

// 1. Cria o contexto
// null = valor padrão quando não tem Provider acima na árvore
const AuthContext = createContext(null)

// 2. Cria o Provider — envolve a aplicação
export function AuthProvider({ children }) {
  // Estado do usuário logado — null = não logado
  const [usuario, setUsuario] = useState(null)

  // Estado de loading — enquanto verifica se tem token salvo
  const [carregando, setCarregando] = useState(true)

  // Ao montar o componente, verifica se tem usuário salvo no localStorage
  // Isso mantém o usuário logado após recarregar a página
  useEffect(() => {
    const usuarioSalvo = localStorage.getItem('usuario')
    if (usuarioSalvo) {
      setUsuario(JSON.parse(usuarioSalvo))
    }
    setCarregando(false)
  }, [])

  // ---- Função de Login ----
  async function login(email, senha) {
    // Chama a API de login
    const data = await authService.login(email, senha)

    // Salva o token no localStorage
    // O token será enviado automaticamente em todas as próximas requisições
    localStorage.setItem('token', data.access_token)

    // Busca os dados completos do usuário
    const perfil = await authService.meuPerfil()

    // Salva o usuário no estado e no localStorage
    setUsuario(perfil)
    localStorage.setItem('usuario', JSON.stringify(perfil))

    return perfil
  }

  // ---- Função de Logout ----
  function logout() {
    // Remove token e usuário do localStorage
    localStorage.removeItem('token')
    localStorage.removeItem('usuario')

    // Limpa o estado
    setUsuario(null)
  }

  // Valores disponíveis para os componentes filhos
  const valor = {
    usuario,        // dados do usuário logado (ou null)
    carregando,     // true enquanto verifica o localStorage
    login,          // função para fazer login
    logout,         // função para fazer logout
    estaLogado: !!usuario,  // true se tem usuário
    eAdmin: usuario?.role === 'admin',  // true se for admin
  }

  return (
    <AuthContext.Provider value={valor}>
      {children}
    </AuthContext.Provider>
  )
}

// 3. Hook customizado para usar o contexto
// Assim não precisa importar useContext e AuthContext em todo lugar
export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth deve ser usado dentro do AuthProvider')
  }
  return context
}
