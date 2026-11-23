"""Testes das rotas da interface web (formulários HTML)."""

from fastapi.testclient import TestClient


def test_pagina_inicial_exibe_as_tres_colunas(client: TestClient):
    resposta = client.get("/")

    assert resposta.status_code == 200
    for coluna in ("A Fazer", "Em Progresso", "Concluído"):
        assert coluna in resposta.text


def test_criar_tarefa_pelo_formulario_redireciona_para_o_quadro(client: TestClient):
    resposta = client.post(
        "/tarefas",
        data={"titulo": "Via formulário", "responsavel": "", "descricao": ""},
        follow_redirects=False,
    )

    assert resposta.status_code == 303
    assert resposta.headers["location"] == "/"

    tarefa = client.get("/api/tarefas").json()[0]
    assert tarefa["titulo"] == "Via formulário"
    # Campos vazios do formulário devem ser gravados como nulos
    assert tarefa["responsavel"] is None
    assert tarefa["descricao"] is None


def test_formulario_com_titulo_invalido_exibe_mensagem_de_erro(client: TestClient):
    resposta = client.post("/tarefas", data={"titulo": "ab"})

    assert resposta.status_code == 422
    assert "Não foi possível salvar" in resposta.text
    assert client.get("/api/tarefas").json() == []


def test_mover_tarefa_entre_colunas(client: TestClient, tarefa_criada: dict):
    resposta = client.post(
        f"/tarefas/{tarefa_criada['id']}/status",
        data={"novo_status": "concluido"},
        follow_redirects=False,
    )

    assert resposta.status_code == 303
    assert client.get(f"/api/tarefas/{tarefa_criada['id']}").json()["status"] == "concluido"


def test_editar_tarefa_pelo_formulario(client: TestClient, tarefa_criada: dict):
    url = f"/tarefas/{tarefa_criada['id']}/editar"
    assert client.get(url).status_code == 200

    resposta = client.post(
        url,
        data={
            "titulo": "Editada",
            "descricao": "Nova",
            "responsavel": "Bia",
            "status": "em_progresso",
            "prioridade": "alta",
        },
        follow_redirects=False,
    )

    assert resposta.status_code == 303
    tarefa = client.get(f"/api/tarefas/{tarefa_criada['id']}").json()
    assert (tarefa["titulo"], tarefa["responsavel"], tarefa["status"]) == (
        "Editada",
        "Bia",
        "em_progresso",
    )


def test_excluir_tarefa_pelo_formulario(client: TestClient, tarefa_criada: dict):
    resposta = client.post(f"/tarefas/{tarefa_criada['id']}/excluir", follow_redirects=False)

    assert resposta.status_code == 303
    assert client.get("/api/tarefas").json() == []


def test_editar_tarefa_inexistente_retorna_404(client: TestClient):
    assert client.get("/tarefas/9999/editar").status_code == 404
