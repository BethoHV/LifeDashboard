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
    services/          # regras de negócio (somar itens, histórico, sugestões)
    routers/           # rotas da API (um arquivo por módulo; só traduzem HTTP)
    text.py            # normalização de nomes (sem acento, minúsculas)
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
  constants/           # categorias e unidades
  utils/               # digitação rápida ("2kg arroz") e formatação de números (+ testes Vitest)
```

### API REST

Base URL: `http://localhost:8000` · documentação interativa em `http://localhost:8000/docs`

| Método   | Rota                                   | Descrição                                                  | Status Codes  |
|----------|----------------------------------------|------------------------------------------------------------|---------------|
| `GET`    | `/api/health`                          | Verificar se a API está no ar                              | 200           |
| `GET`    | `/api/shopping/items`                  | Listar os itens da lista (ordem de criação)                | 200           |
| `POST`   | `/api/shopping/items`                  | Pôr um item como "falta" — **200** se ele já estava na lista | 201, 200, 422 |
| `PATCH`  | `/api/shopping/items/{id}`             | Atualizar só os campos enviados (nome, categoria, unidade, quantidade, `in_stock`) | 200, 404, 409, 422 |
| `DELETE` | `/api/shopping/items/{id}`             | Remover um item da lista (pode ser desfeito)               | 204, 404      |
| `POST`   | `/api/shopping/items/{id}/restore`     | Desfazer a remoção                                         | 200, 404, 409 |
| `GET`    | `/api/shopping/products?q=&limit=`     | Sugestões de produtos para o campo de nome                 | 200           |

#### Regras da lista

A lista é a **lista da casa**: os itens ficam nela. **Marcado = tenho em casa**,
**desmarcado = falta** (comprar). Não existe "finalizar compra": no mercado, é só marcar
o que for pegando.

- **Um item por produto:** "Pão", "pao" e "PÃO" são o mesmo produto e aparecem uma vez só.
  Adicionar um produto que já está na lista não duplica: se estava em casa, passa a faltar
  (mantendo a quantidade de sempre, a não ser que outra seja digitada); se já faltava, soma a quantidade.
- **Quantidade** é quanto comprar quando faltar.
- **Memória:** cada produto lembra a última categoria e unidade usadas. Sem `category`/`unit` no
  `POST`, o item usa o que o produto lembra; mudar a categoria ou a unidade de um item ensina o produto.
- **Renomear** um item corrige o nome do produto (ex.: "Detergnte" → "Detergente") e mantém o que ele
  lembra. Se o novo nome já é de outro item da lista, a API responde **409**.
- **Remover** só marca o item como excluído (`deleted_at`), por isso dá para desfazer.
- Passar de "falta" para "tenho" conta uma compra no produto (`times_bought`), o que ordena as sugestões.

#### Modelo de dados

**ShoppingItem** — um item da lista da casa

| Campo        | Tipo            | Descrição                                                          |
|--------------|-----------------|--------------------------------------------------------------------|
| `id`         | `uuid`          | Identificador único (UUID, pensado para sincronização offline)    |
| `product_id` | `uuid`          | Produto a que o item pertence                                      |
| `name`       | `str`           | Nome do item (1–100 caracteres)                                    |
| `quantity`   | `float`         | Quanto comprar: maior que 0 e até 9999, com até 3 casas decimais   |
| `unit`       | `str`           | `un`, `kg`, `g`, `l`, `ml`, `pct`, `cx` ou `dz` (padrão: `un`)     |
| `category`   | `str \| null`   | `hortifruti`, `padaria`, `carnes`, `laticinios`, `mercearia`, `congelados`, `bebidas`, `limpeza`, `higiene`, `pet` ou `outros` |
| `in_stock`   | `bool`          | Marcado = tenho em casa; desmarcado = falta (novo item: `false`)   |
| `created_at` | `datetime`      | Data de criação, em UTC (automático)                               |
| `updated_at` | `datetime`      | Última alteração, em UTC (automático)                              |

Interno (não aparece na API): `deleted_at` (removido). Um produto só pode ter um item não removido.

**Product** — `id`, `name`, `category`, `unit`, `times_bought`, `last_bought_at` (+ `key`: nome normalizado, único)

#### Exemplo de requisições

```bash
# Adicionar item (sem categoria/unidade: usa o que o produto lembra)
curl -X POST http://localhost:8000/api/shopping/items \
  -H 'Content-Type: application/json' \
  -d '{"name":"Arroz","quantity":2,"unit":"kg","category":"mercearia"}'

# Listar itens
curl http://localhost:8000/api/shopping/items

# Marcar como "tenho em casa" (use o id devolvido na criação)
curl -X PATCH http://localhost:8000/api/shopping/items/<id> \
  -H 'Content-Type: application/json' \
  -d '{"in_stock":true}'

# Renomear e mudar a categoria
curl -X PATCH http://localhost:8000/api/shopping/items/<id> \
  -H 'Content-Type: application/json' \
  -d '{"name":"Arroz integral","category":"mercearia"}'

# Remover e desfazer
curl -X DELETE http://localhost:8000/api/shopping/items/<id>
curl -X POST http://localhost:8000/api/shopping/items/<id>/restore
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
bun run test                         # testes (Vitest)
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
npm test                              # testes (Vitest)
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

### Seus dados: backup e ambiente de teste

- O banco de verdade é `backend/lifedashboard.db`. Antes de aplicar uma migração, faça uma cópia em
  `backend/backups/` (a pasta e os `.db` ficam fora do git).
- Para testar sem mexer nos seus dados há um ambiente separado em `.claude/launch.json`:
  `backend-test` (porta 8001, banco em `/tmp/lifedashboard-test.db`) e `frontend-test` (porta 5174).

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

### ✅ Fase 1 — Lista de Compras 2.0

- [x] Componente ShoppingList com input, checkbox e remoção
- [x] Adicionar ou remover quantidades dos itens já listados
- [x] Unidades (un, kg, g, L, ml, pct, cx, dz) e quantidades decimais
- [x] Digitação rápida: "2kg arroz", "leite x2", "1,5 L suco"
- [x] Categorias por corredor do mercado e lista agrupada nessa ordem
- [x] Exibir por categoria, data ou nome (lembrado no navegador)
- [x] Lista da casa: marcado = tenho em casa, desmarcado = falta; seções "Faltando" e "Em casa"
- [x] Item repetido não duplica: volta a faltar ou soma a quantidade
- [x] Produto lembra a última categoria e unidade
- [x] Sugestões ao digitar (mostram se o item está em casa ou faltando)
- [x] Editar nome, categoria e unidade de um item; remover com "Desfazer"
- [ ] Drag and drop dos itens (reordenar)
- [ ] Deslizar para marcar/remover no celular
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
