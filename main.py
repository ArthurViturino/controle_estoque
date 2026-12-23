# v1.9 - Sistema de Controle de Estoque em Python.

# Bibliotecas e importações.
import math
import os
import sqlite3

from utils import normalizar_texto

from database import (
    CAMINHO_BANCO,
    inicializar_banco,
    conectar_banco_existente,
    consulta_produtos,
    consulta_categoria,
    cadastrar_produto as cadastrar_produto_db,
    excluir_produto as excluir_produto_db,
    registrar_entrada_db,
    registrar_saida_db,
    fechar_conexao,
)

# Menu principal do sistema.
def exibir_menu():

    print("\n" + "=== Sistema de Controle de Estoque ===".center(69))

    print("0 - Encerrar o sistema")
    print("1 - Visualizar Estoque Atual")
    print("2 - Registrar Entrada de Produto")
    print("3 - Registrar Saída de Produto")
    print("4 - Gerenciar Produtos")

    opcao_usuario = input("Escolha uma opção: ")

    return opcao_usuario

# Submenu de visualização do estoque.
def menu_visualizacao():
    while True:
        print("\n" + "=== Visualizar Estoque ===".center(69))
        print("0 - Voltar ao menu principal")
        print("1 - Visualizar todos os produtos")
        print("2 - Filtrar por categoria")

        opcao = input("Escolha uma opção: ")

        if opcao == "0":
            print("[INFO] Voltando ao menu principal...")
            return False

        elif opcao == "1":
            visualizar_estoque()

        elif opcao == "2":
            menu_categorias()

        else:
            print("[ERRO] Opção inválida. Por favor, escolha uma opção válida.")

# Submenu de gerenciamento de produtos.
def gerenciamento_produtos():
    while True:
        print("\n" + "=== Gerenciamento de Produtos ===".center(69))
        print("0 - Voltar ao menu principal")
        print("1 - Cadastrar novo produto")
        print("2 - Excluir produto")
        print("3 - Pesquisar produto")

        opcao = input("Escolha uma opção: ")

        if opcao == "0":
            print("[INFO] Voltando ao menu principal...")
            return False

        elif opcao == "1":
            cadastrar_produto()

        elif opcao == "2":
            excluir_produto()

        elif opcao == "3":
            pesquisar_produto()

        else:
            print("[ERRO] Opção inválida. Por favor, escolha uma opção válida.")

# Menu principal, opção 1 - Visualizar estoque.
def visualizar_estoque(produtos=None):
    if produtos is None:
        produtos = consulta_produtos()

    print("\n" + "=== Estoque Atual ===".center(69))
    print()

    if not produtos:
        print("[INFO] Não há produtos cadastrados no estoque.".center(69))
        return

    largura_codigo = 8
    largura_nome = 20
    largura_categoria = 20
    largura_preco = 15
    largura_total = 15

    print(
        f"{'Código':<{largura_codigo}} | "
        f"{'Produto':<{largura_nome}} | "
        f"{'Quantidade':^12} | "
        f"{'Preço unitário':>{largura_preco}} | "
        f"{'Categoria':<{largura_categoria}} | "
        f"{'Valor Total':>{largura_total}}"
    )
    print(
        f"{'-' * largura_codigo}-+-{'-' * largura_nome}-+-"
        f"{'-' * 12}-+-{'-' * largura_preco}-+-"
        f"{'-' * largura_categoria}-+-{'-' * largura_total}"
    )

    valor_total_estoque = 0

    for produto in produtos:
        preco_formatado = f"R$ {produto['preco']:.2f}"
        valor_total_produto = produto['quantidade'] * produto['preco']
        valor_total_formatado = f"R$ {valor_total_produto:.2f}"
        print(
            f"{str(produto.get('codigo_produto', '-')):<{largura_codigo}} | "
            f"{produto['nome']:<{largura_nome}} | "
            f"{produto['quantidade']:^12} | "
            f"{preco_formatado:>{largura_preco}} | "
            f"{produto['categoria']:<{largura_categoria}} | "
            f"{valor_total_formatado:>{largura_total}}"
        )
        valor_total_estoque += valor_total_produto

    print(
        f"{'-' * largura_codigo}-+-{'-' * largura_nome}-+-"
        f"{'-' * 12}-+-{'-' * largura_preco}-+-"
        f"{'-' * largura_categoria}-+-{'-' * largura_total}"
    )
    print(f"Valor total do estoque: R$ {valor_total_estoque:.2f}")

