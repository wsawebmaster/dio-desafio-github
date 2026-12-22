import base64
import hashlib
import hmac
import os
import sqlite3
import tempfile
import time

from dotenv import load_dotenv


load_dotenv()

PASSWORD_HASH_ALGORITHM = os.getenv(
    "PASSWORD_HASH_ALGORITHM", "pbkdf2_sha256"
)
if PASSWORD_HASH_ALGORITHM != "pbkdf2_sha256":
    raise ValueError(
        f"Algoritmo de hash não suportado: {PASSWORD_HASH_ALGORITHM}"
    )

MIN_PASSWORD_HASH_ITERATIONS = 600_000
MAX_PASSWORD_HASH_ITERATIONS = 2_000_000
MIN_PASSWORD_SALT_BYTES = 16
MAX_PASSWORD_SALT_BYTES = 64


def _ler_inteiro_config(nome, padrao, minimo, maximo):
    valor_texto = os.getenv(nome, str(padrao))
    try:
        valor = int(valor_texto)
    except ValueError as erro:
        raise ValueError(f"{nome} deve ser um número inteiro.") from erro

    if not minimo <= valor <= maximo:
        raise ValueError(
            f"{nome} deve estar entre {minimo} e {maximo}."
        )
    return valor


PASSWORD_HASH_ITERATIONS = _ler_inteiro_config(
    "PASSWORD_HASH_ITERATIONS",
    600_000,
    MIN_PASSWORD_HASH_ITERATIONS,
    MAX_PASSWORD_HASH_ITERATIONS,
)
PASSWORD_SALT_BYTES = _ler_inteiro_config(
    "PASSWORD_SALT_BYTES",
    16,
    MIN_PASSWORD_SALT_BYTES,
    MAX_PASSWORD_SALT_BYTES,
)
MAX_TENTATIVAS_LOGIN = _ler_inteiro_config("MAX_TENTATIVAS_LOGIN", 5, 1, 20)
BLOQUEIO_LOGIN_SEGUNDOS = _ler_inteiro_config(
    "BLOQUEIO_LOGIN_SEGUNDOS", 900, 60, 86_400
)


def gerar_password_hash(senha):
    if not isinstance(senha, str) or not senha:
        raise ValueError("A senha deve ser uma string não vazia.")

    salt = os.urandom(PASSWORD_SALT_BYTES)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        senha.encode("utf-8"),
        salt,
        PASSWORD_HASH_ITERATIONS,
    )
    salt_codificado = base64.b64encode(salt).decode("ascii")
    digest_codificado = base64.b64encode(digest).decode("ascii")

    return (
        f"{PASSWORD_HASH_ALGORITHM}${PASSWORD_HASH_ITERATIONS}"
        f"${salt_codificado}${digest_codificado}"
    )


def verificar_password_hash(senha, password_hash):
    if not isinstance(senha, str) or not isinstance(password_hash, str):
        return False

    try:
        senha_bytes = senha.encode("utf-8")
        algoritmo, iteracoes, salt_codificado, digest_codificado = (
            password_hash.split("$", 3)
        )
        iteracoes_armazenadas = int(iteracoes)
        if (
            algoritmo != PASSWORD_HASH_ALGORITHM
            or not MIN_PASSWORD_HASH_ITERATIONS
            <= iteracoes_armazenadas
            <= MAX_PASSWORD_HASH_ITERATIONS
        ):
            return False

        salt = base64.b64decode(salt_codificado, validate=True)
        digest_esperado = base64.b64decode(digest_codificado, validate=True)
        if not MIN_PASSWORD_SALT_BYTES <= len(salt) <= MAX_PASSWORD_SALT_BYTES:
            return False
        if len(digest_esperado) != 32:
            return False
    except (AttributeError, TypeError, ValueError):
        return False

    digest_calculado = hashlib.pbkdf2_hmac(
        "sha256",
        senha_bytes,
        salt,
        iteracoes_armazenadas,
    )
    return hmac.compare_digest(digest_calculado, digest_esperado)


def _gerar_hash_ficticio():
    # Salt e digest aleatórios: nenhuma senha conhecida corresponde a este hash.
    salt = base64.b64encode(os.urandom(PASSWORD_SALT_BYTES)).decode("ascii")
    digest = base64.b64encode(os.urandom(32)).decode("ascii")
    return (
        f"{PASSWORD_HASH_ALGORITHM}${PASSWORD_HASH_ITERATIONS}${salt}${digest}"
    )


_HASH_FICTICIO = _gerar_hash_ficticio()


