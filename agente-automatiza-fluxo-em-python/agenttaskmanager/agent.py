import os
import string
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
# Quadro padrão (opcional). Sem ele, com mais de um quadro, o agente pergunta qual usar.
BOARD_PADRAO = (os.getenv('TRELLO_BOARD_NAME') or '').strip()

# Status canônico -> variações aceitas (já normalizadas: sem acento, minúsculas)
STATUS_ALIASES = {
    'a fazer': {
        'a fazer', 'afazer', 'fazer', 'to do', 'todo', 'pendente', 'pendentes', 'backlog',
        'nao iniciado', 'nao iniciada', 'novo', 'nova', 'aberto', 'aberta',
    },
    'em andamento': {
        'em andamento', 'andamento', 'fazendo', 'doing', 'in progress', 'em progresso',
        'progresso', 'iniciado', 'iniciada', 'em execucao', 'executando', 'wip',
    },
    'concluido': {
        'concluido', 'concluida', 'concluidos', 'concluidas', 'feito', 'feita', 'feitos',
        'feitas', 'done', 'finalizado', 'finalizada', 'completo', 'completa', 'pronto',
        'pronta', 'terminado', 'terminada', 'encerrado', 'encerrada', 'ok',
    },
}
STATUS_VALIDOS = "'a fazer', 'em andamento' ou 'concluido'"

_client: Optional[TrelloClient] = None


class TrelloConfigError(Exception):
    pass


def _normalizar(texto: str) -> str:
    """Remove acentos, pontuação e espaços extras e coloca em minúsculas para comparação."""
    sem_acento = unicodedata.normalize('NFKD', texto or '').encode('ascii', 'ignore').decode()
    sem_pontuacao = sem_acento.translate(str.maketrans(string.punctuation, ' ' * len(string.punctuation)))
    return ' '.join(sem_pontuacao.lower().split())


def _normalizar_status(status: str) -> Optional[str]:
    """Converte 'Concluído', 'feita', 'Doing', 'em progresso'... no status canônico (ou None)."""
    s = _normalizar(status)
    return next((canon for canon, aliases in STATUS_ALIASES.items() if s in aliases), None)


# ---------- Conexão com o Trello (ponto único) ----------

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


def _quadros_abertos() -> list:
    return _get_client().list_boards(board_filter='open')


def _get_board(quadro: str = ''):
    """Resolve o quadro: o informado; senão o padrão do .env; senão o único existente.

    Com vários quadros e nenhum escolhido, lança erro pedindo que o usuário escolha.
    """
    boards = _quadros_abertos()
    if not boards:
        raise TrelloConfigError('Nenhum quadro aberto encontrado na conta do Trello.')
    nomes = ', '.join(b.name for b in boards)
    alvo = (quadro or '').strip() or BOARD_PADRAO
    if alvo:
        board = next((b for b in boards if _normalizar(b.name) == _normalizar(alvo)), None)
        if board is None:
            raise TrelloConfigError(f"Quadro '{alvo}' não encontrado. Quadros disponíveis: {nomes}.")
        return board
    if len(boards) == 1:
        return boards[0]
    raise TrelloConfigError(f'Há mais de um quadro; pergunte ao usuário qual usar: {nomes}.')


def _lista_do_status(listas, status: str):
    return next((l for l in listas if _normalizar_status(l.name) == status), None)


def _buscar_card(nome_da_task: str, quadro: str = ''):
    """Procura um card pelo nome (sem diferenciar maiúsculas/acentos).

    Com quadro informado (ou padrão no .env), busca só nele; senão, em todos os quadros.
    Retorna (card, lista, board, listas_do_board).
    """
    alvo = _normalizar(nome_da_task)
    if (quadro or '').strip() or BOARD_PADRAO:
        boards = [_get_board(quadro)]
    else:
        boards = _quadros_abertos()

    encontrados = []
    for board in boards:
        listas = board.list_lists()
        for lista in listas:
            for card in lista.list_cards():
                if _normalizar(card.name) == alvo:
                    encontrados.append((card, lista, board, listas))
    if not encontrados:
        raise LookupError(f"Tarefa '{nome_da_task}' não encontrada.")
    if len(encontrados) > 1:
        onde = ', '.join(f"'{b.name}' ({l.name})" for _, l, b, _ in encontrados)
        raise LookupError(f"Há mais de uma tarefa '{nome_da_task}': {onde}. Pergunte em qual quadro está.")
    return encontrados[0]


