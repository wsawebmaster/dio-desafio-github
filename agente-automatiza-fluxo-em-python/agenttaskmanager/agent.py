import os
import unicodedata
from datetime import datetime
from typing import Optional

from dotenv import load_dotenv
from google.adk.agents.llm_agent import Agent
from trello import TrelloClient

load_dotenv()

# Credenciais (ver readme.md, Passos 2 a 5, ou rode: python agenttaskmanager/setup_trello.py)
API_KEY = os.getenv('TRELLO_API_KEY')
API_SECRET = os.getenv('TRELLO_API_SECRET')
TOKEN = os.getenv('TRELLO_TOKEN')
BOARD_NAME = os.getenv('TRELLO_BOARD_NAME', 'DIO')

# Status aceitos -> nomes de lista equivalentes no board (comparação sem acento/caixa)
STATUS_LISTAS = {
    'a fazer': ['A FAZER', 'TO DO', 'TODO'],
    'em andamento': ['EM ANDAMENTO', 'DOING', 'IN PROGRESS'],
    'concluido': ['CONCLUIDO', 'DONE'],
}

_client: Optional[TrelloClient] = None


class TrelloConfigError(Exception):
    pass


def _normalizar(texto: str) -> str:
    """Remove acentos, espaços extras e coloca em maiúsculas para comparação."""
    sem_acento = unicodedata.normalize('NFKD', texto or '').encode('ascii', 'ignore').decode()
    return ' '.join(sem_acento.upper().split())


def _get_client() -> TrelloClient:
    global _client
    if _client is None:
        faltando = [n for n, v in (('TRELLO_API_KEY', API_KEY), ('TRELLO_TOKEN', TOKEN)) if not v]
        if faltando:
            raise TrelloConfigError(
                f"Variáveis ausentes no .env: {', '.join(faltando)}. "
                "Siga o readme.md ou rode 'python agenttaskmanager/setup_trello.py'."
            )
        _client = TrelloClient(api_key=API_KEY, api_secret=API_SECRET, token=TOKEN)
    return _client


def _get_board():
    boards = _get_client().list_boards(board_filter='open')
    board = next((b for b in boards if _normalizar(b.name) == _normalizar(BOARD_NAME)), None)
    if board is None:
        nomes = ', '.join(b.name for b in boards) or 'nenhum'
        raise TrelloConfigError(f"Board '{BOARD_NAME}' não encontrado. Boards disponíveis: {nomes}.")
    return board


def _normalizar_status(status: str) -> Optional[str]:
    s = _normalizar(status).lower()
    aliases = {'concluida': 'concluido', 'feito': 'concluido', 'feita': 'concluido',
               'todo': 'a fazer', 'to do': 'a fazer', 'doing': 'em andamento', 'done': 'concluido'}
    s = aliases.get(s, s)
    return s if s in STATUS_LISTAS else None


def _lista_do_status(listas, status: str):
    nomes = STATUS_LISTAS[status]
    return next((l for l in listas if _normalizar(l.name) in nomes), None)


def _buscar_card(listas, nome_da_task: str):
    """Procura um card pelo nome (sem diferenciar maiúsculas/acentos) em todas as listas."""
    alvo = _normalizar(nome_da_task)
    for lista in listas:
        for card in lista.list_cards():
            if _normalizar(card.name) == alvo:
                return card, lista
    return None, None


def _converter_data(due_date: str) -> Optional[str]:
    """Converte 'AAAA-MM-DD' ou 'AAAA-MM-DD HH:MM' (ou DD/MM/AAAA) para ISO 8601 com fuso local."""
    if not due_date or not due_date.strip():
        return None
    texto = due_date.strip()
    formatos = ('%Y-%m-%d %H:%M', '%Y-%m-%dT%H:%M', '%Y-%m-%d', '%Y/%m/%d %H:%M', '%Y/%m/%d',
                '%d/%m/%Y %H:%M', '%d/%m/%Y')
    for fmt in formatos:
        try:
            dt = datetime.strptime(texto, fmt)
            if '%H' not in fmt:
                dt = dt.replace(hour=23, minute=59)
            return dt.astimezone().isoformat()
        except ValueError:
            continue
    try:
        return datetime.fromisoformat(texto).astimezone().isoformat()
    except ValueError:
        raise ValueError(f"Data de vencimento inválida: '{due_date}'. Use AAAA-MM-DD ou AAAA-MM-DD HH:MM.")


def get_temporal_context() -> str:
    """Retorna a data e hora atuais no formato AAAA/MM/DD HH:MM:SS."""
    return datetime.now().strftime('%Y/%m/%d %H:%M:%S')


def adicionar_tarefa(nome_da_task: str, descricao_da_task: str = '', due_date: str = '') -> str:
    """Cria um card na lista 'A Fazer' do board.

    Args:
        nome_da_task: título da tarefa.
        descricao_da_task: descrição da tarefa.
        due_date: vencimento no formato AAAA-MM-DD ou AAAA-MM-DD HH:MM (vazio = sem prazo).
    """
    try:
        listas = _get_board().list_lists()
        lista = _lista_do_status(listas, 'a fazer')
        if lista is None:
            return f"❌ Lista 'A Fazer' (ou 'To Do') não encontrada no board '{BOARD_NAME}'."
        due = _converter_data(due_date)
        kwargs = {'name': nome_da_task, 'desc': descricao_da_task or ''}
        if due:
            kwargs['due'] = due
        card = lista.add_card(**kwargs)
        return f"✅ Tarefa '{card.name}' criada em '{lista.name}'" + (f" com vencimento {due}" if due else '') + '.'
    except Exception as e:
        return f"❌ Erro ao criar tarefa: {e}"


