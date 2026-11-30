# Bibliotecas.
import sqlite3
import json
import hashlib
import os
from datetime import datetime
SINCRONIZACAO_REALIZADA = "sincronizacao_realizada"
CONTINUAR_DADOS_ANTIGOS = "continuar_dados_antigos"
ENCERRAR_SISTEMA = "encerrar_sistema"
PRIMEIRA_SINCRONIZACAO = "primeira_sincronizacao"
RECUPERACAO_DISPONIVEL = "recuperacao_disponivel"
PRIMEIRA_EXECUCAO = "primeira_execucao"
RECUPERACAO_INDISPONIVEL = "recuperacao_indisponivel"
PRODUTO_ATIVO = 1
PRODUTO_INATIVO = 0

conexao = None
cursor = None

# Carregamento dos dados do arquivo JSON.
def carregar_dados_json():
    with open("estoque.json", "r", encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    return dados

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
            codigo_produto TEXT UNIQUE,
            ativo INTEGER NOT NULL DEFAULT 1,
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

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sincronizacao(
            id_sincronizacao INTEGER PRIMARY KEY AUTOINCREMENT,
            hash_anterior TEXT,
            data_ultima_atualizacao TEXT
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

    if "codigo_produto" not in colunas_produtos:
        cursor.execute("""
            ALTER TABLE produtos
            ADD COLUMN codigo_produto TEXT
        """)

    cursor.execute("PRAGMA table_info(sincronizacao)")
    colunas_sincronizacao = cursor.fetchall()

    chave_primaria_correta = any(
        coluna[1] == "id_sincronizacao" and coluna[5] == 1
        for coluna in colunas_sincronizacao
    )

    if not chave_primaria_correta:
        cursor.execute("""
            CREATE TABLE sincronizacao_nova (
                id_sincronizacao INTEGER PRIMARY KEY AUTOINCREMENT,
                hash_anterior TEXT,
                data_ultima_atualizacao TEXT
            )
        """)

        cursor.execute("""
            INSERT INTO sincronizacao_nova (
                hash_anterior,
                data_ultima_atualizacao
            )
            SELECT
                hash_anterior,
                data_ultima_atualizacao
            FROM sincronizacao
        """)

        cursor.execute("DROP TABLE sincronizacao")

        cursor.execute("""
            ALTER TABLE sincronizacao_nova
            RENAME TO sincronizacao
        """)

    conexao.commit()

# Inicialização do banco de dados.
def inicializar_banco():
    global conexao, cursor
    conexao = sqlite3.connect("estoque.db")
    cursor = conexao.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")
    criar_tabelas()
    atualizar_estrutura_banco()

def conectar_banco_existente():
    global conexao, cursor
    if not os.path.exists("estoque.db"):
        raise FileNotFoundError("O banco de dados não existe.")
    conexao = sqlite3.connect("file:estoque.db?mode=rw", uri=True)
    cursor = conexao.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")

# Processamento e inserção dos produtos do arquivo JSON.
def processar_produtos():
    try:
        produtos = carregar_dados_json()
        for produto in produtos:
            nome = produto["nome"]
            categoria = produto["categoria"]

            cursor.execute(
                "SELECT id FROM categorias WHERE nome = ?",
                (categoria,)
            )
            categoria_encontrada = cursor.fetchone()

            if categoria_encontrada:
                produto["categoria_id"] = categoria_encontrada[0]
            else:
                cursor.execute(
                    "INSERT INTO categorias (nome) VALUES (?)",
                    (categoria,)
                )
                produto["categoria_id"] = cursor.lastrowid

            cursor.execute(
                "SELECT id, quantidade, preco, ativo FROM produtos WHERE nome = ?",
                (nome,)
            )
            produto_encontrado = cursor.fetchone()

            if produto_encontrado:
                ativo = produto_encontrado[3]
                if ativo == PRODUTO_INATIVO:
                    cursor.execute(
                        "UPDATE produtos SET ativo = ? WHERE id = ?",
                        (PRODUTO_ATIVO, produto_encontrado[0])
                    )
                    print(f"Produto '{nome}' reativado com sucesso.")
                if (produto["quantidade"]  != produto_encontrado[1]) or (produto["preco"] != produto_encontrado[2]):
                    cursor.execute(
                        """
                        UPDATE produtos
                        SET quantidade = ?, preco = ?
                        WHERE id = ?
                        """,
                        (
                            produto["quantidade"],
                            produto["preco"],
                            produto_encontrado[0]
                        )
                    )
                    print(f"Produto '{nome}' atualizado com sucesso.")
                else:
                    print(f"Produto '{nome}' já está atualizado.")
            else:
                cursor.execute(
                    "SELECT proximo_numero FROM categorias WHERE id = ?",
                    (produto["categoria_id"],)
                )
                proximo_numero = cursor.fetchone()[0]
                produto["codigo_produto"] = f"{produto['categoria_id']}.{proximo_numero}"
                cursor.execute(
                    "UPDATE categorias SET proximo_numero = ? WHERE id = ?",
                    (proximo_numero + 1, produto["categoria_id"])
                )
                cursor.execute(
                    """
                    INSERT INTO produtos (nome, quantidade, preco, categoria_id, codigo_produto)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        produto["nome"],
                        produto["quantidade"],
                        produto["preco"],
                        produto["categoria_id"],
                        produto["codigo_produto"],
                    )
                )
                print(f"Produto '{nome}' adicionado ao banco de dados com sucesso.")
        cursor.execute(
            "SELECT id, nome, ativo from produtos"
        )
        produtos_banco = cursor.fetchall()
        for produto_banco in produtos_banco:
            id_produto_banco = produto_banco[0]
            nome_produto_banco = produto_banco[1]
            ativo_produto_banco = produto_banco[2]

            if not any(produto["nome"] == nome_produto_banco for produto in produtos):
                if ativo_produto_banco == PRODUTO_ATIVO:
                    cursor.execute(
                        "UPDATE produtos SET ativo = ? WHERE id = ?",
                        (PRODUTO_INATIVO, id_produto_banco)
                    )
                    print(f"Produto '{nome_produto_banco}' desativado com sucesso.")
        conexao.commit()

    except Exception as e:
        print(f"Erro ao processar produtos: {e}")
        conexao.rollback()
        raise

# Sincronização do banco
def sincronizar_banco():
    try:
        dados_atuais = carregar_dados_json()

        dados_serializados = json.dumps(
            dados_atuais,
            ensure_ascii=False,
            sort_keys=True
        )

        dados_bytes = dados_serializados.encode("utf-8")
        hash_atual = hashlib.sha256(dados_bytes).hexdigest()

        cursor.execute("""
            SELECT id_sincronizacao, hash_anterior
            FROM sincronizacao
            """)
        ultima_sincronizacao = cursor.fetchone()

        if ultima_sincronizacao is None:
            print("Nenhuma sincronização anterior encontrada.")
            return PRIMEIRA_SINCRONIZACAO

        elif hash_atual == ultima_sincronizacao[1]:
            print("O banco de dados já está atualizado. Não há alterações para sincronizar.")
            return SINCRONIZACAO_REALIZADA
        else:
            print("Foram encontradas alterações no estoque.json")
            processar_produtos()

            data_atual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            cursor.execute(
                """
                UPDATE sincronizacao
                set hash_anterior = ?, data_ultima_atualizacao = ?
                WHERE id_sincronizacao = ?
                """,
                (hash_atual, data_atual, ultima_sincronizacao[0])
            )

            conexao.commit()
            print("Banco de dados atualizado com sucesso.")
            return SINCRONIZACAO_REALIZADA

    except Exception as e:
        print(f"Erro ao sincronizar banco de dados: {e}")
        conexao.rollback()
        raise

# Verificação de versão.
def verificar_sincronizacao():
    try:
        dados_atuais = carregar_dados_json()
        dados_serializados = json.dumps(
            dados_atuais,
            ensure_ascii=False,
            sort_keys=True
        )
        dados_bytes = dados_serializados.encode("utf-8")
        hash_atual = hashlib.sha256(dados_bytes).hexdigest()

        cursor.execute("SELECT hash_anterior, data_ultima_atualizacao FROM sincronizacao")
        ultima_sincronizacao = cursor.fetchone()
        respostas_positivas = ["s", "sim", "ss"]
        respostas_negativas = ["n", "não", "nao", "nn"]
        if ultima_sincronizacao is None:
            resposta_sincronizacao = input("É a primeira sincronização do sistema, Deseja sincronizar os dados? (s/n): ")

            while resposta_sincronizacao.strip().lower() not in respostas_positivas and resposta_sincronizacao.strip().lower() not in respostas_negativas:
                print("Digite uma opção válida.")
                resposta_sincronizacao = input("É a primeira sincronização do sistema, Deseja sincronizar os dados? (s/n): ")

            if resposta_sincronizacao.strip().lower() in respostas_positivas:
                processar_produtos()
                data_atual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                cursor.execute(
                    """
                    INSERT INTO sincronizacao (hash_anterior, data_ultima_atualizacao)
                    VALUES (?, ?)
                    """,
                    (hash_atual, data_atual)
                )
                conexao.commit()
                return SINCRONIZACAO_REALIZADA
            elif resposta_sincronizacao.strip().lower() in respostas_negativas:
                print("Sincronização cancelada.")
                return ENCERRAR_SISTEMA
        else:
            if hash_atual != ultima_sincronizacao[0]:
                resposta_sincronizacao = input("Você deseja atualizar o banco de dados? (s/n):")
                while resposta_sincronizacao.strip().lower() not in respostas_positivas and resposta_sincronizacao.strip().lower() not in respostas_negativas:
                    print("Digite uma opção válida.")
                    resposta_sincronizacao = input("Você deseja atualizar o banco de dados? (s/n):")

                if resposta_sincronizacao.strip().lower() in respostas_positivas:
                    return sincronizar_banco()
                elif resposta_sincronizacao.strip().lower() in respostas_negativas:
                    print("Sincronização cancelada.")
                    continuar_sistema = input("Deseja continuar usando os dados antigos do SQL? (s/n):")

                    while continuar_sistema.strip().lower() not in respostas_positivas and continuar_sistema.strip().lower() not in respostas_negativas:
                        print("Digite uma opção válida.")
                        continuar_sistema = input("Deseja continuar usando os dados antigos do SQL? (s/n):")

                    if continuar_sistema.strip().lower() in respostas_positivas:
                        print(f"O sistema continuará utilizando dados do SQL, a data da última atualização é {ultima_sincronizacao[1]}.")
                        return CONTINUAR_DADOS_ANTIGOS
                    elif continuar_sistema.strip().lower() in respostas_negativas:
                        print("Você optou por não continuar utilizando os dados antigos, o sistema vai ser encerrado.")
                        return ENCERRAR_SISTEMA
            else:
                print("Hashes iguais: Nenhuma alteração será feita.")
                return SINCRONIZACAO_REALIZADA

    except Exception as e:
        print(f"Erro ao verificar sincronização: {e}")
        conexao.rollback()
        raise

# Recuperação de emergência.
def verificar_recuperacao_estoque():
    cursor.execute("""
        SELECT hash_anterior, data_ultima_atualizacao
        FROM sincronizacao
    """)
    ultima_sincronizacao = cursor.fetchone()
    if ultima_sincronizacao is None:
        return PRIMEIRA_EXECUCAO

    if (
        ultima_sincronizacao[0] is not None
        and ultima_sincronizacao[0] != ""
        and ultima_sincronizacao[1] is not None
        and ultima_sincronizacao[1] != ""
    ):
        print(f"Última sincronização realizada em: {ultima_sincronizacao[1]}")
        print("Caso queira recuperar o estoque, você pode restaurar o arquivo estoque.json")

        cursor.execute("""
            SELECT COUNT(id) 
            FROM produtos
            WHERE ativo = ?
        """, (PRODUTO_ATIVO,))
        contagem_produtos = cursor.fetchone()[0]
        return RECUPERACAO_DISPONIVEL if contagem_produtos > 0 else RECUPERACAO_INDISPONIVEL
    return RECUPERACAO_INDISPONIVEL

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