# Menu principal, opção 2 - Registrar entrada de produto.
def registrar_entrada():
    print("\n" + "=== Registrar Entrada de Produto ===".center(69))

    while True:
        nome_produto = input("Digite o nome do produto (ou 0 para voltar): ").strip()

        if nome_produto == "0":
            print("[CANCELADO] Operação cancelada. Voltando ao menu principal...")
            return
        produtos = consulta_produtos()

        produto_encontrado = None
        for produto in produtos:
            if normalizar_texto(produto["nome"]) == normalizar_texto(nome_produto):
                produto_encontrado = produto
                break

        if produto_encontrado is None:
            print("[ERRO] Produto não encontrado.")
            continue

        while True:
            try:
                quantidade_entrada = int(input("Digite a quantidade de entrada (ou 0 para voltar): "))
            except ValueError:
                print("[ERRO] Digite um número inteiro válido.")
                continue

            if quantidade_entrada == 0:
                print("[CANCELADO] Operação cancelada. Voltando ao menu principal...")
                return

            if quantidade_entrada <= 0:
                print("[ERRO] A quantidade deve ser maior que zero.")
                continue
            break

        registrar_entrada_db(produto_encontrado["id"], quantidade_entrada)
        print("[SUCESSO] Quantidade atualizada com sucesso.")
        break

# Menu principal, opção 3 - Registrar saída de produto.
def registrar_saida():
    print("\n" + "=== Registrar Saída de Produto ===".center(69))

    while True:
        nome_produto = input("Digite o nome do produto (ou 0 para voltar): ").strip()

        if nome_produto == "0":
            print("[CANCELADO] Operação cancelada. Voltando ao menu principal...")
            return
        produtos = consulta_produtos()

        produto_encontrado = None
        for produto in produtos:
            if normalizar_texto(produto["nome"]) == normalizar_texto(nome_produto):
                produto_encontrado = produto
                break

        if produto_encontrado is None:
            print("[ERRO] Produto não encontrado.")
            continue

        while True:
            try:
                quantidade_saida = int(input("Digite a quantidade de saída (ou 0 para voltar): "))
            except ValueError:
                print("[ERRO] Digite um número inteiro válido.")
                continue

            if quantidade_saida == 0:
                print("[CANCELADO] Operação cancelada. Voltando ao menu principal...")
                return

            if quantidade_saida <= 0:
                print("[ERRO] A quantidade deve ser maior que zero.")
                continue

            if quantidade_saida > produto_encontrado["quantidade"]:
                print("[ERRO] Quantidade insuficiente em estoque.")
                continue
            break

        registrar_saida_db(produto_encontrado["id"], quantidade_saida)
        print("[SUCESSO] Quantidade atualizada com sucesso.")
        break

# Filtrar por categoria.
def menu_categorias():
    produtos = consulta_produtos()
    if not produtos:
        print("\n" + "=== Categorias ===".center(69))
        print("[INFO] Não existem categorias cadastradas.".center(69))
        return False

    categorias_produtos = []

    for produto in produtos:
        categoria = produto["categoria"]

        if normalizar_texto(categoria) not in [
        normalizar_texto(cat) for cat in categorias_produtos
        ]:
            categorias_produtos.append(categoria)

    while True:
        print("\n" + "=== Categorias ===".center(69))
        print("0 - Voltar ao menu de visualização")

        for indice, categoria in enumerate(categorias_produtos, start=1):
            print(f"{indice:>3} - {categoria}")

        try:
            opcao_categoria = int(input("Escolha uma categoria: "))
        except ValueError:
            print("[ERRO] Digite um número válido.")
            continue

        if opcao_categoria == 0:
            print("[INFO] Voltando ao menu de visualização...")
            return False

        if opcao_categoria < 1 or opcao_categoria > len(categorias_produtos):
            print("[ERRO] Escolha uma categoria válida.")
            continue

        categoria_escolhida = categorias_produtos[opcao_categoria - 1]
        break

    produtos_filtrados = []

    for produto in produtos:
        if normalizar_texto(produto["categoria"]) == normalizar_texto(categoria_escolhida):
            produtos_filtrados.append(produto)

    visualizar_estoque(produtos_filtrados)
    return False

