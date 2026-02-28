import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { categoriaService } from '../services/api'
import { useAuth } from '../context/AuthContext'

export default function PaginaCategorias() {
  const queryClient = useQueryClient()
  const { eAdmin } = useAuth()

  const [modalAberto, setModalAberto] = useState(false)
  const [categoriaEditando, setCategoriaEditando] = useState(null)

  const {
    data: categorias = [],
    isLoading,
    error,
  } = useQuery({
    queryKey: ['categorias'],
    queryFn: categoriaService.listar,
  })

  const deleteMutation = useMutation({
    mutationFn: categoriaService.deletar,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['categorias'] })
      queryClient.invalidateQueries({ queryKey: ['produtos'] })
      queryClient.invalidateQueries({ queryKey: ['dashboard'] })
    },
  })

  async function handleInativar(categoria) {
    if (!window.confirm(`Inativar categoria "${categoria.nome}"?`)) return
    try {
      await deleteMutation.mutateAsync(categoria.id)
    } catch (err) {
      window.alert(err.message)
    }
  }

  function abrirCriacao() {
    setCategoriaEditando(null)
    setModalAberto(true)
  }

  function abrirEdicao(categoria) {
    setCategoriaEditando(categoria)
    setModalAberto(true)
  }

  return (
    <div className="page">
      <div className="page-header">
        <h1 className="page-title">Categorias ({categorias.length})</h1>
        <button className="btn btn-primary" onClick={abrirCriacao} disabled={!eAdmin}>
          + Nova Categoria
        </button>
      </div>

      {error && <div className="alert alert-error">{error.message}</div>}

      {isLoading ? (
        <div className="loading">Carregando...</div>
      ) : categorias.length === 0 ? (
        <div className="card">Nenhuma categoria ativa cadastrada.</div>
      ) : (
        <div className="categoria-grid">
          {categorias.map((cat) => (
            <div key={cat.id} className="card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
                <h3 style={{ fontSize: 16 }}>{cat.nome}</h3>
                <span className={`badge ${cat.ativo ? 'badge-success' : 'badge-danger'}`}>
                  {cat.ativo ? 'Ativa' : 'Inativa'}
                </span>
              </div>

              {cat.descricao && <p style={{ color: '#666', fontSize: 14, marginTop: 8 }}>{cat.descricao}</p>}

              {eAdmin ? (
                <div style={{ display: 'flex', gap: 8, marginTop: 16 }}>
                  <button className="btn btn-secondary" style={{ fontSize: 12 }} onClick={() => abrirEdicao(cat)}>
                    Editar
                  </button>
                  <button
                    className="btn btn-danger"
                    style={{ fontSize: 12 }}
                    onClick={() => handleInativar(cat)}
                    disabled={deleteMutation.isPending}
                  >
                    Inativar
                  </button>
                </div>
              ) : (
                <p style={{ color: '#999', fontSize: 12, marginTop: 12 }}>Somente admin pode editar</p>
              )}
            </div>
          ))}
        </div>
      )}

      {modalAberto && (
        <ModalCategoria
          categoria={categoriaEditando}
          onFechar={() => setModalAberto(false)}
          onSalvar={() => {
            setModalAberto(false)
            queryClient.invalidateQueries({ queryKey: ['categorias'] })
            queryClient.invalidateQueries({ queryKey: ['produtos'] })
            queryClient.invalidateQueries({ queryKey: ['dashboard'] })
          }}
        />
      )}
    </div>
  )
}

function ModalCategoria({ categoria, onFechar, onSalvar }) {
  const editando = !!categoria

  const [form, setForm] = useState({
    nome: categoria?.nome || '',
    descricao: categoria?.descricao || '',
    ativo: categoria?.ativo ?? true,
  })
  const [carregando, setCarregando] = useState(false)
  const [erro, setErro] = useState('')

  async function handleSubmit(e) {
    e.preventDefault()
    setCarregando(true)
    setErro('')

    try {
      if (editando) {
        await categoriaService.atualizar(categoria.id, form)
      } else {
        await categoriaService.criar(form)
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
          <h2 className="modal-title">{editando ? 'Editar Categoria' : 'Nova Categoria'}</h2>
          <button onClick={onFechar} style={{ background: 'none', border: 'none', fontSize: 20, cursor: 'pointer' }}>
            x
          </button>
        </div>

        {erro && <div className="alert alert-error">{erro}</div>}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>Nome *</label>
            <input
              value={form.nome}
              onChange={(e) => setForm((p) => ({ ...p, nome: e.target.value }))}
              className="form-control"
              required
            />
          </div>
          <div className="form-group">
            <label>Descricao</label>
            <textarea
              value={form.descricao}
              onChange={(e) => setForm((p) => ({ ...p, descricao: e.target.value }))}
              className="form-control"
              rows={3}
            />
          </div>

          {editando && (
            <div className="form-group" style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <input
                type="checkbox"
                id="categoria_ativa"
                checked={form.ativo}
                onChange={(e) => setForm((p) => ({ ...p, ativo: e.target.checked }))}
              />
              <label htmlFor="categoria_ativa" style={{ marginBottom: 0 }}>
                Categoria ativa
              </label>
            </div>
          )}

          <div style={{ display: 'flex', gap: 12, justifyContent: 'flex-end' }}>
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
