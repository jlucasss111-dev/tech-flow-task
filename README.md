# TechFlow Tasks

[![CI](https://github.com/jlucasss111-dev/tech-flow-task/actions/workflows/ci.yml/badge.svg)](https://github.com/jlucasss111-dev/tech-flow-task/actions/workflows/ci.yml)

Sistema web de gerenciamento de tarefas desenvolvido pela **TechFlow Solutions** (empresa fictícia) para uma startup de logística. Projeto acadêmico da disciplina de Engenharia de Software.

## Objetivo

Permitir que a equipe do cliente acompanhe o fluxo de trabalho em tempo real, registrando tarefas e movendo-as entre as etapas **A Fazer → Em Progresso → Concluído**.

## Escopo inicial

**Dentro do escopo (v1):**

- Cadastro de tarefas (título, descrição, responsável)
- Listagem de tarefas com filtro por status
- Prioridade de tarefas com ordenação e filtro *(adicionado na v1.1, ver [Gestão de mudanças](#gestão-de-mudanças))*
- Edição de tarefas e alteração de status
- Exclusão de tarefas
- API REST documentada (Swagger em `/docs`)
- Interface web simples
- Testes automatizados e integração contínua

**Fora do escopo (v1):**

- Autenticação e controle de acesso por usuário
- Notificações em tempo real
- Relatórios de desempenho da equipe

## Metodologia

Adotamos um modelo **híbrido (Scrumban)**:

- **Kanban** no GitHub Projects para visualizar o fluxo de trabalho, com as colunas *To Do*, *In Progress* e *Done*. Cada card corresponde a uma entrega pequena e verificável.
- **Sprints curtas** (1 semana) com uma revisão ao final, em que o cliente valida o que foi entregue e pode solicitar mudanças de escopo.
- **Integração contínua**: todo push e pull request executa lint e testes automatizados no GitHub Actions.
- **Commits semânticos** ([Conventional Commits](https://www.conventionalcommits.org/pt-br/)): `feat`, `fix`, `test`, `docs`, `ci`, `chore`, `refactor`.

## Gestão de mudanças

### Mudança de escopo v1.1: prioridade de tarefas

**Solicitação:** na revisão da Sprint 1, o cliente relatou que, com o volume de entregas diárias, tarefas críticas (como falhas em rotas ou atrasos de carga) ficavam misturadas às rotineiras no quadro. Pediu uma forma de identificar e priorizar o que é urgente, um dos objetivos do contrato que não estava coberto pelo escopo inicial.

**Análise de impacto:**

| Item | Impacto |
|---|---|
| Modelo de dados | Novo campo `prioridade` na tabela `tarefas` (padrão: média) |
| API | Campo `prioridade` em criação/edição/resposta e novo filtro `?prioridade=` |
| Interface web | Seleção de prioridade nos formulários, etiqueta colorida nos cards e filtro no quadro |
| Regras de negócio | Listagem ordenada da mais urgente (crítica) para a menos urgente (baixa) |
| Testes | Nova suíte `tests/test_prioridade.py`; ajuste no teste de edição via formulário |
| Compatibilidade | Clientes da API que não enviam `prioridade` continuam funcionando (valor padrão) |

**Decisão:** mudança aprovada para a Sprint 2 por ter baixo custo de implementação e alto valor para o cliente. O item "relatórios de desempenho da equipe" continua fora do escopo e permanece no backlog.

**Como foi gerenciada:**

1. Criado o card *"Mudança de escopo: prioridade de tarefas"* na coluna **To Do** do Kanban, com a justificativa acima.
2. Card movido para **In Progress** durante a implementação, em commit único e rastreável (`feat: prioridade de tarefas (mudança de escopo)`).
3. Pipeline de CI validou que as funcionalidades existentes não quebraram (testes de regressão) e que a nova funcionalidade está coberta por testes.
4. Card movido para **Done** e README atualizado.

> **Observação técnica:** como o projeto cria as tabelas com `create_all` (sem migrações), um banco `tarefas.db` criado antes da v1.1 não recebe a nova coluna automaticamente. Em desenvolvimento, basta apagar o arquivo; em produção, a mudança seria aplicada com uma migração (ex.: Alembic).

## Modelagem

Diagramas UML de Casos de Uso e de Classes, com a descrição de atores, casos de uso e decisões de design, em [`docs/modelagem.md`](docs/modelagem.md).

![Diagrama de Casos de Uso](docs/uml/diagrama-casos-de-uso.png)

## Tecnologias

| Camada | Tecnologia |
|---|---|
| Linguagem | Python 3.11+ |
| Framework web / API | FastAPI |
| Templates | Jinja2 |
| Banco de dados | SQLite + SQLAlchemy 2 |
| Testes | Pytest + HTTPX (TestClient) |
| Qualidade de código | Ruff (lint e formatação) |
| CI | GitHub Actions |

## Estrutura do repositório

```
├── .github/workflows/   # pipeline de CI
├── docs/                # modelagem UML e documentação (ver docs/modelagem.md)
├── src/app/             # código-fonte da aplicação
└── tests/               # testes automatizados
```

## Como executar

```bash
# 1. Criar e ativar um ambiente virtual
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate

# 2. Instalar as dependências
pip install -r requirements-dev.txt

# 3. Subir o servidor
uvicorn app.main:app --app-dir src --reload
```

- Interface web: http://127.0.0.1:8000
- Documentação da API: http://127.0.0.1:8000/docs

## Testes e qualidade de código

```bash
pytest             # testes automatizados
ruff check .       # lint
ruff format .      # formatação
```

O pipeline em `.github/workflows/ci.yml` roda automaticamente a cada push e pull request na branch `main`, executando lint, verificação de formatação e testes em Python 3.11 e 3.12. Um PR só deve ser integrado com o pipeline verde.
