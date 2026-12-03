import json
import os
from pathlib import Path
from datetime import date, datetime
from uuid import uuid4


ARQUIVO_DADOS = Path(__file__).with_name("dados.json")

PRIORIDADES = ["Alta", "Média", "Baixa"]


# ==========================================
# CARREGAR TAREFAS
# ==========================================

def carregar_tarefas():

    if not ARQUIVO_DADOS.exists():
        salvar_tarefas([])
        return []

    try:
        with open(ARQUIVO_DADOS, "r", encoding="utf-8-sig") as arquivo:
            conteudo = arquivo.read().strip()

        if not conteudo:
            return []

        dados = json.loads(conteudo)

    except (json.JSONDecodeError, UnicodeDecodeError):
        raise ValueError("O arquivo dados.json está inválido.")

    if not isinstance(dados, list) or not all(
        isinstance(item, dict) for item in dados
    ):
        raise ValueError(
            "O arquivo dados.json precisa conter uma lista de tarefas."
        )

    # Cria um id para tarefas antigas que não tenham um
    alterado = False

    for tarefa in dados:
        if not tarefa.get("id"):
            tarefa["id"] = str(uuid4())
            alterado = True

    if alterado:
        salvar_tarefas(dados)

    return dados


# ==========================================
# SALVAR TAREFAS
# ==========================================

def salvar_tarefas(lista_tarefas):

    # Grava primeiro em um arquivo temporário, para não
    # corromper o dados.json se o programa for interrompido
    temporario = ARQUIVO_DADOS.with_suffix(".tmp")

    with open(temporario, "w", encoding="utf-8") as arquivo:
        json.dump(lista_tarefas, arquivo, indent=4, ensure_ascii=False)

    os.replace(temporario, ARQUIVO_DADOS)


# ==========================================
# DATAS
# ==========================================

def validar_prazo(prazo):
    """Aceita DD/MM/AAAA ou AAAA-MM-DD e devolve AAAA-MM-DD."""

    prazo = prazo.strip()

    if not prazo:
        return ""

    for formato in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(prazo, formato).date().isoformat()
        except ValueError:
            pass

    raise ValueError("Informe uma data válida no formato DD/MM/AAAA.")


def formatar_data(texto):
    """Converte AAAA-MM-DD em DD/MM/AAAA para exibição."""

    try:
        return date.fromisoformat(texto).strftime("%d/%m/%Y")
    except (ValueError, TypeError):
        return texto or ""


def esta_atrasada(tarefa):

    if tarefa.get("concluida", False) or not tarefa.get("prazo"):
        return False

    try:
        return date.fromisoformat(tarefa["prazo"]) < date.today()
    except (ValueError, TypeError):
        return False


# ==========================================
# ADICIONAR E EDITAR
# ==========================================

def validar_campos(descricao, prioridade, prazo):

    descricao = descricao.strip()

    if not descricao:
        raise ValueError("Digite uma descrição para a tarefa.")

    if prioridade not in PRIORIDADES:
        raise ValueError("Selecione uma prioridade válida.")

    return descricao, prioridade, validar_prazo(prazo)


def adicionar_tarefa(descricao, prioridade, prazo=""):

    descricao, prioridade, prazo = validar_campos(
        descricao, prioridade, prazo
    )

    lista_tarefas = carregar_tarefas()

    lista_tarefas.append({
        "id": str(uuid4()),
        "descricao": descricao,
        "prioridade": prioridade,
        "concluida": False,
        "data_criacao": date.today().isoformat(),
        "prazo": prazo
    })

    salvar_tarefas(lista_tarefas)


def alterar_tarefa(id_tarefa, alteracoes):

    lista_tarefas = carregar_tarefas()

    for tarefa in lista_tarefas:
        if tarefa["id"] == id_tarefa:
            tarefa.update(alteracoes)
            salvar_tarefas(lista_tarefas)
            return

    raise ValueError("Tarefa não encontrada.")


def editar_tarefa(id_tarefa, descricao, prioridade, prazo=""):

    descricao, prioridade, prazo = validar_campos(
        descricao, prioridade, prazo
    )

    alterar_tarefa(id_tarefa, {
        "descricao": descricao,
        "prioridade": prioridade,
        "prazo": prazo
    })


# ==========================================
# CONCLUIR, REABRIR E EXCLUIR
# ==========================================

def concluir_tarefa(id_tarefa):
    alterar_tarefa(id_tarefa, {"concluida": True})


def reabrir_tarefa(id_tarefa):
    alterar_tarefa(id_tarefa, {"concluida": False})


def excluir_tarefa(id_tarefa):

    lista_tarefas = carregar_tarefas()

    nova_lista = [t for t in lista_tarefas if t["id"] != id_tarefa]

    if len(nova_lista) == len(lista_tarefas):
        raise ValueError("Tarefa não encontrada.")

    salvar_tarefas(nova_lista)


# ==========================================
# CALCULAR ESTATÍSTICAS
# ==========================================

def calcular_estatisticas():

    lista_tarefas = carregar_tarefas()

    total = len(lista_tarefas)
    concluidas = sum(1 for t in lista_tarefas if t.get("concluida", False))

    return {
        "total": total,
        "pendentes": total - concluidas,
        "concluidas": concluidas,
        "atrasadas": sum(1 for t in lista_tarefas if esta_atrasada(t))
    }