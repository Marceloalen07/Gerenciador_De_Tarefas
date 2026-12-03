# Gerenciador de Tarefas

## Sobre o projeto

O Gerenciador de Tarefas é uma aplicação desktop desenvolvida em Python, utilizando a biblioteca Tkinter para criação da interface gráfica e arquivos JSON para armazenamento dos dados.

O objetivo do projeto é permitir que o usuário organize suas atividades de maneira simples e prática, acompanhando o andamento das tarefas, suas prioridades e seus prazos de conclusão.

## Funcionalidades

- **Cadastro de tarefas:** permite adicionar tarefas com descrição, prioridade e prazo.
- **Pesquisa de tarefas:** possibilita localizar atividades pela descrição.
- **Filtros:** permite filtrar tarefas por status e prioridade.
- **Conclusão de tarefas:** permite marcar atividades como concluídas.
- **Reabertura de tarefas:** possibilita reabrir tarefas já finalizadas.
- **Edição de tarefas:** permite modificar a descrição, prioridade e prazo.
- **Exclusão de tarefas:** permite remover atividades cadastradas.
- **Painel de estatísticas:** apresenta a quantidade total de tarefas, pendentes, concluídas e atrasadas.
- **Controle de prazos:** identifica tarefas que ultrapassaram a data de conclusão.
- **Modo escuro:** permite alternar entre os temas claro e escuro.

## Tecnologias utilizadas

- **Python:** linguagem de programação utilizada no desenvolvimento.
- **Tkinter:** biblioteca utilizada para construção da interface gráfica.
- **JSON:** formato utilizado para armazenar as informações das tarefas.
- **Pathlib:** utilizada para localizar o arquivo de armazenamento.
- **UUID:** utilizada para gerar identificadores únicos para as tarefas.

## Estrutura do projeto

```text
gerenciador-tarefas/
│
├── main.py
├── tarefas.py
└── dados.json
```

**Descrição dos arquivos:**

- `main.py`: contém a interface gráfica e as funcionalidades de interação com o usuário.
- `tarefas.py`: responsável pelas operações de cadastro, edição, conclusão, reabertura, exclusão e estatísticas das tarefas.
- `dados.json`: armazena as tarefas cadastradas pelo usuário.

## Como executar o projeto

### 1. Pré-requisitos

- Python instalado no computador.
- Editor de código, como Visual Studio Code.

### 2. Clonar o repositório

```bash
git clone URL_DO_SEU_REPOSITORIO
```

### 3. Acessar a pasta do projeto

```bash
cd gerenciador-tarefas
```

### 4. Executar a aplicação

```bash
python main.py
```

A interface gráfica será aberta e o usuário poderá começar a cadastrar e gerenciar suas tarefas.

## Formato dos prazos

Os prazos devem ser informados no formato:

```text
AAAA-MM-DD
```

Exemplo:

```text
2026-12-15
```

## Armazenamento de dados

As tarefas são armazenadas localmente no arquivo `dados.json`, utilizando o formato JSON.

Dessa maneira, as informações permanecem salvas mesmo depois que a aplicação é fechada.

## Objetivo de desenvolvimento

Este projeto foi desenvolvido com o objetivo de praticar conceitos de programação em Python, incluindo:

- Programação orientada a objetos.
- Criação de interfaces gráficas.
- Manipulação de arquivos JSON.
- Organização e modularização de código.
- Validação de dados.
- Implementação de operações CRUD (Create, Read, Update e Delete).

## Autor

**[Marcelo Alencar]**
