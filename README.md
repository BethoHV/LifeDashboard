# LifeDashboard

Plataforma pessoal de organização com calendário de lembretes e lista de compras.

## Especificações

### Stack

| Camada   | Tecnologia                         | Versão |
|----------|------------------------------------|--------|
| Backend  | Python                             | 3.10+  |
|          | FastAPI                            | 0.12x  |
|          | Uvicorn                            | 0.3x   |
|          | SQLAlchemy                         | 2.0    |
|          | Alembic (migrações)                | 1.20   |
|          | pydantic-settings (configuração)   | 2.15   |
|          | SQLite                             | —      |
|          | pytest + httpx (testes)            | 9.2    |
| Frontend | Vue                                | 3.5    |
|          | Vue Router                         | 5      |
|          | Pinia (estado)                     | 4      |
|          | Tailwind CSS                       | 4      |
|          | Lucide (`@lucide/vue`, ícones)     | 1      |
|          | Vite                               | 8      |
|          | Node 22.12+ ou Bun                 | —      |

### Estrutura

```
backend/
  app/
    main.py            # cria o FastAPI, CORS, inclui os routers
    config.py          # Settings (variáveis de ambiente / .env)
    database.py        # engine, sessão, Base, UTCDateTime
    models/            # modelos SQLAlchemy (um arquivo por módulo)
    schemas/           # modelos Pydantic de entrada/saída
    routers/           # rotas da API (um arquivo por módulo)
  alembic/             # migrações do banco
  tests/               # testes com pytest
frontend/src/
  api/                 # cliente HTTP (fetch + tratamento de erro)
  stores/              # stores Pinia (estado + chamadas à API)
  layouts/             # DesktopLayout (web) e MobileLayout (celular)
  router/              # rotas do Vue Router (usadas no layout mobile)
  views/               # páginas do mobile (Hoje, Compras, Agenda, Receitas)
  components/          # componentes por módulo e de UI
  composables/         # funções reutilizáveis (media query, data de hoje)
  constants/           # categorias etc.
```

### API REST

Base URL: `http://localhost:8000` · documentação interativa em `http://localhost:8000/docs`

| Método   | Rota                            | Descrição                         | Status Codes  |
|----------|---------------------------------|-----------------------------------|---------------|
| `GET`    | `/api/health`                   | Verificar se a API está no ar     | 200           |
| `GET`    | `/api/shopping/items`           | Listar itens (ordem de criação)   | 200           |
| `POST`   | `/api/shopping/items`           | Criar um item                     | 201, 422      |
| `PATCH`  | `/api/shopping/items/{id}`      | Atualizar só os campos enviados   | 200, 404, 422 |
| `DELETE` | `/api/shopping/items/{id}`      | Remover um item                   | 204, 404      |

#### Modelo de dados — ShoppingItem

| Campo        | Tipo            | Descrição                                                        |
|--------------|-----------------|------------------------------------------------------------------|
| `id`         | `uuid`          | Identificador único (UUID, pensado para sincronização offline)  |
| `name`       | `str`           | Nome do item (1–100 caracteres)                                  |
| `quantity`   | `int`           | Quantidade, de 1 a 999 (padrão: 1)                               |
| `category`   | `str \| null`   | `alimentos`, `limpeza`, `higiene`, `bebidas` ou `outros`         |
| `done`       | `bool`          | Marcado como comprado                                            |
| `created_at` | `datetime`      | Data de criação, em UTC (automático)                             |
| `updated_at` | `datetime`      | Última alteração, em UTC (automático)                            |

#### Exemplo de requisições

```bash
# Criar item
curl -X POST http://localhost:8000/api/shopping/items \
  -H 'Content-Type: application/json' \
  -d '{"name":"Pão","quantity":2,"category":"alimentos"}'

# Listar itens
curl http://localhost:8000/api/shopping/items

# Marcar como comprado (use o id devolvido na criação)
curl -X PATCH http://localhost:8000/api/shopping/items/<id> \
  -H 'Content-Type: application/json' \
  -d '{"done":true}'

# Remover item
curl -X DELETE http://localhost:8000/api/shopping/items/<id>
```

