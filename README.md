# React + FastAPI — Gestão de Produtos

Aplicação full stack para autenticação de usuários, cadastro de categorias e produtos, dashboard com métricas e seed inicial. Agora está sem branding externo e usa **SQLite** por padrão para facilitar o desenvolvimento local.

## Stack
- **Backend:** FastAPI, SQLAlchemy 2, Pydantic v2, JWT (python-jose), passlib/bcrypt
- **Frontend:** React 18, Vite, React Router, @tanstack/react-query
- **Banco (default):** SQLite (`./backend/data.db`) — opcionalmente PostgreSQL via Docker

## Estrutura
```
react-fastapi/
├── backend/
│   ├── app/
│   │   ├── main.py              # Entrypoint FastAPI
│   │   ├── config.py            # Settings (.env)
│   │   ├── database.py          # Engine + Session
│   │   ├── models/              # ORM models
│   │   ├── schemas/             # Pydantic schemas
│   │   ├── routers/             # Endpoints HTTP
│   │   ├── services/            # Regras de negócio
│   │   └── repositories/        # Acesso ao banco
│   ├── scripts/seed.py          # Seed inicial
│   ├── tests/                   # Pytest (usa SQLite de teste)
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── pages/               # Login, Cadastro, Dashboard, Produtos, Categorias
│   │   ├── components/          # Navbar, rota protegida, etc.
│   │   ├── context/AuthContext.jsx
│   │   └── services/api.js
│   ├── index.html
│   └── package.json
└── docker-compose.yml           # PostgreSQL opcional
```

## Como rodar (dev rápido com SQLite)
1) **Backend**
```bash
cd backend
py -3.11 -m venv venv
venv\Scripts\activate          # no Windows
pip install -r requirements.txt
cp .env.example .env           # já aponta para sqlite:///./data.db
python scripts/seed.py         # cria tabelas e dados de exemplo
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
API: http://localhost:8000 · Docs: http://localhost:8000/docs

2) **Frontend**
```bash
cd frontend
npm install
npm run dev -- --host 0.0.0.0 --port 5173
```
Frontend: http://localhost:5173

## Opcional: PostgreSQL via Docker
```bash
docker-compose up -d          # sobe postgres:15 em 5432
```
No `backend/.env`, defina `DATABASE_URL=postgresql://postgres:postgres@localhost:5432/produtos_db`.

## Credenciais de teste (seed)
| Email              | Senha     | Role  |
|--------------------|-----------|-------|
| admin@local.test   | admin123  | admin |
| user@local.test    | user123   | user  |

## Testes
```bash
cd backend
venv\Scripts\pytest tests -v
```
Os testes usam SQLite (`sqlite:///./test.db`) e não dependem do PostgreSQL.

## Variáveis de ambiente principais
Backend (`backend/.env`):
```
DATABASE_URL=sqlite:///./data.db
SECRET_KEY=chave-de-desenvolvimento-troque-em-producao
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=480
ENVIRONMENT=development
PORT=8000
```
Frontend (`frontend/.env`):
```
VITE_API_URL=http://localhost:8000/api/v1
```

## Endpoints (resumo)
| Método | URL                       | Descrição                  | Auth |
|--------|--------------------------|----------------------------|------|
| POST   | /api/v1/auth/cadastro    | Cadastrar usuário          | Não  |
| POST   | /api/v1/auth/login       | Login (JWT)                | Não  |
| GET    | /api/v1/auth/me          | Perfil do usuário          | Sim  |
| GET    | /api/v1/produtos/        | Listar produtos            | Não  |
| GET    | /api/v1/produtos/{id}    | Buscar produto             | Não  |
| POST   | /api/v1/produtos/        | Criar produto              | Sim (admin) |
| PATCH  | /api/v1/produtos/{id}    | Atualizar produto          | Sim (admin) |
| DELETE | /api/v1/produtos/{id}    | Deletar produto            | Sim (admin) |
| GET    | /api/v1/categorias/      | Listar categorias          | Não  |
| POST   | /api/v1/categorias/      | Criar categoria            | Sim (admin) |
| DELETE | /api/v1/categorias/{id}  | Inativar categoria (soft)  | Sim (admin) |
| GET    | /api/v1/stats/dashboard  | Métricas do dashboard      | Sim (admin) |
| GET    | /health                  | Health check               | Não  |

## Qualidade e segurança
- Senhas com bcrypt; JWT com expiração configurável.
- CORS configurável via `.env`.
- Soft delete em categorias para evitar perda de histórico.
- Seeds e testes usam SQLite isolado.

## Fluxo de branches sugerido
- `main`: estável / pronto para release.
- `develop`: integração contínua.
- `feature/*`: features ou refactors (ex.: `feature/branding-free`).

## Próximos passos
- Conectar CI (pytest + npm test/build).
- Adicionar lint/format (ruff/black + eslint/prettier).
- Dockerizar o frontend (Vite build + nginx) e API.

---

Feito para ser clonado e executado rapidamente em ambientes Windows/WSL ou Linux. Ajuste os valores de ambiente antes de ir para produção.
