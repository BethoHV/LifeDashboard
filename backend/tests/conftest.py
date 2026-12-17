import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401  (registra os modelos no Base.metadata)
from app.database import Base, get_db, make_engine
from app.main import app


@pytest.fixture
def client():
    # Banco em memória, novo a cada teste. StaticPool mantém a mesma conexão entre threads.
    engine = make_engine("sqlite://", poolclass=StaticPool)
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_get_db():
        with TestingSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture
def add(client):
    """Adiciona um item pela API e devolve o JSON da resposta."""

    def _add(name="Arroz", expected_status=201, **data):
        """expected_status=None aceita 201 (criado) ou 200 (já estava na lista)."""
        response = client.post("/api/shopping/items", json={"name": name, **data})
        expected = (200, 201) if expected_status is None else (expected_status,)
        assert response.status_code in expected, response.text
        return response.json()

    return _add
