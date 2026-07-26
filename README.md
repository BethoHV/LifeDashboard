# LifeDashboard

Plataforma pessoal de organização com calendário de lembretes e lista de compras.

## Especificações

### Stack

| Camada   | Tecnologia              | Versão |
|----------|-------------------------|--------|
| Backend  | FastAPI                 | 0.140  |
|          | Uvicorn                 | 0.51   |
|          | SQLAlchemy              | 2.0.51 |
|          | SQLite                  | —      |
|          | Python                  | 3.14   |
| Frontend | Vue                     | 3.5    |
|          | Vite                    | 8.1    |
|          | Bun (runtime/bundler)   | 1.3    |

### Estrutura do projeto

```
LifeDashboard/
├── backend/
│   ├── main.py              # Aplicação FastAPI e rotas
│   ├── models.py             # Modelos SQLAlchemy
│   ├── database.py           # Configuração do SQLite + sessão
│   ├── pyproject.toml        # Dependências do backend
│   └── lifedashboard.db      # Banco de dados SQLite (gerado em runtime)
└── frontend/
    ├── src/
    │   ├── App.vue           # Layout principal
    │   ├── main.js           # Entry point Vue
    │   ├── style.css         # Estilos globais (light/dark)
    │   └── components/
    │       └── ShoppingList.vue  # Componente lista de compras
    ├── index.html
    ├── vite.config.js
    └── package.json
```

### Layout da aplicação

```
┌──────────────────────────────────────────┐
│                                          │
│              CALENDÁRIO                  │
│            + LEMBRETES                   │
│                                          │      ┌──────────────────┐
│           (em breve)                     │      │ LISTA DE COMPRAS │
│                                          │      │                  │
│                                          │      │ ┌──────────────┐ │
│                                          │      │ │ Novo item... │ │
│                                          │      │ └──────────────┘ │
│                                          │      │                  │
│                                          │      │ ☐ Pão        x2 │
│                                          │      │ ☑ Leite      x1 │
│                                          │      │ ☐ Ovos       x6 │
│                                          │      │                  │
│                                          │      └──────────────────┘
└──────────────────────────────────────────┘
```

### API REST

Base URL: `http://localhost:8000`

| Método   | Rota              | Descrição              | Status Codes      |
|----------|-------------------|------------------------|-------------------|
| `GET`    | `/api/items`      | Listar todos os itens  | 200               |
| `POST`   | `/api/items`      | Criar um item          | 201               |
| `PUT`    | `/api/items/{id}` | Atualizar um item      | 200, 404          |
| `DELETE` | `/api/items/{id}` | Remover um item        | 204, 404          |

#### Modelo de dados — ShoppingItem

| Campo       | Tipo      | Descrição                    |
|-------------|-----------|------------------------------|
| `id`        | `int`     | Identificador único          |
| `name`      | `str`     | Nome do item                 |
| `quantity`  | `int`     | Quantidade (padrão: 1)       |
| `done`      | `bool`    | Marcado como comprado        |
| `created_at`| `datetime`| Data de criação (automático) |

#### Exemplo de requisições

```bash
# Criar item
curl -X POST http://localhost:8000/api/items \
  -H 'Content-Type: application/json' \
  -d '{"name":"Pão","quantity":2}'

# Listar itens
curl http://localhost:8000/api/items

# Marcar como comprado
curl -X PUT http://localhost:8000/api/items/1 \
  -H 'Content-Type: application/json' \
  -d '{"done":true}'

# Remover item
curl -X DELETE http://localhost:8000/api/items/1
```

## Como executar

### Pré-requisitos

- Python 3.10+
- [uv](https://docs.astral.sh/uv/) (gerenciador de pacotes Python)
- [Bun](https://bun.sh/) (runtime JavaScript)

### Backend

```bash
cd LifeDashboard/backend
uv sync
uv run uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd LifeDashboard/frontend
bun install
bun dev
```

Acesse `http://localhost:5173` no navegador.

## Roadmap

### ✅ Fase 1 — Lista de Compras (concluído)

- [x] Backend FastAPI com SQLite
- [x] CRUD completo de itens (GET, POST, PUT, DELETE)
- [x] Frontend Vue 3 + Vite
- [x] Componente ShoppingList com input, checkbox e remoção
- [x] Suporte a tema claro/escuro
- [x] Layout base com painel direito

### 🔜 Fase 2 — Calendário de Lembretes

- [ ] Modelo `Reminder` (id, title, description, date, time, done)
- [ ] API CRUD de lembretes (`/api/reminders`)
- [ ] Componente Vue de calendário mensal
- [ ] Adicionar/editar/remover lembretes pelo calendário
- [ ] Indicador visual de dias com lembretes

### 🔜 Fase 3 — Melhorias

- [ ] Autenticação de usuário (registro/login)
- [ ] Persistência por usuário
- [ ] Arrastar itens na lista de compras (reordenar)
- [ ] Categorias/tags nos lembretes
- [ ] Notificações (lembretes próximos)
- [ ] Exportar lista de compras (texto/imagem)

### 💡 Ideias futuras

- [ ] Sincronização com Google Calendar
- [ ] App mobile (PWA)
- [ ] Lista de tarefas diárias (to-do)
- [ ] Dashboard financeiro simples
- [ ] Anotações rápidas (sticky notes)
