"""Testes de validação de entrada e tratamento de erros."""

import pytest
from fastapi.testclient import TestClient


@pytest.mark.parametrize(
    "titulo",
    [
        "",  # vazio
        "   ",  # só espaços (removidos antes da validação)
        "ab",  # menor que o mínimo de 3 caracteres
        "x" * 121,  # maior que o máximo de 120 caracteres
    ],
)
def test_criar_tarefa_com_titulo_invalido_retorna_422(client: TestClient, titulo: str):
    resposta = client.post("/api/tarefas", json={"titulo": titulo})

    assert resposta.status_code == 422


def test_criar_tarefa_sem_titulo_retorna_422(client: TestClient):
    resposta = client.post("/api/tarefas", json={"descricao": "Sem título"})

    assert resposta.status_code == 422


def test_titulo_tem_espacos_das_pontas_removidos(client: TestClient):
    resposta = client.post("/api/tarefas", json={"titulo": "   Revisar PR   "})

    assert resposta.status_code == 201
    assert resposta.json()["titulo"] == "Revisar PR"


def test_criar_tarefa_com_status_invalido_retorna_422(client: TestClient):
    resposta = client.post("/api/tarefas", json={"titulo": "Válida", "status": "arquivado"})

    assert resposta.status_code == 422


def test_descricao_acima_do_limite_retorna_422(client: TestClient):
    resposta = client.post("/api/tarefas", json={"titulo": "Válida", "descricao": "x" * 1001})

    assert resposta.status_code == 422


@pytest.mark.parametrize("campo", ["titulo", "status"])
def test_atualizar_campo_obrigatorio_para_nulo_retorna_422(
    client: TestClient, tarefa_criada: dict, campo: str
):
    resposta = client.patch(f"/api/tarefas/{tarefa_criada['id']}", json={campo: None})

    assert resposta.status_code == 422


def test_filtro_com_status_invalido_retorna_422(client: TestClient):
    assert client.get("/api/tarefas", params={"status": "qualquer"}).status_code == 422


@pytest.mark.parametrize(
    ("metodo", "corpo"),
    [("get", None), ("patch", {"titulo": "Inexistente"}), ("delete", None)],
)
def test_operacoes_em_tarefa_inexistente_retornam_404(
    client: TestClient, metodo: str, corpo: dict | None
):
    resposta = client.request(metodo, "/api/tarefas/9999", json=corpo)

    assert resposta.status_code == 404
    assert resposta.json()["detail"] == "Tarefa não encontrada"