# Submenu de cadastro de produto.
def cadastrar_produto():
    produtos = consulta_produtos()

    print("\n" + "=== Cadastrar Novo Produto ===".center(69))

    while True:
        nome_cadastro = input("Digite o nome do produto (ou 0 para voltar): ").strip()

        if nome_cadastro == "0":
            print("[CANCELADO] Cadastro cancelado. Voltando ao menu de gerenciamento...")
            return

        elif not nome_cadastro:
            print("[ERRO] Preencha o nome do produto.")
            continue

        produto_existente = False
        for produto in produtos:
            if normalizar_texto(produto["nome"]) == normalizar_texto(nome_cadastro):
                produto_existente = True
                break
            
        if produto_existente is True:
            print("[ERRO] Produto já cadastrado.")
            continue
        break

    while True:
        try:
            quantidade_cadastro = int(input("Digite a quantidade do produto: "))
        except ValueError:
            print("[ERRO] Digite um número inteiro válido.")
            continue

        if quantidade_cadastro < 0:
            print("[ERRO] A quantidade não pode ser negativa.")
            continue
        break

    while True:
        try:
            preco_cadastro = float(input("Digite o preço do produto: "))
        except ValueError:
            print("[ERRO] Digite um número válido.")
            continue

        if not math.isfinite(preco_cadastro):
            print("[ERRO] O preço deve ser um número finito.")
            continue

        if preco_cadastro <= 0:
            print("[ERRO] O preço não pode ser zero ou negativo.")
            continue
        break

    while True:
        categoria_cadastro = input("Digite a categoria do produto: ").strip()
        if not categoria_cadastro:
            print("[ERRO] Preencha a categoria do produto.")
            continue

        categoria_existente = consulta_categoria(categoria_cadastro)

        if categoria_existente:
            categoria_cadastro = categoria_existente
            print(
                "[INFO] Categoria já cadastrada. "
                f"Utilizando categoria existente: {categoria_cadastro}"
            )
        break

    novo_produto = {
        "nome": nome_cadastro,
        "quantidade": quantidade_cadastro,
        "preco": preco_cadastro,
        "categoria": categoria_cadastro
    }

    print("\n" + "=== Confirmação de Cadastro ===".center(69))
    print(f"{'Nome':<12}: {novo_produto['nome']}")
    print(f"{'Quantidade':<12}: {novo_produto['quantidade']}")
    print(f"{'Preço':<12}: R$ {novo_produto['preco']:.2f}")
    print(f"{'Categoria':<12}: {novo_produto['categoria']}")
    print()
    print("0 - Confirmar cadastro")
    print("1 - Cancelar e voltar")

    while True:
        try:
            opcao_confirmacao = int(input("Escolha uma opção: "))
        except ValueError:
            print("[ERRO] Digite um número válido.")
            continue
        if opcao_confirmacao not in [0, 1]:
            print("[ERRO] Escolha uma opção válida.")
            continue

        if opcao_confirmacao == 0:
            codigo_produto = cadastrar_produto_db(
                novo_produto["nome"],
                novo_produto["quantidade"],
                novo_produto["preco"],
                novo_produto["categoria"]
            )
            print(f"[SUCESSO] Produto cadastrado ou reativado com sucesso! Código: {codigo_produto}")

        elif opcao_confirmacao == 1:
            print("[CANCELADO] Cadastro cancelado.")
            return
        break