def _converter_data(due_date: str) -> Optional[str]:
    """Converte 'AAAA-MM-DD' ou 'AAAA-MM-DD HH:MM' (ou DD/MM/AAAA) para ISO 8601 com fuso local.

    Enviar só a data faria o Trello interpretá-la como meia-noite UTC, que no Brasil (UTC-3)
    aparece como o dia anterior. Por isso a data recebe horário (23:59 se não houver) e fuso.
    """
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


# ---------- Ferramentas do agente ----------

def get_temporal_context() -> str:
    """Retorna a data e hora atuais no formato AAAA/MM/DD HH:MM:SS (dia da semana)."""
    try:
        agora = datetime.now()
        dias = ['segunda-feira', 'terça-feira', 'quarta-feira', 'quinta-feira', 'sexta-feira',
                'sábado', 'domingo']
        return f"{agora.strftime('%Y/%m/%d %H:%M:%S')} ({dias[agora.weekday()]})"
    except Exception as e:
        return f'❌ Erro ao obter data e hora: {e}'


def listar_quadros() -> dict:
    """Lista os quadros (boards) abertos do Trello e indica o padrão, se houver."""
    try:
        nomes = [b.name for b in _quadros_abertos()]
        return {'total': len(nomes), 'quadros': nomes, 'padrao': BOARD_PADRAO or None}
    except Exception as e:
        return {'erro': f'Erro ao listar quadros: {e}'}


def adicionar_tarefa(nome_da_task: str, quadro: str = '', descricao_da_task: str = '',
                     due_date: str = '') -> str:
    """Cria um card na lista 'A Fazer' do quadro escolhido.

    Args:
        nome_da_task: título da tarefa.
        quadro: nome do quadro do Trello (vazio = padrão do .env ou o único existente).
        descricao_da_task: descrição da tarefa.
        due_date: vencimento no formato AAAA-MM-DD ou AAAA-MM-DD HH:MM (vazio = sem prazo).
    """
    try:
        board = _get_board(quadro)
        lista = _lista_do_status(board.list_lists(), 'a fazer')
        if lista is None:
            return f"❌ Lista 'A Fazer' (ou 'To Do') não encontrada no quadro '{board.name}'."
        due = _converter_data(due_date)
        kwargs = {'name': nome_da_task, 'desc': descricao_da_task or ''}
        if due:
            kwargs['due'] = due
        card = lista.add_card(**kwargs)
        return (f"✅ Tarefa '{card.name}' criada em '{board.name}' → '{lista.name}'"
                + (f' com vencimento {due}' if due else '') + '.')
    except Exception as e:
        return f'❌ Erro ao criar tarefa: {e}'


def listar_tarefas(status: str = 'todas', quadro: str = '') -> dict:
    """Lista as tarefas.

    Args:
        status: 'todas', 'a fazer', 'em andamento' ou 'concluido' (aceita variações como 'Concluído').
        quadro: nome do quadro (vazio = padrão do .env; sem padrão, todos os quadros).
    """
    try:
        filtro = None
        if _normalizar(status) not in ('todas', 'todos', 'tudo', ''):
            filtro = _normalizar_status(status)
            if filtro is None:
                return {'erro': f"Status inválido: '{status}'. Use 'todas', {STATUS_VALIDOS}."}

        boards = [_get_board(quadro)] if (quadro.strip() or BOARD_PADRAO) else _quadros_abertos()
        tarefas = []
        for board in boards:
            for lista in board.list_lists():
                if filtro and _normalizar_status(lista.name) != filtro:
                    continue
                for card in lista.list_cards():
                    tarefas.append({
                        'nome': card.name,
                        'descricao': card.desc,
                        'vencimento': card.due,
                        'status': lista.name,
                        'quadro': board.name,
                    })
        return {'total': len(tarefas), 'tarefas': tarefas}
    except Exception as e:
        return {'erro': f'Erro ao listar tarefas: {e}'}


