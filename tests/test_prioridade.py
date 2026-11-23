"""Testes da funcionalidade de prioridade (mudança de escopo v1.1)."""

import pytest
from fastapi.testclient import TestClient


def test_tarefa_sem_prioridade_recebe_media_por_padrao(client: TestClient):
    resposta = client.post("/api/tarefas", json={"titulo": "Sem prioridade"})

    assert resposta.json()["prioridade"] == "media"


def test_criar_tarefa_com_prioridade_critica(client: TestClient):
    resposta = client.post("/api/tarefas", json={"titulo": "Queda", "prioridade": "critica"})

    assert resposta.status_code == 201
    assert resposta.json()["prioridade"] == "critica"


def test_prioridade_invalida_retorna_422(client: TestClient):
    resposta = client.post("/api/tarefas", json={"titulo": "Válida", "prioridade": "urgente"})

    assert resposta.status_code == 422


def test_atualizar_prioridade_para_nulo_retorna_422(client: TestClient, tarefa_criada: dict):
    resposta = client.patch(f"/api/tarefas/{tarefa_criada['id']}", json={"prioridade": None})

    assert resposta.status_code == 422


def test_listagem_ordena_da_mais_para_a_menos_urgente(client: TestClient):
    # Criadas fora de ordem de propósito
    for titulo, prioridade in [
        ("Baixa", "baixa"),
        ("Crítica", "critica"),
        ("Média", "media"),
        ("Alta", "alta"),
    ]:
        client.post("/api/tarefas", json={"titulo": titulo, "prioridade": prioridade})

    titulos = [t["titulo"] for t in client.get("/api/tarefas").json()]

    assert titulos == ["Crítica", "Alta", "Média", "Baixa"]


@pytest.mark.parametrize("prioridade", ["baixa", "media", "alta", "critica"])
def test_filtrar_tarefas_por_prioridade(client: TestClient, prioridade: str):
    for p in ("baixa", "media", "alta", "critica"):
        client.post("/api/tarefas", json={"titulo": f"Tarefa {p}", "prioridade": p})

    resposta = client.get("/api/tarefas", params={"prioridade": prioridade})

    assert [t["prioridade"] for t in resposta.json()] == [prioridade]


def test_filtro_por_prioridade_na_interface_web(client: TestClient):
    client.post("/api/tarefas", json={"titulo": "Urgente demais", "prioridade": "critica"})
    client.post("/api/tarefas", json={"titulo": "Pode esperar", "prioridade": "baixa"})

    pagina = client.get("/", params={"prioridade": "critica"}).text

    assert "Urgente demais" in pagina
    assert "Pode esperar" not in pagina


def test_criar_tarefa_com_prioridade_pelo_formulario(client: TestClient):
    client.post("/tarefas", data={"titulo": "Via formulário", "prioridade": "alta"})

    assert client.get("/api/tarefas").json()[0]["prioridade"] == "alta"
