# Bibliotecas.
import math
import os
import sqlite3
from pathlib import Path

from utils import normalizar_texto

DIRETORIO_PROJETO = os.path.dirname(os.path.abspath(__file__))
CAMINHO_BANCO = os.path.join(DIRETORIO_PROJETO, "estoque.db")


PRODUTO_ATIVO = 1
PRODUTO_INATIVO = 0

conexao = None
cursor = None

# Criação de tabelas.
def criar_tabelas():
    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categorias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL UNIQUE,
            proximo_numero INTEGER NOT NULL DEFAULT 1
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            quantidade INTEGER NOT NULL CHECK (quantidade >= 0),
            preco REAL NOT NULL CHECK (preco > 0),
            categoria_id INTEGER NOT NULL,
            codigo_produto TEXT NOT NULL UNIQUE,
            ativo INTEGER NOT NULL DEFAULT 1 CHECK (ativo IN (0, 1)),
            FOREIGN KEY (categoria_id) REFERENCES categorias (id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS movimentacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            produto_id INTEGER NOT NULL,
            quantidade INTEGER NOT NULL CHECK (quantidade > 0),
            tipo_movimentacao TEXT NOT NULL CHECK (
                tipo_movimentacao IN ('entrada', 'saida')
            ),
            data_movimentacao DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (produto_id) REFERENCES produtos (id)
        )
    """)

def atualizar_estrutura_banco():
    cursor.execute("PRAGMA table_info(categorias)")
    colunas_categorias = [coluna[1] for coluna in cursor.fetchall()]

    if "proximo_numero" not in colunas_categorias:
        cursor.execute("""
            ALTER TABLE categorias
            ADD COLUMN proximo_numero INTEGER NOT NULL DEFAULT 1
        """)

    cursor.execute("PRAGMA table_info(produtos)")
    colunas_produtos = [coluna[1] for coluna in cursor.fetchall()]

    if "ativo" not in colunas_produtos:
        cursor.execute("""
            ALTER TABLE produtos
            ADD COLUMN ativo INTEGER NOT NULL DEFAULT 1
        """)

    conexao.commit()

# Inicialização do banco de dados.
def inicializar_banco():
    global conexao, cursor
    conexao = sqlite3.connect(CAMINHO_BANCO)
    cursor = conexao.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")
    criar_tabelas()
    atualizar_estrutura_banco()

def conectar_banco_existente():
    global conexao, cursor

    if not os.path.exists(CAMINHO_BANCO):
        raise FileNotFoundError("O banco de dados não existe.")
    
    uri_banco = f"{Path(CAMINHO_BANCO).as_uri()}?mode=rw"
    conexao = sqlite3.connect(uri_banco, uri=True)
    cursor = conexao.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")
    atualizar_estrutura_banco()

# Cadastro de produtos.
def cadastrar_produto(nome, quantidade, preco, categoria):
    if not isinstance(nome, str):
        raise ValueError("O nome do produto deve ser uma string.")
    if not nome.strip():
        raise ValueError("O nome do produto não pode ser vazio ou apenas espaços em branco.")

    if not isinstance(categoria, str):
        raise ValueError("O nome da categoria deve ser uma string.")
    if not categoria.strip():
        raise ValueError("O nome da categoria não pode ser vazio ou apenas espaços em branco.")

    if not isinstance(quantidade, int) or isinstance(quantidade, bool):
        raise ValueError("A quantidade deve ser um número inteiro.")
    if not isinstance(preco, (int, float)) or isinstance(preco, bool):
        raise ValueError("O preço deve ser um número.")

    if quantidade < 0:
        raise ValueError("A quantidade não pode ser negativa.")
    if not math.isfinite(preco):
        raise ValueError("O preço deve ser um número finito.")
    if preco <= 0:
        raise ValueError("O preço deve ser maior que zero.")

    try:
        cursor.execute("""
            SELECT id, nome, codigo_produto, ativo 
            FROM produtos 
        """)

        produto_existente = cursor.fetchall()
        for produto in produto_existente:
            produto_id, produto_nome, codigo_produto, ativo = produto
            if normalizar_texto(produto_nome) == normalizar_texto(nome):
                if ativo == PRODUTO_ATIVO:
                    raise ValueError("Produto já cadastrado e ativo.")
                else:
                    cursor.execute("""
                        UPDATE produtos
                        SET ativo = ?, nome = ?, quantidade = ?, preco = ?
                        WHERE id = ?
                    """, (PRODUTO_ATIVO, nome, quantidade, preco, produto_id))
                    conexao.commit()
                    return codigo_produto

        cursor.execute("""
            SELECT id, nome, proximo_numero
            FROM categorias
            """)

        categorias = cursor.fetchall()
        categoria_encontrada = None

        for cat in categorias:
            categoria_id, categoria_nome, proximo_numero = cat
            if normalizar_texto(categoria_nome) == normalizar_texto(categoria):
                categoria_encontrada = (categoria_id, proximo_numero)
                break

        if categoria_encontrada:
            categoria_id, proximo_numero = categoria_encontrada
            codigo_produto = f"{categoria_id}.{proximo_numero}"

            cursor.execute("""
                INSERT INTO produtos (nome, quantidade, preco, categoria_id, codigo_produto)
                VALUES (?, ?, ?, ?, ?)
                """, (nome, quantidade, preco, categoria_id, codigo_produto))

            cursor.execute("""
                UPDATE categorias
                SET proximo_numero = proximo_numero + 1
                WHERE id = ?
                """, (categoria_id,))
            conexao.commit()
            return codigo_produto
        
        else:
            cursor.execute("""
                INSERT INTO categorias (nome, proximo_numero)
                VALUES (?, ?)
            """, (categoria, 1))

            categoria_id = cursor.lastrowid
            codigo_produto = f"{categoria_id}.1"

            cursor.execute("""
                INSERT INTO produtos (nome, quantidade, preco, categoria_id, codigo_produto)
                VALUES (?, ?, ?, ?, ?)
            """, (nome, quantidade, preco, categoria_id, codigo_produto))

            cursor.execute("""
                UPDATE categorias
                SET proximo_numero = proximo_numero + 1
                WHERE id = ?
            """, (categoria_id,))
            conexao.commit()
        return codigo_produto

    except Exception:
        conexao.rollback()
        raise

# Consulta de produtos.
def consulta_produtos():
    cursor.execute("""
        SELECT
            produtos.id,
            produtos.nome,
            produtos.quantidade,
            produtos.preco,
            produtos.codigo_produto,
            categorias.nome AS categoria
        FROM produtos
        INNER JOIN categorias
            ON produtos.categoria_id = categorias.id
        WHERE produtos.ativo = ?
    """, (PRODUTO_ATIVO,))

    resultados = cursor.fetchall()
    produtos = []

    for registro in resultados:
        produto = {
            "id": registro[0],
            "nome": registro[1],
            "quantidade": registro[2],
            "preco": registro[3],
            "codigo_produto": registro[4],
            "categoria": registro[5]
        }

        produtos.append(produto)
    return produtos

# Consulta de categorias.
def consulta_categoria(nome):
    cursor.execute("SELECT nome FROM categorias")

    categorias = cursor.fetchall()

    for categoria in categorias:
        if normalizar_texto(categoria[0]) == normalizar_texto(nome):
            return categoria[0]

    return None

# Registro de entrada de produtos.
def registrar_entrada_db(produto_id, quantidade):

    quantidade = int(quantidade)
    if quantidade <= 0:
        raise ValueError("A quantidade deve ser um número positivo.")
    try:
        cursor.execute("""
            UPDATE produtos
            SET quantidade = quantidade + ?
            WHERE id = ? AND ativo = ?
        """, (quantidade, produto_id, PRODUTO_ATIVO))
        
        if cursor.rowcount == 0:
            raise ValueError("Produto não encontrado ou inativo.")
        
        cursor.execute("""
            INSERT INTO movimentacoes (produto_id, quantidade, tipo_movimentacao)
            VALUES (?, ?, 'entrada')
        """, (produto_id, quantidade))

    except Exception:
        conexao.rollback()
        raise

    conexao.commit()

# Registro de saída de produtos.
def registrar_saida_db(produto_id, quantidade):
    quantidade = int(quantidade)
    if quantidade <= 0:
        raise ValueError("A quantidade deve ser um número positivo.")
    try:
        cursor.execute("""
            UPDATE produtos
            SET quantidade = quantidade - ?
            WHERE id = ? AND ativo = ? AND quantidade >= ?
        """, (quantidade, produto_id, PRODUTO_ATIVO, quantidade))
        
        if cursor.rowcount == 0:
            raise ValueError("Produto não encontrado, inativo ou quantidade insuficiente.")
        
        cursor.execute("""
            INSERT INTO movimentacoes (produto_id, quantidade, tipo_movimentacao)
            VALUES (?, ?, 'saida')
        """, (produto_id, quantidade))

    except Exception:
        conexao.rollback()
        raise

    conexao.commit()

# Exclusão de produtos.
def excluir_produto(produto_id):
    try:
        cursor.execute("""
            UPDATE produtos
            SET ativo = ?
            WHERE id = ? AND ativo = ?
        """, (PRODUTO_INATIVO, produto_id, PRODUTO_ATIVO))
        
        if cursor.rowcount == 0:
            raise ValueError("Produto não encontrado ou já inativo.")
        
    except Exception:
        conexao.rollback()
        raise

    conexao.commit()

# Fechar conexão com o banco de dados.
def fechar_conexao():
    global conexao, cursor

    if conexao is not None:
        conexao.close()
        conexao = None
        cursor = None