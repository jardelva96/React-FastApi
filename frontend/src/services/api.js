// ============================================================
// API SERVICE LAYER
// ============================================================

const BASE_URL = import.meta.env.VITE_API_URL || '/api/v1'

async function request(method, url, body = null) {
  const headers = {
    'Content-Type': 'application/json',
  }

  const token = localStorage.getItem('token')
  if (token) {
    headers.Authorization = `Bearer ${token}`
  }

  const config = { method, headers }
  if (body !== null && body !== undefined) {
    config.body = JSON.stringify(body)
  }

  const response = await fetch(`${BASE_URL}${url}`, config)

  if (response.status === 401) {
    localStorage.removeItem('token')
    localStorage.removeItem('usuario')
    window.location.href = '/login'
    throw new Error('Sessao expirada. Faca login novamente.')
  }

  if (response.status === 204) {
    return null
  }

  let data = null
  const contentType = response.headers.get('content-type') || ''
  if (contentType.includes('application/json')) {
    data = await response.json()
  }

  if (!response.ok) {
    throw new Error(data?.detail || 'Erro na requisicao')
  }

  return data
}

export const api = {
  get: (url) => request('GET', url),
  post: (url, body) => request('POST', url, body),
  patch: (url, body) => request('PATCH', url, body),
  delete: (url) => request('DELETE', url),
}

export const authService = {
  login: (email, senha) => api.post('/auth/login', { email, senha }),
  cadastrar: (nome, email, senha) => api.post('/auth/cadastro', { nome, email, senha }),
  meuPerfil: () => api.get('/auth/me'),
}

export const produtoService = {
  listar: ({ pagina = 1, limite = 20, busca = '', categoria_id = '' } = {}) => {
    const params = new URLSearchParams()
    params.set('pagina', pagina)
    params.set('limite', limite)
    if (busca) params.set('busca', busca)
    if (categoria_id) params.set('categoria_id', categoria_id)
    return api.get(`/produtos/?${params.toString()}`)
  },
  buscarPorId: (id) => api.get(`/produtos/${id}`),
  criar: (dados) => api.post('/produtos/', dados),
  atualizar: (id, dados) => api.patch(`/produtos/${id}`, dados),
  deletar: (id) => api.delete(`/produtos/${id}`),
}

export const categoriaService = {
  listar: () => api.get('/categorias/'),
  buscarPorId: (id) => api.get(`/categorias/${id}`),
  criar: (dados) => api.post('/categorias/', dados),
  atualizar: (id, dados) => api.patch(`/categorias/${id}`, dados),
  deletar: (id) => api.delete(`/categorias/${id}`),
}

export const dashboardService = {
  resumo: () => api.get('/stats/dashboard'),
}
