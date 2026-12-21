# v1.8.5 - Sistema de Controle de Estoque em Python.

# Bibliotecas e importações.
import os

from utils import normalizar_texto

from database import (
    inicializar_banco,
    conectar_banco_existente,
    consulta_produtos,
    cadastrar_produto as cadastrar_produto_db,
    excluir_produto as excluir_produto_db,
    registrar_entrada_db,
    registrar_saida_db,
    fechar_conexao,
)

# Menu principal do sistema.
def exibir_menu():

    print("\n=== Sistema de Controle de Estoque ===")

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
        print("\n=== Visualizar Estoque ===")
        print("0 - Encerrar o sistema")
        print("1 - Visualizar todos os produtos")
        print("2 - Filtrar por categoria")
        print("3 - Voltar ao menu principal")

        opcao = input("Escolha uma opção: ")

        if opcao == "0":
            print("Encerrando o sistema...")
            return True

        elif opcao == "1":
            visualizar_estoque()

        elif opcao == "2":
            if menu_categorias():
                return True

        elif opcao == "3":
            print("Voltando ao menu principal...")
            return False

        else:
            print("Opção inválida. Por favor, escolha uma opção válida.")

# Submenu de gerenciamento de produtos.
def gerenciamento_produtos():
    while True:
        print("\n=== Gerenciamento de Produtos ===")
        print("0 - Voltar ao menu principal")
        print("1 - Cadastrar novo produto")
        print("2 - Excluir produto")
        print("3 - Pesquisar produto")

        opcao = input("Escolha uma opção: ")

        if opcao == "0":
            print("Voltando ao menu principal...")
            return False

        elif opcao == "1":
            cadastrar_produto()

        elif opcao == "2":
            excluir_produto()

        elif opcao == "3":
            pesquisar_produto()

        else:
            print("Opção inválida. Por favor, escolha uma opção válida.")

# Menu principal, opção 1 - Visualizar estoque.
def visualizar_estoque(produtos=None):
    if produtos is None:
        produtos = consulta_produtos()

    print("\n" + "=== Estoque Atual ===".center(69))
    print()

    if not produtos:
        print("Não há produtos cadastrados no estoque.".center(69))
        return

    valor_total_estoque = 0

    print(f"{'Produto':<15}{'Quantidade':^12}{'Preço':>12}{'Categoria':>15}{'Valor Total':>15}")
    print("-" * 70)

    for produto in produtos:
        print(f"{produto['nome']:<15}{produto['quantidade']:^12}{produto['preco']:>12.2f}{produto['categoria']:>16}{produto['quantidade'] * produto['preco']:>13.2f}")
        valor_total_estoque += produto['quantidade'] * produto['preco']

    print("-" * 70)
    print(f"Valor total do estoque: R${valor_total_estoque:.2f}")

# Menu principal, opção 2 - Registrar entrada de produto.
def registrar_entrada():
    print("\n=== Registrar Entrada de Produto ===")

    while True:
        nome_produto = input("Digite o nome do produto (ou 0 para voltar): ").strip()

        if nome_produto == "0":
            print("Operação cancelada. Voltando ao menu principal...")
            return
        produtos = consulta_produtos()

        produto_encontrado = None
        for produto in produtos:
            if normalizar_texto(produto["nome"]) == normalizar_texto(nome_produto):
                produto_encontrado = produto
                break

        if produto_encontrado is None:
            print("Produto não encontrado.")
            continue

        while True:
            try:
                quantidade_entrada = int(input("Digite a quantidade de entrada (ou 0 para voltar): "))
            except ValueError:
                print("Digite um número inteiro válido.")
                continue

            if quantidade_entrada == 0:
                print("Operação cancelada. Voltando ao menu principal...")
                return

            if quantidade_entrada <= 0:
                print("A quantidade deve ser maior que zero.")
                continue
            break

        registrar_entrada_db(produto_encontrado["id"], quantidade_entrada)
        print("Quantidade atualizada com sucesso.")
        break

# Menu principal, opção 3 - Registrar saída de produto.
def registrar_saida():
    print("\n=== Registrar Saída de Produto ===")

    while True:
        nome_produto = input("Digite o nome do produto (ou 0 para voltar): ").strip()

        if nome_produto == "0":
            print("Operação cancelada. Voltando ao menu principal...")
            return
        produtos = consulta_produtos()

        produto_encontrado = None
        for produto in produtos:
            if normalizar_texto(produto["nome"]) == normalizar_texto(nome_produto):
                produto_encontrado = produto
                break

        if produto_encontrado is None:
            print("Produto não encontrado.")
            continue

        while True:
            try:
                quantidade_saida = int(input("Digite a quantidade de saída (ou 0 para voltar): "))
            except ValueError:
                print("Digite um número inteiro válido.")
                continue

            if quantidade_saida == 0:
                print("Operação cancelada. Voltando ao menu principal...")
                return

            if quantidade_saida <= 0:
                print("A quantidade deve ser maior que zero.")
                continue

            if quantidade_saida > produto_encontrado["quantidade"]:
                print("Quantidade insuficiente em estoque.")
                continue
            break

        registrar_saida_db(produto_encontrado["id"], quantidade_saida)
        print("Quantidade atualizada com sucesso.")
        break