def criar_tabela(db_path="usuarios.db"):
    conn = sqlite3.connect(db_path)
    try:
        with conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS usuarios ("
                "usuario TEXT PRIMARY KEY NOT NULL, "
                "password_hash TEXT NOT NULL)"
            )
            conn.execute(
                "CREATE TABLE IF NOT EXISTS tentativas_login ("
                "usuario TEXT PRIMARY KEY NOT NULL, "
                "tentativas INTEGER NOT NULL, "
                "ultima_tentativa REAL NOT NULL)"
            )
    finally:
        conn.close()


def cadastrar_usuario(usuario, senha, db_path="usuarios.db"):
    if not isinstance(usuario, str) or not usuario:
        raise ValueError("O usuário deve ser uma string não vazia.")

    password_hash = gerar_password_hash(senha)
    conn = sqlite3.connect(db_path)
    try:
        with conn:
            conn.execute(
                "INSERT INTO usuarios (usuario, password_hash) VALUES (?, ?)",
                (usuario, password_hash),
            )
    except sqlite3.IntegrityError as erro:
        raise ValueError("Usuário já cadastrado.") from erro
    finally:
        conn.close()


def _registrar_tentativa(usuario, db_path):
    """Conta a tentativa e retorna False se o usuário estiver bloqueado."""
    agora = time.time()
    conn = sqlite3.connect(db_path)
    try:
        with conn:
            # Trava a escrita antes de ler, para que tentativas simultâneas
            # não passem do limite.
            conn.execute("BEGIN IMMEDIATE")
            conn.execute(
                "DELETE FROM tentativas_login WHERE ultima_tentativa <= ?",
                (agora - BLOQUEIO_LOGIN_SEGUNDOS,),
            )
            registro = conn.execute(
                "SELECT tentativas FROM tentativas_login WHERE usuario = ?",
                (usuario,),
            ).fetchone()
            tentativas = 0 if registro is None else registro[0]
            if tentativas >= MAX_TENTATIVAS_LOGIN:
                return False
            conn.execute(
                "INSERT OR REPLACE INTO tentativas_login "
                "(usuario, tentativas, ultima_tentativa) VALUES (?, ?, ?)",
                (usuario, tentativas + 1, agora),
            )
            return True
    finally:
        conn.close()


def _limpar_tentativas(usuario, db_path):
    conn = sqlite3.connect(db_path)
    try:
        with conn:
            conn.execute(
                "DELETE FROM tentativas_login WHERE usuario = ?", (usuario,)
            )
    finally:
        conn.close()


def fazer_login(usuario, senha, db_path="usuarios.db"):
    if not isinstance(usuario, str) or not usuario:
        return False
    try:
        usuario.encode("utf-8")
    except UnicodeEncodeError:
        return False

    # Vale também para usuários inexistentes: o bloqueio não revela quem existe.
    if not _registrar_tentativa(usuario, db_path):
        return False

    conn = sqlite3.connect(db_path)
    try:
        resultado = conn.execute(
            "SELECT password_hash FROM usuarios WHERE usuario = ? LIMIT 1",
            (usuario,),
        ).fetchone()
    finally:
        conn.close()

    # Sem usuário, verifica um hash fictício para gastar o mesmo tempo e não
    # revelar quais usuários existem.
    password_hash = _HASH_FICTICIO if resultado is None else resultado[0]
    senha_correta = verificar_password_hash(senha, password_hash)
    permitido = resultado is not None and senha_correta
    if permitido:
        _limpar_tentativas(usuario, db_path)
    return permitido


def _demonstrar():
    # Banco temporário: a demonstração não deixa arquivos no projeto.
    with tempfile.TemporaryDirectory() as pasta:
        db_path = os.path.join(pasta, "usuarios.db")
        criar_tabela(db_path)
        cadastrar_usuario("ana", "senha-de-teste", db_path)

        testes = [
            ("Senha correta", "ana", "senha-de-teste"),
            ("Senha errada", "ana", "outra-senha"),
            ("Usuário inexistente", "bob", "outra-senha"),
            ("SQL injection no usuário", "' OR '1'='1", "outra-senha"),
            ("SQL injection na senha", "ana", "' OR '1'='1"),
        ]
        for descricao, usuario, senha in testes:
            permitido = fazer_login(usuario, senha, db_path)
            print(f"{descricao}: {'permitido' if permitido else 'negado'}")

        cadastrar_usuario("bia", "senha-da-bia", db_path)
        for _ in range(MAX_TENTATIVAS_LOGIN):
            fazer_login("bia", "outra-senha", db_path)
        permitido = fazer_login("bia", "senha-da-bia", db_path)
        print(
            f"Senha correta após {MAX_TENTATIVAS_LOGIN} erros: "
            f"{'permitido' if permitido else 'negado (bloqueado)'}"
        )


if __name__ == "__main__":
    _demonstrar()
