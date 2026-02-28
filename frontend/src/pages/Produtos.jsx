import { useMemo, useState } from 'react'
import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { categoriaService, produtoService } from '../services/api'
import { useAuth } from '../context/AuthContext'

const LIMITE = 10

export default function PaginaProdutos() {
  const queryClient = useQueryClient()
  const { eAdmin } = useAuth()

  const [pagina, setPagina] = useState(1)
  const [busca, setBusca] = useState('')
  const [categoriaFiltro, setCategoriaFiltro] = useState('')
  const [modalAberto, setModalAberto] = useState(false)
  const [produtoEditando, setProdutoEditando] = useState(null)

  const {
    data: produtosData,
    isLoading,
    error,
  } = useQuery({
    queryKey: ['produtos', pagina, busca, categoriaFiltro],
    queryFn: () =>
      produtoService.listar({
        pagina,
        limite: LIMITE,
        busca,
        categoria_id: categoriaFiltro,
      }),
    placeholderData: keepPreviousData,
  })

  const { data: categorias = [] } = useQuery({
    queryKey: ['categorias'],
    queryFn: categoriaService.listar,
  })

  const deleteMutation = useMutation({
    mutationFn: produtoService.deletar,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['produtos'] })
      queryClient.invalidateQueries({ queryKey: ['dashboard'] })
    },
  })

  const produtos = useMemo(() => produtosData?.items || [], [produtosData])
  const total = produtosData?.total || 0
  const paginas = produtosData?.paginas || 1

  function abrirCriar() {
    setProdutoEditando(null)
    setModalAberto(true)
  }

  function abrirEditar(produto) {
    setProdutoEditando(produto)
    setModalAberto(true)
  }

  async function handleDeletar(id, nome) {
    if (!window.confirm(`Deletar "${nome}"?`)) return

    try {
      await deleteMutation.mutateAsync(id)
    } catch (err) {
      window.alert(err.message)
    }
  }

  function handleBusca(e) {
    setBusca(e.target.value)
    setPagina(1)
  }

  return (
    <div className="page">
      <div className="page-header">
        <h1 className="page-title">Produtos ({total})</h1>
        <button className="btn btn-primary" onClick={abrirCriar} disabled={!eAdmin}>
          + Novo Produto
        </button>
      </div>

      <div className="card" style={{ display: 'flex', gap: 16, marginBottom: 20, flexWrap: 'wrap' }}>
        <input
          type="text"
          placeholder="Buscar por nome..."
          value={busca}
          onChange={handleBusca}
          className="form-control"
          style={{ flex: 2, minWidth: 260 }}
        />
        <select
          value={categoriaFiltro}
          onChange={(e) => {
            setCategoriaFiltro(e.target.value)
            setPagina(1)
          }}
          className="form-control"
          style={{ flex: 1, minWidth: 220 }}
        >
          <option value="">Todas as categorias</option>
          {categorias.map((cat) => (
            <option key={cat.id} value={cat.id}>
              {cat.nome}
            </option>
          ))}
        </select>
      </div>

      {error && <div className="alert alert-error">{error.message}</div>}

      {isLoading ? (
        <div className="loading">Carregando...</div>
      ) : (
        <>
          <table className="table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Nome</th>
                <th>Categoria</th>
                <th>Preco</th>
                <th>Estoque</th>
                <th>Status</th>
                <th>Acoes</th>
              </tr>
            </thead>
            <tbody>
              {produtos.length === 0 ? (
                <tr>
                  <td colSpan={7} style={{ textAlign: 'center', color: '#999' }}>
                    Nenhum produto encontrado
                  </td>
                </tr>
              ) : (
                produtos.map((produto) => (
                  <tr key={produto.id}>
                    <td>{produto.id}</td>
                    <td>
                      <strong>{produto.nome}</strong>
                    </td>
                    <td>{produto.categoria?.nome || '-'}</td>
                    <td>{formatarMoeda(produto.preco)}</td>
                    <td>{produto.estoque}</td>
                    <td>
                      <span className={`badge ${produto.ativo ? 'badge-success' : 'badge-danger'}`}>
                        {produto.ativo ? 'Ativo' : 'Inativo'}
                      </span>
                    </td>
                    <td style={{ display: 'flex', gap: 8 }}>
                      {eAdmin ? (
                        <>
                          <button
                            className="btn btn-secondary"
                            style={{ padding: '4px 10px', fontSize: 12 }}
                            onClick={() => abrirEditar(produto)}
                          >
                            Editar
                          </button>
                          <button
                            className="btn btn-danger"
                            style={{ padding: '4px 10px', fontSize: 12 }}
                            onClick={() => handleDeletar(produto.id, produto.nome)}
                            disabled={deleteMutation.isPending}
                          >
                            Deletar
                          </button>
                        </>
                      ) : (
                        <span style={{ color: '#999', fontSize: 12 }}>Somente admin</span>
                      )}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>

          {paginas > 1 && (
            <div className="pagination">
              <button onClick={() => setPagina((p) => p - 1)} disabled={pagina === 1}>
                Anterior
              </button>
              {Array.from({ length: paginas }, (_, i) => i + 1).map((p) => (
                <button key={p} onClick={() => setPagina(p)} className={pagina === p ? 'active' : ''}>
                  {p}
                </button>
              ))}
              <button onClick={() => setPagina((p) => p + 1)} disabled={pagina === paginas}>
                Proximo
              </button>
            </div>
          )}
        </>
      )}

      {modalAberto && (
        <ModalProduto
          produto={produtoEditando}
          categorias={categorias}
          onFechar={() => setModalAberto(false)}
          onSalvar={() => {
            setModalAberto(false)
            queryClient.invalidateQueries({ queryKey: ['produtos'] })
            queryClient.invalidateQueries({ queryKey: ['dashboard'] })
          }}
        />
      )}
    </div>
  )
}

function ModalProduto({ produto, categorias, onFechar, onSalvar }) {
  const editando = !!produto

  const [form, setForm] = useState({
    nome: produto?.nome || '',
    descricao: produto?.descricao || '',
    preco: produto?.preco || '',
    estoque: produto?.estoque || 0,
    categoria_id: produto?.categoria_id || '',
    ativo: produto?.ativo ?? true,
  })

  const [carregando, setCarregando] = useState(false)
  const [erro, setErro] = useState('')

  function handleChange(e) {
    const { name, value, type, checked } = e.target
    setForm((prev) => ({ ...prev, [name]: type === 'checkbox' ? checked : value }))
  }

  async function handleSubmit(e) {
    e.preventDefault()
    setErro('')
    setCarregando(true)

    try {
      const dados = {
        ...form,
        preco: parseFloat(form.preco),
        estoque: parseInt(form.estoque, 10),
        categoria_id: form.categoria_id ? parseInt(form.categoria_id, 10) : null,
      }

      if (editando) {
        await produtoService.atualizar(produto.id, dados)
      } else {
        await produtoService.criar(dados)
      }
      onSalvar()
    } catch (err) {
      setErro(err.message)
    } finally {
      setCarregando(false)
    }
  }

  return (
    <div className="modal-overlay">
      <div className="modal">
        <div className="modal-header">
          <h2 className="modal-title">{editando ? 'Editar Produto' : 'Novo Produto'}</h2>
          <button onClick={onFechar} style={{ background: 'none', border: 'none', fontSize: 20, cursor: 'pointer' }}>
            x
          </button>
        </div>

        {erro && <div className="alert alert-error">{erro}</div>}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>Nome *</label>
            <input name="nome" value={form.nome} onChange={handleChange} className="form-control" required />
          </div>

          <div className="form-group">
            <label>Descricao</label>
            <textarea name="descricao" value={form.descricao} onChange={handleChange} className="form-control" rows={3} />
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
            <div className="form-group">
              <label>Preco (R$) *</label>
              <input
                type="number"
                name="preco"
                value={form.preco}
                onChange={handleChange}
                className="form-control"
                step="0.01"
                min="0.01"
                required
              />
            </div>
            <div className="form-group">
              <label>Estoque</label>
              <input type="number" name="estoque" value={form.estoque} onChange={handleChange} className="form-control" min="0" />
            </div>
          </div>

          <div className="form-group">
            <label>Categoria</label>
            <select name="categoria_id" value={form.categoria_id} onChange={handleChange} className="form-control">
              <option value="">Sem categoria</option>
              {categorias.map((cat) => (
                <option key={cat.id} value={cat.id}>
                  {cat.nome}
                </option>
              ))}
            </select>
          </div>

          {editando && (
            <div className="form-group" style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <input type="checkbox" name="ativo" id="ativo" checked={form.ativo} onChange={handleChange} />
              <label htmlFor="ativo" style={{ marginBottom: 0 }}>
                Produto ativo
              </label>
            </div>
          )}

          <div style={{ display: 'flex', gap: 12, justifyContent: 'flex-end', marginTop: 20 }}>
            <button type="button" className="btn btn-secondary" onClick={onFechar}>
              Cancelar
            </button>
            <button type="submit" className="btn btn-primary" disabled={carregando}>
              {carregando ? 'Salvando...' : 'Salvar'}
            </button>
          </div>
        </form>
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
