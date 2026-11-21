"""Fixtures compartilhadas pelos testes.

Cada teste roda com um banco SQLite em memória novo, isolado dos demais
e do arquivo tarefas.db usado em desenvolvimento.
"""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


@pytest.fixture
def db() -> Iterator[Session]:
    # StaticPool mantém uma única conexão, para que o banco em memória
    # seja o mesmo durante todo o teste
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    sessao = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)()
    try:
        yield sessao
    finally:
        sessao.close()
        engine.dispose()


@pytest.fixture
def client(db: Session) -> Iterator[TestClient]:
    # Substitui a dependência get_db pela sessão de teste
    app.dependency_overrides[get_db] = lambda: db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def tarefa_criada(client: TestClient) -> dict:
    resposta = client.post(
        "/api/tarefas",
        json={"titulo": "Configurar ambiente", "responsavel": "Ana"},
    )
    assert resposta.status_code == 201
    return resposta.json()