# Submenu de exclusão de produto.
def excluir_produto():
    produtos = consulta_produtos()
    print("\n" + "=== Excluir Produto ===".center(69))
    print()

    if not produtos:
        print("[INFO] Não há produtos cadastrados para excluir.")
        return False

    categorias_produtos = []
    categorias_normalizadas = set()

    for produto in produtos:
        categoria = produto["categoria"]
        categoria_normalizada = normalizar_texto(categoria)

        if categoria_normalizada not in categorias_normalizadas:
            categorias_produtos.append(categoria)
            categorias_normalizadas.add(categoria_normalizada)

    while True:
        print("=== Categorias ===".center(69))
        print()
        print("0 - Voltar ao menu de gerenciamento")

        for indice, categoria in enumerate(categorias_produtos, start=1):
            print(f"{indice:>3} - {categoria}")

        try:
            opcao_categoria = int(input("Escolha uma categoria: "))
        except ValueError:
            print("[ERRO] Digite um número válido.")
            continue

        if opcao_categoria == 0:
            print("[INFO] Voltando ao menu de gerenciamento...")
            return False

        if opcao_categoria < 1 or opcao_categoria > len(categorias_produtos):
            print("[ERRO] Escolha uma categoria válida.")
            continue

        categoria_selecionada = categorias_produtos[opcao_categoria - 1]
        produtos_categoria = [
            produto
            for produto in produtos
            if normalizar_texto(produto["categoria"])
            == normalizar_texto(categoria_selecionada)
        ]

        while True:
            print("\n" + "=== Produtos da Categoria ===".center(69))
            print()

            for indice, produto in enumerate(produtos_categoria, start=1):
                print(f"{indice:>3} - {produto['nome']}")
            print("0 - Voltar")

            try:
                opcao_exclusao = int(input("Escolha um produto para excluir: "))
            except ValueError:
                print("[ERRO] Digite um número válido.")
                continue

            if opcao_exclusao == 0:
                print("[INFO] Voltando à seleção de categorias...")
                break

            if opcao_exclusao < 1 or opcao_exclusao > len(produtos_categoria):
                print("[ERRO] Escolha um produto válido.")
                continue

            produto_selecionado_exclusao = produtos_categoria[opcao_exclusao - 1]

            print("\n" + "=== Confirmação de Exclusão ===".center(69))
            print(f"{'Código':<12}: {produto_selecionado_exclusao['codigo_produto']}")
            print(f"{'Nome':<12}: {produto_selecionado_exclusao['nome']}")
            print(f"{'Quantidade':<12}: {produto_selecionado_exclusao['quantidade']}")
            print(f"{'Preço':<12}: R$ {produto_selecionado_exclusao['preco']:.2f}")
            print(f"{'Categoria':<12}: {produto_selecionado_exclusao['categoria']}")
            print()
            print("0 - Confirmar exclusão")
            print("1 - Cancelar e voltar")

            while True:
                try:
                    opcao_confirmacao_exclusao = int(input("Escolha uma opção: "))
                except ValueError:
                    print("[ERRO] Digite um número válido.")
                    continue

                if opcao_confirmacao_exclusao not in [0, 1]:
                    print("[ERRO] Escolha uma opção válida.")
                    continue

                if opcao_confirmacao_exclusao == 0:
                    excluir_produto_db(produto_selecionado_exclusao["id"])
                    print("[SUCESSO] Produto excluído com sucesso.")
                    return False

                print("[CANCELADO] Exclusão cancelada.")
                return False

# Submenu de pesquisa de produto.
def pesquisar_produto():
    produtos = consulta_produtos()
    print("\n" + "=== Pesquisar Produto ===".center(69))
    print()

    while True:
        print("0 - Voltar ao menu de gerenciamento")
        print("1 - Pesquisar produto por nome")
        print("2 - Pesquisar produto por categoria")
        print("3 - Pesquisar produto por código")

        opcao_pesquisa = input("Escolha uma opção: ")

        if opcao_pesquisa == "0":
            print("[INFO] Voltando ao menu de gerenciamento...")
            return False

        elif opcao_pesquisa == "1":
            pesquisar_produto_por_nome(produtos)

        elif opcao_pesquisa == "2":
            pesquisar_produto_por_categoria(produtos)

        elif opcao_pesquisa == "3":
            pesquisar_produto_por_codigo(produtos)

        else:
            print("[ERRO] Opção inválida. Por favor, escolha uma opção válida.")

# Por nome.
def pesquisar_produto_por_nome(produtos):
    while True:
        nome_pesquisa = normalizar_texto(input("Digite o nome do produto para pesquisar (ou 0 para voltar): "))

        if nome_pesquisa == "0":
            print("[CANCELADO] Pesquisa cancelada. Voltando ao menu de pesquisa.")
            return

        if not nome_pesquisa:
            print("[ERRO] Preencha o nome do produto.")
            continue

        produtos_encontrados = []

        for produto in produtos:
            if nome_pesquisa in normalizar_texto(produto["nome"]):
                produtos_encontrados.append(produto)

        if produtos_encontrados:
            print("\n" + "=== Produtos Encontrados ===".center(69))
            for produto in produtos_encontrados:
                print(f"{'Código':<12}: {produto['codigo_produto']}")
                print(f"{'Nome':<12}: {produto['nome']}")
                print(f"{'Quantidade':<12}: {produto['quantidade']}")
                print(f"{'Preço':<12}: R$ {produto['preco']:.2f}")
                print(f"{'Categoria':<12}: {produto['categoria']}")
                print("-" * 69)
        else:
            print("[INFO] Nenhum produto encontrado com esse nome.")

