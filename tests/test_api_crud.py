"""Testes do fluxo CRUD completo via API REST."""

from fastapi.testclient import TestClient


def test_criar_tarefa_retorna_201_com_status_padrao(client: TestClient):
    resposta = client.post(
        "/api/tarefas",
        json={"titulo": "Modelar banco", "descricao": "Diagrama ER", "responsavel": "João"},
    )

    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["id"] > 0
    assert corpo["titulo"] == "Modelar banco"
    assert corpo["status"] == "a_fazer"


def test_listar_tarefas_retorna_todas(client: TestClient):
    for titulo in ("Tarefa A", "Tarefa B", "Tarefa C"):
        client.post("/api/tarefas", json={"titulo": titulo})

    resposta = client.get("/api/tarefas")

    assert resposta.status_code == 200
    assert {t["titulo"] for t in resposta.json()} == {"Tarefa A", "Tarefa B", "Tarefa C"}


def test_listar_tarefas_filtrando_por_status(client: TestClient):
    client.post("/api/tarefas", json={"titulo": "Pendente"})
    client.post("/api/tarefas", json={"titulo": "Feita", "status": "concluido"})

    resposta = client.get("/api/tarefas", params={"status": "concluido"})

    assert [t["titulo"] for t in resposta.json()] == ["Feita"]


def test_obter_tarefa_por_id(client: TestClient, tarefa_criada: dict):
    resposta = client.get(f"/api/tarefas/{tarefa_criada['id']}")

    assert resposta.status_code == 200
    assert resposta.json() == tarefa_criada


def test_atualizar_status_da_tarefa(client: TestClient, tarefa_criada: dict):
    resposta = client.patch(f"/api/tarefas/{tarefa_criada['id']}", json={"status": "em_progresso"})

    assert resposta.status_code == 200
    assert resposta.json()["status"] == "em_progresso"


def test_atualizacao_parcial_preserva_campos_nao_enviados(client: TestClient, tarefa_criada: dict):
    resposta = client.patch(f"/api/tarefas/{tarefa_criada['id']}", json={"titulo": "Novo título"})

    corpo = resposta.json()
    assert corpo["titulo"] == "Novo título"
    assert corpo["responsavel"] == "Ana"
    assert corpo["status"] == "a_fazer"


def test_excluir_tarefa(client: TestClient, tarefa_criada: dict):
    url = f"/api/tarefas/{tarefa_criada['id']}"

    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404