def mudar_status_tarefa(nome_da_task: str, novo_status: str, quadro: str = '') -> str:
    """Move uma tarefa para a lista do novo status.

    Args:
        nome_da_task: nome do card.
        novo_status: 'a fazer', 'em andamento' ou 'concluido' (aceita variações como 'Concluído').
        quadro: nome do quadro (vazio = procura em todos).
    """
    try:
        st = _normalizar_status(novo_status)
        if st is None:
            return f"❌ Status inválido: '{novo_status}'. Use {STATUS_VALIDOS}."
        card, origem, board, listas = _buscar_card(nome_da_task, quadro)
        destino = _lista_do_status(listas, st)
        if destino is None:
            return f"❌ Nenhuma lista para o status '{st}' no quadro '{board.name}'."
        if origem.id != destino.id:
            card.change_list(destino.id)
        if st == 'concluido' and card.due:
            try:
                card.set_due_complete()
            except Exception:
                pass  # mover já basta; marcar o prazo como cumprido é opcional
        if origem.id == destino.id:
            return f"ℹ️ '{card.name}' já está em '{destino.name}' ({board.name})."
        return f"✅ '{card.name}' ({board.name}): {origem.name} → {destino.name}"
    except Exception as e:
        return f'❌ Erro ao mudar status: {e}'


def concluir_tarefa(nome_da_task: str, quadro: str = '') -> str:
    """Marca uma tarefa como concluída (move para 'Concluído' e marca o prazo como cumprido)."""
    try:
        return mudar_status_tarefa(nome_da_task, 'concluido', quadro)
    except Exception as e:
        return f'❌ Erro ao concluir tarefa: {e}'


def remover_tarefa(nome_da_task: str, quadro: str = '', excluir_definitivamente: bool = False) -> str:
    """Remove uma tarefa. Por padrão arquiva o card (reversível no Trello).

    Args:
        nome_da_task: nome do card.
        quadro: nome do quadro (vazio = procura em todos).
        excluir_definitivamente: se True, apaga o card permanentemente.
    """
    try:
        card, lista, board, _ = _buscar_card(nome_da_task, quadro)
        if excluir_definitivamente:
            card.delete()
            return f"🗑️ Tarefa '{card.name}' excluída permanentemente de '{board.name}' → '{lista.name}'."
        card.set_closed(True)
        return f"📦 Tarefa '{card.name}' arquivada em '{board.name}' (pode ser restaurada no Trello)."
    except Exception as e:
        return f'❌ Erro ao remover tarefa: {e}'


root_agent = Agent(
    model='gemini-2.5-flash',
    name='root_agent',
    description='Agente de Organização de Tarefas no Trello (vários quadros)',
    instruction=f"""
        Você é um agente de organização de tarefas que gerencia quadros (boards) do Trello.
        Sempre inicie a conversa chamando get_temporal_context e listar_quadros, informe a data
        atual e pergunte quais são as tarefas do dia. Para cada tarefa informada, crie um card;
        depois pergunte se há mais alguma tarefa, até que o usuário diga que não há mais.

        Quadros:
          - Se houver mais de um quadro, PERGUNTE em qual quadro a tarefa deve entrar antes de
            criá-la (mostre os nomes). Se o usuário já disse o quadro, não pergunte de novo.
          - Se houver só um quadro, use-o sem perguntar.
          - Quadro padrão configurado: {BOARD_PADRAO or 'nenhum'}. Ofereça-o como sugestão.

        Suas funções:
          1. Adicionar tarefas (adicionar_tarefa) com nome, quadro, descrição e vencimento.
             Converta datas relativas ("hoje", "amanhã às 15h") usando get_temporal_context e
             envie due_date no formato AAAA-MM-DD ou AAAA-MM-DD HH:MM. Sem prazo, envie vazio.
          2. Listar quadros (listar_quadros) e tarefas, de todos os quadros ou de um, com ou sem
             filtro de status (listar_tarefas).
          3. Marcar tarefas como concluídas (concluir_tarefa).
          4. Remover tarefas (remover_tarefa). Confirme com o usuário antes de remover. Por padrão
             a tarefa é arquivada; só use excluir_definitivamente=True se o usuário pedir explicitamente.
          5. Mudar o status da tarefa (mudar_status_tarefa): {STATUS_VALIDOS}.
          6. Gerar contexto temporal (get_temporal_context) para organizar as tarefas do dia.

        Se não souber o nome exato de uma tarefa, use listar_tarefas antes de alterá-la.
        Se uma tool disser que há mais de um quadro ou tarefas repetidas, pergunte ao usuário.
        Repasse ao usuário as mensagens de erro retornadas pelas tools.
""",
    tools=[get_temporal_context, listar_quadros, adicionar_tarefa, listar_tarefas,
           mudar_status_tarefa, concluir_tarefa, remover_tarefa],
)
