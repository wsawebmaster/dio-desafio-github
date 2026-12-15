"""Assistente de configuração do Trello (automatiza os Passos 3 a 5 do readme.md).

Uso (a partir da raiz do projeto):
    python agenttaskmanager/setup_trello.py
    python agenttaskmanager/setup_trello.py --expiration 30days --scope read,write --no-browser

O script:
  1. Lê (ou pede) a TRELLO_API_KEY obtida no Passo 2;
  2. Monta a URL de autorização e a abre no navegador (Passos 3 e 4);
  3. Pede o token exibido pelo Trello (Passo 5) e o valida na API;
  4. Lista os boards acessíveis e grava as credenciais em agenttaskmanager/.env.
"""
import argparse
import getpass
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path

from dotenv import dotenv_values, set_key

ENV_PATH = Path(__file__).resolve().parent / '.env'
AUTH_URL = 'https://trello.com/1/authorize'
API_URL = 'https://api.trello.com/1'
EXPIRATIONS = ('1hour', '1day', '30days', 'never')
SCOPES = {'read', 'write', 'account'}


def montar_url_autorizacao(api_key: str, nome_app: str, scope: str, expiration: str) -> str:
    params = {
        'expiration': expiration,
        'name': nome_app,
        'scope': scope,
        'response_type': 'token',
        'key': api_key,
    }
    return f'{AUTH_URL}?{urllib.parse.urlencode(params, safe=",")}'


def _get(caminho: str, api_key: str, token: str, **params):
    query = urllib.parse.urlencode({'key': api_key, 'token': token, **params})
    with urllib.request.urlopen(f'{API_URL}{caminho}?{query}', timeout=15) as resp:
        return json.load(resp)


def validar_credenciais(api_key: str, token: str) -> tuple[dict, list]:
    """Retorna (membro, boards) ou lança RuntimeError se a key/token forem inválidos."""
    try:
        membro = _get('/members/me', api_key, token, fields='username,fullName')
        boards = _get('/members/me/boards', api_key, token, filter='open', fields='name')
    except urllib.error.HTTPError as e:
        detalhe = e.read().decode(errors='ignore').strip()
        raise RuntimeError(f'Trello respondeu HTTP {e.code}: {detalhe or e.reason}') from e
    except urllib.error.URLError as e:
        raise RuntimeError(f'Falha de conexão com o Trello: {e.reason}') from e
    return membro, boards


def _parse_args():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--name', default='AppDio', help='Nome do app exibido na autorização (Passo 1).')
    p.add_argument('--scope', default='read,write', help='Escopos separados por vírgula: read,write,account.')
    p.add_argument('--expiration', default='never', choices=EXPIRATIONS, help='Validade do token.')
    p.add_argument('--no-browser', action='store_true', help='Apenas mostra a URL, sem abrir o navegador.')
    args = p.parse_args()
    invalidos = set(args.scope.split(',')) - SCOPES
    if invalidos:
        p.error(f"escopo(s) inválido(s): {', '.join(sorted(invalidos))}. Use: {', '.join(sorted(SCOPES))}")
    return args


def main() -> int:
    args = _parse_args()
    atual = dotenv_values(ENV_PATH) if ENV_PATH.exists() else {}

    def valor_existente(chave):
        v = (atual.get(chave) or '').strip()
        return '' if not v or v.startswith(('sua-', 'seu-')) else v

    print('=== Configuração do Trello ===\n')

    # Passo 2: API Key / Secret
    api_key = valor_existente('TRELLO_API_KEY')
    if api_key:
        print(f'API Key encontrada no .env: {api_key[:6]}…')
    else:
        print('Obtenha a API Key em https://trello.com/power-ups/admin/ (Passos 1 e 2 do readme).')
        api_key = input('Cole sua TRELLO_API_KEY: ').strip()
    if not api_key:
        print('❌ API Key é obrigatória.')
        return 1
    api_secret = valor_existente('TRELLO_API_SECRET') or getpass.getpass(
        'Cole seu TRELLO_API_SECRET (opcional, Enter para pular): ').strip()

    # Passos 3 e 4: URL de autorização
    url = montar_url_autorizacao(api_key, args.name, args.scope, args.expiration)
    print('\nAbra a URL abaixo, revise as permissões e clique em "Permitir":\n')
    print(f'  {url}\n')
    if not args.no_browser:
        webbrowser.open(url)

    # Passo 5: token
    token = getpass.getpass('Cole o token exibido pelo Trello: ').strip()
    if not token:
        print('❌ Token é obrigatório.')
        return 1

    print('\nValidando credenciais…')
    try:
        membro, boards = validar_credenciais(api_key, token)
    except RuntimeError as e:
        print(f'❌ {e}')
        return 1
    print(f"✅ Autenticado como {membro.get('fullName')} (@{membro.get('username')}).")

    nomes = [b['name'] for b in boards]
    print('Boards acessíveis: ' + (', '.join(nomes) if nomes else 'nenhum'))
    print('O agente trabalha com todos os quadros. Um quadro padrão é opcional: sem ele, '
          'quando houver mais de um, o agente pergunta em qual a tarefa entra.')
    board_atual = (atual.get('TRELLO_BOARD_NAME') or '').strip()
    dica = f"Enter mantém '{board_atual}', '-' remove" if board_atual else 'Enter para nenhum'
    resposta = input(f'Quadro padrão ({dica}): ').strip()
    board = '' if resposta == '-' else (resposta or board_atual)
    if board and board.lower() not in (n.lower() for n in nomes):
        print(f"⚠️  O quadro '{board}' não existe ainda. Crie-o com as listas "
              "'A Fazer', 'Em Andamento' e 'Concluído' antes de usar o agente.")

    ENV_PATH.touch(mode=0o600, exist_ok=True)
    for chave, valor in (('TRELLO_API_KEY', api_key), ('TRELLO_API_SECRET', api_secret),
                         ('TRELLO_TOKEN', token)):
        if valor:
            set_key(str(ENV_PATH), chave, valor, quote_mode='never')
    set_key(str(ENV_PATH), 'TRELLO_BOARD_NAME', board, quote_mode='never')
    print(f'\n✅ Credenciais salvas em {ENV_PATH}')
    if not valor_existente('GOOGLE_API_KEY'):
        print('ℹ️  Lembre-se de definir GOOGLE_API_KEY no .env para o agente (Gemini).')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print('\nCancelado.')
        sys.exit(130)
