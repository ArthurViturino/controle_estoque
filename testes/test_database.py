import sqlite3
import unittest
import database

class TestDatabase(unittest.TestCase):

    def setUp(self):
        self.conexao = sqlite3.connect(":memory:")
        self.conexao.execute("PRAGMA foreign_keys = ON")

        database.conexao = self.conexao
        database.cursor = self.conexao.cursor()

        database.criar_tabelas()

    def tearDown(self):
        self.conexao.close()
        database.conexao = None
        database.cursor = None

    def test_cadastrar_produto(self):
        codigo_produto = database.cadastrar_produto(
            "Notebook", 10, 3500.00, "Informática"
        )

        self.assertEqual("1.1", codigo_produto)

        database.cursor.execute("""
            SELECT nome, quantidade, preco, ativo
            FROM produtos
            WHERE codigo_produto = ?
        """, (codigo_produto,))

        produto = database.cursor.fetchone()

        self.assertIsNotNone(produto)
        self.assertEqual(
            ("Notebook", 10, 3500.00, database.PRODUTO_ATIVO),
            produto
        )

    def test_impedir_produto_duplicado(self):
        codigo_produto = database.cadastrar_produto(
            "Notebook", 5, 3000.00, "Informática"
        )

        with self.assertRaises(ValueError):
            database.cadastrar_produto(
                "Notebook", 5, 3000.00, "Informática"
            )

        database.cursor.execute("""
            SELECT nome, quantidade, preco, ativo
            FROM produtos
            WHERE codigo_produto = ?
        """, (codigo_produto,))
        produto = database.cursor.fetchone()
        self.assertIsNotNone(produto)

        self.assertEqual(
            ("Notebook", 5, 3000.00, database.PRODUTO_ATIVO),
            produto
        )

    def test_excluir_produto(self):
        codigo_produto = database.cadastrar_produto(
            "Mouse", 15, 50.00, "Informática"
        )
        database.cursor.execute("""
            SELECT id
            FROM produtos
            WHERE codigo_produto = ?
        """, (codigo_produto,))
        produto = database.cursor.fetchone()

        database.excluir_produto(produto[0])

        database.cursor.execute("""
            SELECT ativo
            FROM produtos
            WHERE id = ?
        """, (produto[0],))
        produto = database.cursor.fetchone()
        self.assertIsNotNone(produto)
        self.assertEqual(database.PRODUTO_INATIVO, produto[0])

    def test_reativar_produto(self):
        codigo_produto = database.cadastrar_produto(
            "Teclado", 20, 100.00, "Informática"
        )
        database.cursor.execute("""
            SELECT id, categoria_id, ativo 
            FROM produtos 
            WHERE codigo_produto = ?
        """, (codigo_produto,))
        produto = database.cursor.fetchone()
        produto_id = produto[0]
        categoria_id_original = produto[1]

        database.excluir_produto(produto_id)

        database.cursor.execute("""
            SELECT ativo, categoria_id
            FROM produtos
            WHERE id = ?
        """, (produto_id,))
        produto = database.cursor.fetchone()
        self.assertIsNotNone(produto)
        self.assertEqual(database.PRODUTO_INATIVO, produto[0])
        self.assertEqual(categoria_id_original, produto[1])

        codigo_produto_reativado = database.cadastrar_produto(
            "Teclado", 20, 100.00, "Informática"
        )

        self.assertEqual(codigo_produto, codigo_produto_reativado)

        database.cursor.execute("""
            SELECT ativo, categoria_id
            FROM produtos
            WHERE id = ?
        """, (produto_id,))
        produto = database.cursor.fetchone()
        self.assertIsNotNone(produto)
        self.assertEqual(database.PRODUTO_ATIVO, produto[0])
        self.assertEqual(categoria_id_original, produto[1])

    def test_registrar_entrada(self):
        codigo_produto = database.cadastrar_produto(
            "Monitor", 10, 800.00, "Informática"
        )
        database.cursor.execute("""
            SELECT id, ativo
            FROM produtos
            WHERE codigo_produto = ?
        """, (codigo_produto,))
        produto = database.cursor.fetchone()
        self.assertIsNotNone(produto)
        self.assertEqual(database.PRODUTO_ATIVO, produto[1])
        produto_id = produto[0]

        database.registrar_entrada_db(produto_id, 5)

        database.cursor.execute("""
            SELECT id, quantidade, tipo_movimentacao
            FROM movimentacoes
            WHERE produto_id = ?
        """, (produto_id,))

        movimentacao = database.cursor.fetchone()
        self.assertIsNotNone(movimentacao)
        self.assertEqual(5, movimentacao[1])
        self.assertEqual("entrada", movimentacao[2])

        database.cursor.execute("""
            SELECT id, quantidade
            FROM produtos
            WHERE id = ?
        """, (produto_id,))

        produto = database.cursor.fetchone()
        self.assertIsNotNone(produto)
        self.assertEqual(15, produto[1])

    def test_registrar_saida(self):
        codigo_produto = database.cadastrar_produto(
            "Impressora", 8, 1200.00, "Informática"
        )
        database.cursor.execute("""
            SELECT id, ativo
            FROM produtos
            WHERE codigo_produto = ?
        """, (codigo_produto,))
        produto = database.cursor.fetchone()
        self.assertIsNotNone(produto)
        self.assertEqual(database.PRODUTO_ATIVO, produto[1])
        produto_id = produto[0]

        database.registrar_saida_db(produto_id, 3)

        database.cursor.execute("""
            SELECT id, quantidade, tipo_movimentacao
            FROM movimentacoes
            WHERE produto_id = ?
        """, (produto_id,))

        movimentacao = database.cursor.fetchone()
        self.assertIsNotNone(movimentacao)
        self.assertEqual(3, movimentacao[1])
        self.assertEqual("saida", movimentacao[2])

        database.cursor.execute("""
            SELECT id, quantidade
            FROM produtos
            WHERE id = ?
        """, (produto_id,))

        produto = database.cursor.fetchone()
        self.assertIsNotNone(produto)
        self.assertEqual(5, produto[1])

    def test_impedir_saida_maior_que_estoque(self):
        codigo_produto = database.cadastrar_produto(
            "Scanner", 4, 600.00, "Informática"
        )
        database.cursor.execute("""
            SELECT id, quantidade, ativo
            FROM produtos
            WHERE codigo_produto = ?
        """, (codigo_produto,))
        produto = database.cursor.fetchone()
        self.assertIsNotNone(produto)
        self.assertEqual(database.PRODUTO_ATIVO, produto[2])
        produto_id = produto[0]

        with self.assertRaises(ValueError):
            database.registrar_saida_db(produto_id, 5)

        database.cursor.execute("""
            SELECT id, quantidade, ativo
            FROM produtos
            WHERE id = ?
        """, (produto_id,))
        produto = database.cursor.fetchone()
        self.assertIsNotNone(produto)
        self.assertEqual(4, produto[1])

        database.cursor.execute("""
            SELECT id, quantidade, tipo_movimentacao
            FROM movimentacoes
            WHERE produto_id = ?
        """, (produto_id,))

        movimentacao = database.cursor.fetchone()
        self.assertIsNone(movimentacao)

    def test_impedir_saida_quantidade_invalida(self):
        codigo_produto = database.cadastrar_produto(
            "Scanner", 4, 600.00, "Informática"
        )
        database.cursor.execute("""
            SELECT id, quantidade, ativo
            FROM produtos
            WHERE codigo_produto = ?
        """, (codigo_produto,))
        produto = database.cursor.fetchone()
        self.assertIsNotNone(produto)
        self.assertEqual(database.PRODUTO_ATIVO, produto[2])
        produto_id = produto[0]

        with self.assertRaises(ValueError):
            database.registrar_saida_db(produto_id, -1)
        with self.assertRaises(ValueError):
            database.registrar_saida_db(produto_id, 0)

        database.cursor.execute("""
            SELECT id, quantidade, ativo
            FROM produtos
            WHERE id = ?
        """, (produto_id,))
        produto = database.cursor.fetchone()
        self.assertIsNotNone(produto)
        self.assertEqual(4, produto[1])

        database.cursor.execute("""
            SELECT id, quantidade, tipo_movimentacao
            FROM movimentacoes
            WHERE produto_id = ?
        """, (produto_id,))
        movimentacao = database.cursor.fetchone()
        self.assertIsNone(movimentacao)

    def test_impedir_entrada_quantidade_invalida(self):
        codigo_produto = database.cadastrar_produto(
            "Scanner", 4, 600.00, "Informática"
        )
        database.cursor.execute("""
            SELECT id, quantidade, ativo
            FROM produtos
            WHERE codigo_produto = ?
        """, (codigo_produto,))
        produto = database.cursor.fetchone()
        self.assertIsNotNone(produto)
        self.assertEqual(database.PRODUTO_ATIVO, produto[2])
        produto_id = produto[0]

        with self.assertRaises(ValueError):
            database.registrar_entrada_db(produto_id, -1)
        with self.assertRaises(ValueError):
            database.registrar_entrada_db(produto_id, 0)

        database.cursor.execute("""
            SELECT id, quantidade, ativo
            FROM produtos
            WHERE id = ?
        """, (produto_id,))
        produto = database.cursor.fetchone()
        self.assertIsNotNone(produto)
        self.assertEqual(4, produto[1])

        database.cursor.execute("""
            SELECT id
            FROM movimentacoes
            WHERE produto_id = ?
        """, (produto_id,))
        movimentacao = database.cursor.fetchone()
        self.assertIsNone(movimentacao)

    def test_consulta_produtos(self):
        database.cadastrar_produto("Notebook", 10, 3500.00, "Informática")
        database.cadastrar_produto("Mouse", 15, 50.00, "Informática")
        database.cadastrar_produto("Teclado", 20, 100.00, "Informática")

        produtos = database.consulta_produtos()
        self.assertEqual(3, len(produtos))

        nomes_produtos = [produto["nome"] for produto in produtos]
        self.assertIn("Notebook", nomes_produtos)
        self.assertIn("Mouse", nomes_produtos)
        self.assertIn("Teclado", nomes_produtos)

        produto_notebook = next(
            produto for produto in produtos
            if produto["nome"] == "Notebook"
        )
        database.excluir_produto(produto_notebook["id"])
        
        produtos = database.consulta_produtos()
        self.assertEqual(2, len(produtos))
        nomes_produtos = [produto["nome"] for produto in produtos]
        self.assertNotIn("Notebook", nomes_produtos)

    def test_fechar_conexao(self):
        database.fechar_conexao()

        self.assertIsNone(database.conexao)
        self.assertIsNone(database.cursor)

        with self.assertRaises(sqlite3.ProgrammingError):
            self.conexao.execute("SELECT 1")

    def test_cadastrar_produto_dados_invalidos(self):
        casos_invalidos = [
            ("quantidade negativa", "Produto quantidade negativa", -1, 10.00),
            ("preco zero", "Produto preco zero", 1, 0),
            ("preco negativo", "Produto preco negativo", 1, -10.00),
            ("preco NaN", "Produto preco NaN", 1, float("nan")),
            ("preco infinito", "Produto preco infinito", 1, float("inf")),
        ]

        for caso, nome, quantidade, preco in casos_invalidos:
            with self.subTest(caso=caso):
                with self.assertRaises(ValueError):
                    database.cadastrar_produto(
                        nome, quantidade, preco, "Categoria"
                    )

                database.cursor.execute("""
                    SELECT COUNT(*)
                    FROM produtos
                    WHERE nome = ?
                """, (nome,))
                self.assertEqual(0, database.cursor.fetchone()[0])

    def test_gerar_codigos_produto(self):
        codigo_primeiro = database.cadastrar_produto(
            "Produto A", 1, 10.00, "Informática"
        )
        codigo_segundo = database.cadastrar_produto(
            "Produto B", 1, 10.00, "Informática"
        )
        codigo_outra_categoria = database.cadastrar_produto(
            "Produto C", 1, 10.00, "Papelaria"
        )

        database.cursor.execute("""
            SELECT id, nome
            FROM categorias
            WHERE nome IN (?, ?)
        """, ("Informática", "Papelaria"))
        categorias = {
            nome: categoria_id
            for categoria_id, nome in database.cursor.fetchall()
        }

        self.assertEqual(f"{categorias['Informática']}.1", codigo_primeiro)
        self.assertEqual(f"{categorias['Informática']}.2", codigo_segundo)
        self.assertEqual(
            f"{categorias['Papelaria']}.1",
            codigo_outra_categoria
        )

    def test_impedir_movimentacao_produto_inexistente(self):
        produto_id_inexistente = 999

        with self.assertRaises(ValueError):
            database.registrar_entrada_db(produto_id_inexistente, 1)
        with self.assertRaises(ValueError):
            database.registrar_saida_db(produto_id_inexistente, 1)

        database.cursor.execute("SELECT COUNT(*) FROM movimentacoes")
        self.assertEqual(0, database.cursor.fetchone()[0])

    def test_preservar_historico_apos_excluir_produto(self):
        codigo_produto = database.cadastrar_produto(
            "Webcam", 5, 150.00, "Informática"
        )
        database.cursor.execute("""
            SELECT id
            FROM produtos
            WHERE codigo_produto = ?
        """, (codigo_produto,))
        produto_id = database.cursor.fetchone()[0]

        database.registrar_entrada_db(produto_id, 2)
        database.excluir_produto(produto_id)

        database.cursor.execute("""
            SELECT ativo
            FROM produtos
            WHERE id = ?
        """, (produto_id,))
        self.assertEqual(database.PRODUTO_INATIVO, database.cursor.fetchone()[0])
        self.assertNotIn(
            produto_id,
            [produto["id"] for produto in database.consulta_produtos()]
        )

        database.cursor.execute("""
            SELECT quantidade, tipo_movimentacao
            FROM movimentacoes
            WHERE produto_id = ?
        """, (produto_id,))
        self.assertEqual([(2, "entrada")], database.cursor.fetchall())