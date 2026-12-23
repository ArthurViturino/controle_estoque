# 📦 Sistema de Controle de Estoque em Python

Sistema de controle de estoque via terminal, desenvolvido em Python, com armazenamento de dados em banco de dados SQLite.

> **Versão atual:** v1.9 — Testes automatizados e estrutura revisada.

## 💡 Sobre o projeto

Este projeto começou como uma atividade da faculdade. Ao longo do desenvolvimento, enxerguei potencial nele para ir além do que era pedido e transformá-lo em um projeto mais completo, ao mesmo tempo em que aprofundo meus conhecimentos em Python, SQL e desenvolvimento de sistemas.

O objetivo é desenvolver uma aplicação de controle de estoque que permita gerenciar produtos, categorias e movimentações, aplicando conceitos de programação, organização de código e banco de dados.

O projeto continua em evolução, recebendo melhorias e novas funcionalidades conforme avanço nos estudos.

## ✨ Funcionalidades

### Gestão de estoque

- **Visualizar estoque:** exibe produtos, quantidades, preços e categorias, além do valor total por produto e do estoque.
- **Filtrar por categoria:** permite visualizar os produtos de uma categoria específica.
- **Registrar entrada:** adiciona unidades ao estoque e registra a movimentação.
- **Registrar saída:** reduz a quantidade disponível, impedindo saídas superiores ao estoque.
- **Cadastrar produtos:** permite cadastrar novos produtos e associá-los a categorias.
- **Pesquisar produtos:** permite localizar produtos por nome, categoria ou código.
- **Excluir produtos:** utiliza exclusão lógica, preservando os registros no banco de dados.
- **Reativar produtos:** permite recuperar produtos anteriormente inativados.

### Outros recursos

- **Banco de dados SQLite:** armazena categorias, produtos e movimentações.
- **Código automático de produto:** cada produto recebe um código no formato `id_categoria.número_sequencial`, como `1.3`.
- **Reaproveitamento de categorias:** evita categorias duplicadas por diferenças de escrita.
- **Normalização de texto:** ignora diferenças entre letras maiúsculas, minúsculas e acentuação, além de espaços nas extremidades.
- **Validação de entradas:** trata dados inválidos e oferece opções para voltar ou cancelar operações.
- **Histórico de movimentações:** registra entradas e saídas dos produtos.
- **Testes automatizados:** utiliza `unittest` para verificar o funcionamento das operações do banco de dados.

## 🖥️ Demonstração

### Menu principal e visualização do estoque

![Menu principal e visualização do estoque](imagens/menu_e_estoque.png)

### Filtro por categoria

![Filtro de produtos por categoria](imagens/filtrar_categoria.png)

### Cadastro de produto

![Cadastro de novo produto](imagens/cadastro_produto.png)

### Registro de saída e validação de entradas

![Registro de saída com validação de entradas](imagens/registrar_saida.png)

### Pesquisa de produtos

Pesquisa por nome e por categoria:

![Pesquisa de produtos por nome e categoria](imagens/pesquisar_produto.png)

Pesquisa por código:

![Pesquisa de produtos por código](imagens/pesquisar_codigo.png)

## 🗂️ Estrutura do projeto

```text
controle-estoque/
├── imagens/
├── testes/
│   └── test_database.py
├── .gitignore
├── LICENSE
├── README.md
├── database.py
├── main.py
└── utils.py
```

### Principais arquivos

| Arquivo | Responsabilidade |
|---|---|
| `main.py` | Executa o sistema e controla os menus e a interação com o usuário. |
| `database.py` | Gerencia a conexão, a estrutura e as operações do banco SQLite. |
| `utils.py` | Contém funções auxiliares, como a normalização de textos. |
| `testes/test_database.py` | Contém os testes automatizados das operações do banco de dados. |

### Banco de dados

O banco SQLite utiliza três tabelas principais:

| Tabela | Descrição |
|---|---|
| `categorias` | Armazena as categorias e a numeração utilizada na geração dos códigos dos produtos. |
| `produtos` | Armazena nomes, quantidades, preços, categorias, códigos e status dos produtos. |
| `movimentacoes` | Registra o histórico de entradas e saídas dos produtos. |

O arquivo `estoque.db` é criado localmente e não é enviado ao repositório.

Exemplo do histórico registrado na tabela `movimentacoes`:

![Tabela de movimentações no SQLite](imagens/historico_movimentacoes.png)

## 🚀 Como executar

### Requisitos

- Python 3 instalado.
- Nenhuma biblioteca externa é necessária. O projeto utiliza recursos da biblioteca padrão do Python, como `sqlite3`, `os`, `math`, `unicodedata` e `pathlib`.

### Passos

1. Clone o repositório:

```bash
git clone https://github.com/ArthurViturino/controle_estoque.git
```

2. Entre na pasta do projeto:

```bash
cd controle_estoque
```

3. Execute o sistema:

```bash
python main.py
```

Na primeira execução, o sistema inicializa automaticamente a estrutura do banco de dados SQLite.

## 🧪 Testes automatizados

O projeto utiliza a biblioteca `unittest`, integrada ao Python, para verificar as operações do banco de dados.

Para executar os testes, utilize a partir da pasta do projeto:

```bash
python -m unittest discover -s testes -v
```

Os testes verificam funcionalidades como cadastro, consulta, exclusão lógica, reativação, movimentações e validações de dados.

![Testes automatizados passando](imagens/testes_automatizados.png)

## 🧠 Decisões técnicas

### Por que utilizar SQLite?

O SQLite foi escolhido por ser um banco de dados relacional leve, integrado ao Python e que não exige a instalação de um servidor separado.

Com ele, foi possível estruturar os dados em tabelas relacionadas, aplicar restrições de integridade e realizar consultas utilizando SQL.

### Por que utilizar exclusão lógica?

Em vez de apagar definitivamente um produto, o sistema altera seu status para inativo.

Essa abordagem preserva os registros e o histórico de movimentações, além de permitir a reativação do produto posteriormente.

### Por que gerar códigos automaticamente?

Cada produto recebe um código baseado no identificador da categoria e em uma numeração sequencial, facilitando sua identificação e organização.

## 📚 Aprendizados

O desenvolvimento deste projeto tem proporcionado experiência prática com:

- Programação em Python.
- Manipulação e consultas em banco de dados SQLite.
- Linguagem SQL.
- Organização de código em módulos.
- Tratamento de erros e validação de entradas.
- Modelagem e relacionamento de dados.
- Operações de entrada e saída de estoque.
- Testes automatizados com `unittest`.
- Controle de versão com Git e GitHub.

## 👤 Autor

**Arthur Viturino**

[GitHub](https://github.com/ArthurViturino) · [LinkedIn](https://www.linkedin.com/in/arthur-viturino-91ab95353)

## 📄 Licença

Este projeto está licenciado sob os termos da licença MIT. Consulte o arquivo [LICENSE](LICENSE) para mais informações.