## Como executar

Todos os comandos do backend rodam de dentro de `backend/` (o caminho do banco e do `.env` é relativo a ela).
As variáveis de ambiente opcionais estão em `backend/.env.example` e `frontend/.env.example`.

### Com uv + Bun

```bash
cd backend
uv sync
uv run alembic upgrade head          # cria/atualiza as tabelas
uv run uvicorn app.main:app --reload --port 8000
uv run pytest                        # testes
```

```bash
cd frontend
bun install
bun dev
```

### No WSL (Python e Node do sistema)

```bash
cd backend
python3 -m pip install --user fastapi "uvicorn[standard]" sqlalchemy alembic pydantic-settings pytest httpx
python3 -m alembic upgrade head
WATCHFILES_FORCE_POLLING=true python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
python3 -m pytest
```

```bash
cd frontend
npm install --no-package-lock         # o lockfile oficial é o bun.lock
CHOKIDAR_USEPOLLING=true npx vite --host
```

O polling (`WATCHFILES_FORCE_POLLING` / `CHOKIDAR_USEPOLLING`) é necessário quando o projeto está em `/mnt/...`
e é editado pelo Windows: sem ele, as mudanças não são detectadas.

Acesse `http://localhost:5173`. Em dev o Vite repassa `/api` para o backend (`API_PROXY_TARGET`), então não há CORS.

### Migrações (Alembic)

```bash
# depois de alterar um modelo em app/models/
python3 -m alembic revision --autogenerate -m "descrição da mudança"
# revise o arquivo gerado em alembic/versions/ e aplique:
python3 -m alembic upgrade head
```

## Desenvolvimento

```
v0.4.2 ──────> v0.5.0 ──────> v0.6.0 ──────> v0.7.0 ──────> v1.0.0
(Atual)       Lista de       Calendário     Autenticação   Release
              Compras v2     de Lembretes   & Notificações Estável
```

## Roadmap

### ✅ Base técnica

- [x] Backend em pacote `app/` com routers, schemas e configuração por `.env`
- [x] Migrações com Alembic e testes com pytest
- [x] Validação completa na criação e na edição (PATCH)
- [x] Frontend com Vue Router, Pinia e cliente de API com tratamento de erro
- [x] Dois layouts: web (≥ 1024px) com a agenda no centro e a lista de compras à direita;
      mobile com páginas e barra de abas embaixo
- [x] Cores corrigidas e contraste adequado no modo escuro

### 🔧 Fase 1 — Lista de Compras (em andamento)

- [x] Componente ShoppingList com input, checkbox e remoção
- [x] Botão para ordenação da lista (alfabético, marcados)
- [x] Adicionar ou remover quantidades dos itens já listados
- [x] Categoria salva no item
- [ ] Drag and drop dos itens (reordenar)
- [ ] Criar e atribuir tags para os itens

### 🔜 Fase 2 — Calendário de Lembretes

- [ ] Modelo `Reminder` (id, title, description, date, time, done)
- [ ] API CRUD de lembretes (`/api/reminders`)
- [ ] Componente Vue de calendário mensal
- [ ] Adicionar/editar/remover lembretes pelo calendário
- [ ] Indicador visual de dias com lembretes

### 🔜 Fase 3 — Melhorias

- [ ] Autenticação de usuário (registro/login)
- [ ] Persistência por usuário
- [ ] Categorias/tags nos lembretes
- [ ] Notificações (lembretes próximos)
- [ ] Exportar lista de compras (texto/imagem)

### 💡 Ideias futuras

- [ ] Sincronização com Google Calendar
- [ ] App mobile (PWA)
- [ ] Lista de tarefas diárias (to-do)
- [ ] Dashboard financeiro simples
- [ ] Anotações rápidas (sticky notes)