def listar_tarefas(status: str = 'todas') -> dict:
    """Lista as tarefas do board.

    Args:
        status: 'todas', 'a fazer', 'em andamento' ou 'concluido'.
    """
    try:
        listas = _get_board().list_lists()
        if _normalizar(status).lower() in ('todas', 'todos', ''):
            listas_filtradas = listas
        else:
            st = _normalizar_status(status)
            if st is None:
                return {'erro': "Status inválido. Use: 'todas', 'a fazer', 'em andamento' ou 'concluido'."}
            listas_filtradas = [l for l in listas if _normalizar(l.name) in STATUS_LISTAS[st]]

        tarefas = []
        for lista in listas_filtradas:
            for card in lista.list_cards():
                tarefas.append({
                    'nome': card.name,
                    'descricao': card.desc,
                    'vencimento': card.due,
                    'status': lista.name,
                    'id': card.id,
                })
        return {'total': len(tarefas), 'tarefas': tarefas}
    except Exception as e:
        return {'erro': f'Erro ao listar tarefas: {e}'}


def mudar_status_tarefa(nome_da_task: str, novo_status: str) -> str:
    """Move uma tarefa para outra lista.

    Args:
        nome_da_task: nome exato do card.
        novo_status: 'a fazer', 'em andamento' ou 'concluido'.
    """
    try:
        st = _normalizar_status(novo_status)
        if st is None:
            return "❌ Status inválido. Use: 'a fazer', 'em andamento' ou 'concluido'."

        listas = _get_board().list_lists()
        lista_destino = _lista_do_status(listas, st)
        if lista_destino is None:
            return f"❌ Nenhuma lista para o status '{st}' encontrada (esperado: {', '.join(STATUS_LISTAS[st])})."

        card, lista_origem = _buscar_card(listas, nome_da_task)
        if card is None:
            return f"❌ Tarefa '{nome_da_task}' não encontrada."
        if lista_origem.id == lista_destino.id:
            return f"ℹ️ '{card.name}' já está em '{lista_destino.name}'."

        card.change_list(lista_destino.id)
        return f"✅ '{card.name}': {lista_origem.name} → {lista_destino.name}"
    except Exception as e:
        return f"❌ Erro: {e}"


def concluir_tarefa(nome_da_task: str) -> str:
    """Marca uma tarefa como concluída (move para a lista 'Concluído' e marca o prazo como cumprido)."""
    resultado = mudar_status_tarefa(nome_da_task, 'concluido')
    if resultado.startswith(('✅', 'ℹ️')):
        try:
            card, _ = _buscar_card(_get_board().list_lists(), nome_da_task)
            if card is not None and card.due:
                card.set_due_complete()
        except Exception:
            pass  # mover o card já é suficiente; marcar o prazo é opcional
    return resultado


def remover_tarefa(nome_da_task: str, excluir_definitivamente: bool = False) -> str:
    """Remove uma tarefa. Por padrão arquiva o card (reversível no Trello).

    Args:
        nome_da_task: nome exato do card.
        excluir_definitivamente: se True, apaga o card permanentemente.
    """
    try:
        card, lista = _buscar_card(_get_board().list_lists(), nome_da_task)
        if card is None:
            return f"❌ Tarefa '{nome_da_task}' não encontrada."
        if excluir_definitivamente:
            card.delete()
            return f"🗑️ Tarefa '{card.name}' excluída permanentemente de '{lista.name}'."
        card.set_closed(True)
        return f"📦 Tarefa '{card.name}' arquivada (pode ser restaurada no Trello)."
    except Exception as e:
        return f"❌ Erro ao remover tarefa: {e}"


root_agent = Agent(
    model='gemini-2.5-flash',
    name='root_agent',
    description='Agente de Organização de Tarefas',
    instruction=f"""
        Você é um agente de organização de tarefas que gerencia o board '{BOARD_NAME}' do Trello.
        Sempre inicie a conversa chamando a tool get_temporal_context e perguntando quais são as
        tarefas do dia, informando a data atual. Para cada tarefa informada, crie um card; depois
        pergunte se há mais alguma tarefa, até que o usuário diga que não há mais.

        Suas funções:
          1. Adicionar tarefas (adicionar_tarefa) com nome, descrição e vencimento.
             Converta datas relativas ("hoje", "amanhã às 15h") usando get_temporal_context e
             envie due_date no formato AAAA-MM-DD ou AAAA-MM-DD HH:MM. Se não houver prazo, envie vazio.
          2. Listar todas as tarefas ou filtrar por status (listar_tarefas).
          3. Marcar tarefas como concluídas (concluir_tarefa).
          4. Remover tarefas (remover_tarefa). Confirme com o usuário antes de remover. Por padrão
             a tarefa é arquivada; só use excluir_definitivamente=True se o usuário pedir explicitamente.
          5. Mudar o status da tarefa (mudar_status_tarefa): 'a fazer', 'em andamento' ou 'concluido'.
          6. Gerar contexto temporal (get_temporal_context) para organizar as tarefas do dia.

        Se não souber o nome exato de uma tarefa, use listar_tarefas antes de alterá-la.
        Repasse ao usuário as mensagens de erro retornadas pelas tools.
""",
    tools=[get_temporal_context, adicionar_tarefa, listar_tarefas, mudar_status_tarefa,
           concluir_tarefa, remover_tarefa],
)