# Filtrar por categoria.
def menu_categorias():
    produtos = consulta_produtos()
    if not produtos:
        print("\n" + "=== Categorias ===".center(69))
        print("Não existem categorias cadastradas.".center(69))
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
        print("0 - Encerrar o sistema")

        for indice, categoria in enumerate(categorias_produtos, start=1):
            print(f"{indice} - {categoria}")

        print(f"{len(categorias_produtos) + 1} - Voltar")

        try:
            opcao_categoria = int(input("Escolha uma categoria: "))
        except ValueError:
            print("Digite um número válido.")
            continue

        if opcao_categoria == 0:
            print("Encerrando o sistema...")
            return True

        if opcao_categoria == len(categorias_produtos) + 1:
            return False

        if opcao_categoria < 1 or opcao_categoria > len(categorias_produtos):
            print("Escolha uma categoria válida.")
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
            print("Cadastro cancelado. Voltando ao menu de gerenciamento...")
            return

        elif not nome_cadastro:
            print("Preencha o nome do produto.")
            continue

        produto_existente = False
        for produto in produtos:
            if normalizar_texto(produto["nome"]) == normalizar_texto(nome_cadastro):
                produto_existente = True
                break
            
        if produto_existente is True:
            print("Produto já cadastrado.")
            continue
        break

    while True:
        try:
            quantidade_cadastro = int(input("Digite a quantidade do produto: "))
        except ValueError:
            print("Digite um número inteiro válido.")
            continue
        if quantidade_cadastro < 0:
            print("A quantidade não pode ser negativa.")
            continue
        break

    while True:
        try:
            preco_cadastro = float(input("Digite o preço do produto: "))
        except ValueError:
            print("Digite um número válido.")
            continue
        if preco_cadastro <= 0:
            print("O preço não pode ser zero ou negativo.")
            continue
        break

    while True:
        categoria_cadastro = input("Digite a categoria do produto: ").strip()
        if not categoria_cadastro:
            print("Preencha a categoria do produto.")
            continue

        for produto in produtos:
            if normalizar_texto(produto["categoria"]) == normalizar_texto(categoria_cadastro):
                categoria_cadastro = produto["categoria"]
                print(f"Categoria já cadastrada. Utilizando categoria existente: {categoria_cadastro}")
                break
        break

    novo_produto = {
        "nome": nome_cadastro,
        "quantidade": quantidade_cadastro,
        "preco": preco_cadastro,
        "categoria": categoria_cadastro
    }

    print("\n" + "=== Confirmação de Cadastro ===".center(69))
    print(f"Nome: {novo_produto['nome']}")
    print(f"Quantidade: {novo_produto['quantidade']}")
    print(f"Preço: R$ {novo_produto['preco']:.2f}")
    print(f"Categoria: {novo_produto['categoria']}")
    print()
    print("0 - Confirmar cadastro")
    print("1 - Cancelar e voltar")

    while True:
        try:
            opcao_confirmacao = int(input("Escolha uma opção: "))
        except ValueError:
            print("Digite um número válido.")
            continue
        if opcao_confirmacao not in [0, 1]:
            print("Escolha uma opção válida.")
            continue

        if opcao_confirmacao == 0:
            codigo_produto = cadastrar_produto_db(
                novo_produto["nome"],
                novo_produto["quantidade"],
                novo_produto["preco"],
                novo_produto["categoria"]
            )
            print(f"Produto cadastrado com sucesso! Código: {codigo_produto}")

        elif opcao_confirmacao == 1:
            print("Cadastro cancelado.")
            
        break

