# Modelagem do sistema (UML)

Os diagramas representam o sistema na versão **v1.1**, ou seja, já com a mudança de escopo (prioridade de tarefas). Os elementos adicionados nessa mudança estão destacados.

| Arquivo | Conteúdo |
|---|---|
| [`uml/diagrama-casos-de-uso.svg`](uml/diagrama-casos-de-uso.svg) / `.png` | Diagrama de Casos de Uso |
| [`uml/diagrama-classes.mmd`](uml/diagrama-classes.mmd) | Fonte do Diagrama de Classes (Mermaid) |
| [`uml/diagrama-classes.svg`](uml/diagrama-classes.svg) / `.png` | Diagrama de Classes renderizado |

## Por que modelar

A modelagem permite discutir e validar o sistema antes e durante a implementação, em um nível de abstração que o cliente e a equipe entendem igualmente. Neste projeto ela teve três usos práticos:

- **Alinhamento de escopo:** o diagrama de casos de uso deixa explícito o que o sistema faz e para quem, o que facilitou separar o que estava dentro e fora da v1.
- **Análise de impacto da mudança:** ao incluir a prioridade, os diagramas mostraram exatamente quais elementos seriam afetados (entidade `Tarefa`, schemas, CRUD e as duas camadas de rotas), orientando a implementação e os testes.
- **Documentação viva:** os diagramas ficam versionados no repositório junto com o código e são atualizados no mesmo fluxo de commits.

## Diagrama de Casos de Uso

![Diagrama de Casos de Uso](uml/diagrama-casos-de-uso.png)

**Atores**

| Ator | Descrição |
|---|---|
| Membro da Equipe | Colaborador da startup de logística que registra e acompanha o andamento das tarefas. |
| Gestor do Projeto | Especialização do Membro: herda todos os seus casos de uso e, além disso, exclui tarefas e define prioridades. |
| Sistema Integrado | Sistema externo que consome a API REST (ex.: integração com o sistema de rastreio do cliente). |

**Casos de uso**

| Caso de uso | Descrição |
|---|---|
| Visualizar quadro Kanban | Exibe as tarefas nas colunas A Fazer, Em Progresso e Concluído, ordenadas da mais para a menos urgente. |
| Cadastrar tarefa | Cria uma tarefa com título, descrição, responsável e prioridade. Inclui *Validar dados da tarefa*. |
| Editar tarefa | Altera os dados de uma tarefa existente. Inclui *Validar dados da tarefa*. |
| Mover tarefa entre colunas | Altera o status da tarefa no fluxo Kanban. |
| Excluir tarefa | Remove uma tarefa definitivamente. |
| Validar dados da tarefa | Garante título entre 3 e 120 caracteres, limites de descrição e responsável, e valores válidos de status e prioridade. |
| Gerenciar tarefas via API REST | Operações de CRUD via `/api/tarefas`, com as mesmas regras de validação. |
| Definir prioridade *(v1.1)* | Classifica a tarefa como baixa, média, alta ou crítica. |
| Filtrar por prioridade *(v1.1)* | Estende *Visualizar quadro*: exibe apenas tarefas de uma prioridade. |

> Os papéis de Membro e Gestor são conceituais: a v1.1 não tem autenticação (item fora do escopo), então a distinção ainda não é imposta pelo sistema.

## Diagrama de Classes

![Diagrama de Classes](uml/diagrama-classes.png)

O diagrama reflete a arquitetura em camadas do código em `src/app/`:

| Camada | Classes | Responsabilidade |
|---|---|---|
| Persistência (`models.py`, `database.py`) | `Base`, `Tarefa`, `StatusTarefa`, `Prioridade` | Mapeamento objeto-relacional da tabela `tarefas` (SQLAlchemy) e enumerações do domínio. |
| Validação (`schemas.py`) | `TarefaBase`, `TarefaCriar`, `TarefaAtualizar`, `TarefaLer` | Contratos de entrada e saída validados pelo Pydantic. `TarefaAtualizar` permite atualização parcial, mas impede que campos obrigatórios sejam anulados. |
| Aplicação (`crud.py`, `main.py`, `web.py`) | `CrudTarefas`, `RotasAPI`, `RotasWeb` | Regras de acesso a dados e as duas interfaces (API REST e páginas HTML), que compartilham a mesma camada de CRUD. |

**Decisões de design representadas:**

- **Separação entre modelo ORM e schemas:** a entidade `Tarefa` nunca é exposta diretamente. A entrada passa por `TarefaCriar`/`TarefaAtualizar` e a saída por `TarefaLer`, o que isola a API de mudanças no banco.
- **CRUD único para duas interfaces:** `RotasAPI` e `RotasWeb` dependem de `CrudTarefas`, evitando duplicar regras de negócio.
- **Enumerações no domínio:** `StatusTarefa` e `Prioridade` restringem os valores válidos já no modelo. `Prioridade.peso` é usado para ordenar a listagem no banco.

## Como atualizar os diagramas

- **Classes:** edite `uml/diagrama-classes.mmd`. O GitHub renderiza Mermaid nativamente; para exportar a imagem:
  ```bash
  npx -p @mermaid-js/mermaid-cli mmdc -i docs/uml/diagrama-classes.mmd -o docs/uml/diagrama-classes.png -s 2 -b white
  ```
- **Casos de uso:** o SVG pode ser editado em qualquer editor vetorial (Inkscape, Figma, draw.io).
