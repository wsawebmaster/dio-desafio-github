"""ATENÇÃO: código vulnerável de propósito, só para estudo em laboratório.

Não use em produção. A versão corrigida está em agent/app.py.
"""

import sqlite3


def criar_banco():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE usuarios (usuario TEXT, senha TEXT)")
    conn.execute("INSERT INTO usuarios VALUES ('ana', 'senha-de-teste')")
    return conn


def fazer_login(conn, usuario, senha):
    # FALHA: o texto digitado vira parte do comando SQL.
    query = (
        f"SELECT * FROM usuarios WHERE usuario = '{usuario}' "
        f"AND senha = '{senha}'"
    )
    return conn.execute(query).fetchone() is not None


if __name__ == "__main__":
    conn = criar_banco()
    testes = [
        ("Senha correta", "ana", "senha-de-teste"),
        ("Senha errada", "ana", "outra-senha"),
        ("SQL injection", "ana", "' OR '1'='1"),
    ]
    for descricao, usuario, senha in testes:
        permitido = fazer_login(conn, usuario, senha)
        print(f"{descricao}: {'permitido' if permitido else 'negado'}")
    conn.close()