# Submenu de exclusão de produto.
def excluir_produto():
    produtos = consulta_produtos()
    print("\n" + "=== Excluir Produto ===".center(69))
    print()

    categorias_produtos = []

    for produto in produtos:
        categoria = produto["categoria"]

        if normalizar_texto(categoria) not in [
        normalizar_texto(cat) for cat in categorias_produtos
        ]:
            categorias_produtos.append(categoria)

    while True:
        print("=== Categorias ===".center(69))
        print()
        print("0 - Voltar ao menu de gerenciamento")

        for indice, categoria in enumerate(categorias_produtos, start=1):
            print(f"{indice} - {categoria}")

        print(f"{len(categorias_produtos) + 1} - Voltar")

        try:
            opcao_categoria = int(input("Escolha uma categoria: "))
        except ValueError:
            print("Digite um número válido.")
            continue

        if opcao_categoria == 0:
            print("Voltando ao menu de gerenciamento...")
            return False

        if opcao_categoria == len(categorias_produtos) + 1:
            return False

        if opcao_categoria < 1 or opcao_categoria > len(categorias_produtos):
            print("Escolha uma categoria válida.")
            continue
        break

    categoria_selecionada = categorias_produtos[opcao_categoria - 1]

    produtos_categoria = []

    for produto in produtos:
        if normalizar_texto(produto["categoria"]) == normalizar_texto(categoria_selecionada):
            produtos_categoria.append(produto)

    print("\n" + "=== Produtos da Categoria ===".center(69))
    print()
    for indice, produto in enumerate(produtos_categoria, start=1):
        print(f"{indice} - {produto['nome']}")
    print("0 - Voltar")

    while True:
        try:
            opcao_exclusao = int(input("Escolha um produto para excluir: "))
        except ValueError:
            print("Digite um número válido.")
            continue

        if opcao_exclusao == 0:
            print("Operação cancelada. Voltando ao menu de gerenciamento...")
            return False
        
        if opcao_exclusao < 1 or opcao_exclusao > len(produtos_categoria):
            print("Escolha um produto válido.")
            continue
        break

    produto_selecionado_exclusao = produtos_categoria[opcao_exclusao - 1]

    print("\n" + "=== Confirmação de Exclusão ===".center(69))
    print(f"Nome: {produto_selecionado_exclusao['nome']}")
    print(f"Quantidade: {produto_selecionado_exclusao['quantidade']}")
    print(f"Preço: R$ {produto_selecionado_exclusao['preco']:.2f}")
    print(f"Categoria: {produto_selecionado_exclusao['categoria']}")
    print()
    print("0 - Confirmar exclusão")
    print("1 - Cancelar e voltar")

    while True:
        try:
            opcao_confirmacao_exclusao = int(input("Escolha uma opção: "))
        except ValueError:
            print("Digite um número válido.")
            continue

        if opcao_confirmacao_exclusao not in [0, 1]:
            print("Escolha uma opção válida.")
            continue

        if opcao_confirmacao_exclusao == 0:
            excluir_produto_db(produto_selecionado_exclusao["id"])
            print("Produto excluído com sucesso.")
            return False
        
        elif opcao_confirmacao_exclusao == 1:
            print("Exclusão cancelada.")
            return False

# Submenu de pesquisa de produto.
def pesquisar_produto():
    produtos = consulta_produtos()
    print("\n" + "=== Pesquisar Produto ===".center(69))
    print()

    while True:
        nome_pesquisa = normalizar_texto(input("Digite o nome do produto para pesquisar (ou 0 para voltar): "))

        if nome_pesquisa == "0":
            print("Pesquisa cancelada. Voltando ao menu de gerenciamento...")
            return
        
        if not nome_pesquisa:
            print("Preencha o nome do produto.")
            continue
        
        produtos_encontrados = []

        for produto in produtos:
            if nome_pesquisa in normalizar_texto(produto["nome"]):
                produtos_encontrados.append(produto)

        if produtos_encontrados:
            print("\n" + "=== Produtos Encontrados ===".center(69))
            for produto in produtos_encontrados:
                print(f"Nome: {produto['nome']}")
                print(f"Quantidade: {produto['quantidade']}")
                print(f"Preço: R$ {produto['preco']:.2f}")
                print(f"Categoria: {produto['categoria']}")
                print("-" * 69)
        else:
            print("Nenhum produto encontrado com esse nome.")

# Loop de suporte para o sistema principal.
def main():
    try:
        if os.path.exists("estoque.db"):
            conectar_banco_existente()
        else:
            print("Primeira execução do sistema. Inicializando banco de dados.")
            inicializar_banco()

        while True:
            opcao_usuario = exibir_menu()

            if opcao_usuario == "1":
                if menu_visualizacao():
                    break
                    
            elif opcao_usuario == "2":
                registrar_entrada()

            elif opcao_usuario == "3":
                registrar_saida()

            elif opcao_usuario == "4":
                if gerenciamento_produtos():
                    break

            elif opcao_usuario == "0":
                print("Encerrando o sistema...")
                break

            else:
                print("Opção inválida. Por favor, escolha uma opção válida.")
    finally:
        fechar_conexao()

# Iniciar o sistema.
if __name__ == "__main__":
    main()