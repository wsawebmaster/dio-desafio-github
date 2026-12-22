"""Testes do login: injeção, hash de senha, bloqueio e configuração."""

import os
import sqlite3
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest import mock

import app
import app_vulneravel

SENHA = "senha-de-teste"
ENTRADAS_MALICIOSAS = [
    "' OR '1'='1",
    "ana' --",
    "ana'; DROP TABLE usuarios; --",
    "' UNION SELECT 'x' --",
]


class BaseComBanco(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.db = os.path.join(pasta.name, "teste.db")
        app.criar_tabela(self.db)
        app.cadastrar_usuario("ana", SENHA, self.db)

    def login(self, usuario, senha):
        return app.fazer_login(usuario, senha, self.db)

    def errar(self, vezes, usuario="ana"):
        for _ in range(vezes):
            self.assertFalse(self.login(usuario, "errada"))


class TesteInjecao(BaseComBanco):
    def test_codigo_vulneravel_aceita_o_ataque(self):
        conn = app_vulneravel.criar_banco()
        self.addCleanup(conn.close)
        self.assertTrue(
            app_vulneravel.fazer_login(conn, "ana", ENTRADAS_MALICIOSAS[0])
        )

    def test_ataque_negado_nos_dois_campos(self):
        for entrada in ENTRADAS_MALICIOSAS:
            with self.subTest(entrada=entrada):
                self.assertFalse(self.login(entrada, SENHA))
                self.assertFalse(self.login("ana", entrada))

    def test_cadastro_grava_o_ataque_como_dado(self):
        app.cadastrar_usuario(ENTRADAS_MALICIOSAS[2], SENHA, self.db)
        conn = sqlite3.connect(self.db)
        self.addCleanup(conn.close)
        nomes = {n for (n,) in conn.execute("SELECT usuario FROM usuarios")}
        self.assertEqual(nomes, {"ana", ENTRADAS_MALICIOSAS[2]})


class TesteLogin(BaseComBanco):
    def test_somente_a_senha_certa_entra(self):
        self.assertTrue(self.login("ana", SENHA))
        self.assertFalse(self.login("ana", "errada"))
        self.assertFalse(self.login("bob", SENHA))

    def test_entrada_invalida_e_negada_sem_erro(self):
        for invalida in ("", None, 123, "\ud800"):
            with self.subTest(invalida=ascii(invalida)):
                self.assertFalse(self.login(invalida, SENHA))
                self.assertFalse(app.verificar_password_hash(
                    invalida, app._HASH_FICTICIO
                ))
        self.assertFalse(self.login("ana", "\ud800"))

    def test_senha_nao_fica_em_texto_puro(self):
        with open(self.db, "rb") as arquivo:
            self.assertNotIn(SENHA.encode(), arquivo.read())

    def test_mesma_senha_gera_hashes_diferentes(self):
        self.assertNotEqual(
            app.gerar_password_hash(SENHA), app.gerar_password_hash(SENHA)
        )


class TesteBloqueio(BaseComBanco):
    def test_bloqueia_ate_a_senha_certa(self):
        app.cadastrar_usuario("bia", SENHA, self.db)
        self.errar(app.MAX_TENTATIVAS_LOGIN)
        self.assertFalse(self.login("ana", SENHA))
        self.assertTrue(self.login("bia", SENHA))

    def test_login_certo_zera_a_contagem(self):
        for _ in range(2):
            self.errar(app.MAX_TENTATIVAS_LOGIN - 1)
            self.assertTrue(self.login("ana", SENHA))

    def test_bloqueio_expira(self):
        self.errar(app.MAX_TENTATIVAS_LOGIN)
        depois = time.time() + app.BLOQUEIO_LOGIN_SEGUNDOS + 1
        with mock.patch.object(app.time, "time", return_value=depois):
            self.assertTrue(self.login("ana", SENHA))

    def test_tentativas_simultaneas_respeitam_o_limite(self):
        with mock.patch.object(
            app, "verificar_password_hash", return_value=False
        ) as verificar:
            with ThreadPoolExecutor(4) as executor:
                list(executor.map(lambda _: self.login("ana", "x"), range(20)))
        self.assertEqual(verificar.call_count, app.MAX_TENTATIVAS_LOGIN)


class TesteConfiguracao(unittest.TestCase):
    def ler(self, valor):
        with mock.patch.dict(os.environ, {"OPCAO_TESTE": valor}):
            return app._ler_inteiro_config("OPCAO_TESTE", 5, 1, 20)

    def test_aceita_valor_dentro_dos_limites(self):
        self.assertEqual(self.ler("10"), 10)

    def test_recusa_valor_fora_dos_limites_ou_invalido(self):
        for valor in ("0", "21", "abc"):
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                self.ler(valor)


if __name__ == "__main__":
    unittest.main()