# Por categoria.
def pesquisar_produto_por_categoria(produtos):

    categorias_produtos = []

    for produto in produtos:
        categoria = produto["categoria"]

        if normalizar_texto(categoria) not in [
            normalizar_texto(cat) for cat in categorias_produtos
        ]:
            categorias_produtos.append(categoria)

    while True:
        print("\n" + "=== Pesquisar por Categoria ===".center(69))
        print()
        print("0 - Voltar ao menu de pesquisa")
        for indice, categoria in enumerate(categorias_produtos, start=1):
            print(f"{indice:>3} - {categoria}")
        opcao_categoria = input("Escolha uma opção: ")

        if opcao_categoria == "0":
            print("[INFO] Voltando ao menu de pesquisa.")
            return

        try:
            opcao_categoria = int(opcao_categoria)
            if 1 <= opcao_categoria <= len(categorias_produtos):
                categoria_selecionada = categorias_produtos[opcao_categoria - 1]
                pesquisar_produto_por_categoria_especifica(produtos, categoria_selecionada)
            else:
                print("[ERRO] Opção inválida. Por favor, escolha uma opção válida.")
        except ValueError:
            print("[ERRO] Opção inválida. Por favor, escolha uma opção válida.")

def pesquisar_produto_por_categoria_especifica(produtos, categoria):
    produtos_encontrados = []

    for produto in produtos:
        if normalizar_texto(produto["categoria"]) == normalizar_texto(categoria):
            produtos_encontrados.append(produto)

    if produtos_encontrados:
        print("\n" + f"=== Produtos na Categoria: {categoria} ===".center(69) + "\n")
        for indice, produto in enumerate(produtos_encontrados, start=1):
            print(f"{indice:>3} - {produto['nome']}")

        while True:
            opcao_produto = input("Escolha um produto para visualizar detalhes (ou 0 para voltar): ")

            if opcao_produto == "0":
                print("[INFO] Voltando às categorias.")
                return

            try:
                opcao_produto = int(opcao_produto)

                if 1 <= opcao_produto <= len(produtos_encontrados):
                    produto_selecionado = produtos_encontrados[opcao_produto - 1]
                    print("\n" + "=== Detalhes do Produto ===".center(69) + "\n")
                    print(f"{'Código':<12}: {produto_selecionado['codigo_produto']}")
                    print(f"{'Nome':<12}: {produto_selecionado['nome']}")
                    print(f"{'Quantidade':<12}: {produto_selecionado['quantidade']}")
                    print(f"{'Preço':<12}: R$ {produto_selecionado['preco']:.2f}")
                    print(f"{'Categoria':<12}: {produto_selecionado['categoria']}")
                    break
                else:
                    print("[ERRO] Opção inválida. Por favor, escolha uma opção válida.")
            except ValueError:
                print("[ERRO] Opção inválida. Por favor, escolha uma opção válida.")

    else:
        print(f"[INFO] Nenhum produto encontrado na categoria: {categoria}.")

# Por código.
def pesquisar_produto_por_codigo(produtos):
    while True:
        codigo_pesquisa = input("Digite o código do produto para pesquisar (ou 0 para voltar): ").strip()

        if codigo_pesquisa == "0":
            print("[CANCELADO] Pesquisa cancelada. Voltando ao menu de pesquisa.")
            return

        produto_encontrado = None

        for produto in produtos:
            if produto["codigo_produto"] == codigo_pesquisa:
                produto_encontrado = produto
                break

        if produto_encontrado:
            print("\n" + "=== Produtos Encontrados ===".center(69))
            print(f"{'Código':<12}: {produto_encontrado['codigo_produto']}")
            print(f"{'Nome':<12}: {produto_encontrado['nome']}")
            print(f"{'Quantidade':<12}: {produto_encontrado['quantidade']}")
            print(f"{'Preço':<12}: R$ {produto_encontrado['preco']:.2f}")
            print(f"{'Categoria':<12}: {produto_encontrado['categoria']}")
            print("-" * 69)
        else:
            print("[INFO] Nenhum produto encontrado com esse código.")

# Loop de suporte para o sistema principal.
def main():
    try:
        if os.path.exists(CAMINHO_BANCO):
            conectar_banco_existente()
        else:
            print("[INFO] Primeira execução do sistema. Inicializando banco de dados.")
            inicializar_banco()

        while True:
            opcao_usuario = exibir_menu()

            if opcao_usuario == "1":
                menu_visualizacao()
                    
            elif opcao_usuario == "2":
                registrar_entrada()

            elif opcao_usuario == "3":
                registrar_saida()

            elif opcao_usuario == "4":
                gerenciamento_produtos()

            elif opcao_usuario == "0":
                print("[INFO] Encerrando o sistema...")
                break

            else:
                print("[ERRO] Opção inválida. Por favor, escolha uma opção válida.")
    except sqlite3.Error as erro:
        print(f"[ERRO] Ocorreu um problema com o banco de dados: {erro}")
    finally:
        fechar_conexao()

# Iniciar o sistema.
if __name__ == "__main__":
    main()