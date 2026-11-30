# 📦 Sistema de Controle de Estoque em Python

Sistema de controle de estoque via terminal, desenvolvido em Python, com armazenamento principal em arquivo **JSON** e utilização do **SQLite** para sincronização, consulta e recuperação de dados.

> **Versão atual:** v1.8.3 — Etapa 1 do projeto concluída ✅

## 💡 Sobre o projeto

Este projeto começou como uma atividade da faculdade. Ao longo do desenvolvimento, enxerguei potencial nele para ir além do que era pedido e transformá-lo em um projeto realmente completo, ao mesmo tempo em que aprofundo meus conhecimentos em Python, JSON e SQLite.

Ele continua em evolução: esta é a primeira etapa, e as próximas versões trarão novas funcionalidades.

## ✨ Funcionalidades

### Gestão de estoque

- **Visualizar estoque:** Exibe quantidade, preço, categoria e valor total por produto, além do valor total do estoque.
- **Filtrar produtos por categoria.**
- **Registrar entrada** de produtos.
- **Registrar saída** de produtos, com validação para impedir saídas superiores à quantidade disponível.
- **Cadastrar novos produtos**, com tela de confirmação.
- **Excluir produtos**, com navegação por categoria e tela de confirmação.
- **Pesquisar produtos** por parte do nome.

### Sincronização e recuperação de dados

- **Sincronização JSON → SQLite:** Utiliza o algoritmo SHA-256 sobre os dados serializados do `estoque.json` para identificar alterações e atualizar o banco somente quando necessário.
- **Modo somente leitura:** Permite consultar os dados da última sincronização sem atualizar o banco de dados ou realizar alterações no estoque.
- **Modo de recuperação:** Permite consultar os dados da última sincronização armazenados no SQLite quando o arquivo JSON está inválido ou não está disponível, desde que existam dados recuperáveis.
- **Primeira execução:** Quando o `estoque.json` e o banco SQLite ainda não existem, o sistema realiza a inicialização automática dos arquivos.

### Outros recursos

- **Normalização de texto:** Facilita as comparações, ignorando diferenças entre letras maiúsculas, minúsculas e acentuação, além de remover espaços no início e no final dos textos.
- **Reaproveitamento de categorias:** Evita a criação de categorias duplicadas por diferenças de escrita.
- **Exclusão lógica:** Produtos removidos do JSON são marcados como inativos no SQLite, preservando seus registros no banco.
- **Código automático de produto:** Cada produto recebe um código no formato `categoria.número`, como `1.3`.
- **Validação de entradas:** Os menus possuem tratamento de entradas inválidas e opções para voltar ou cancelar operações.

## 🖥️ Demonstração

### Menu principal

![Menu principal do sistema](imagens/menu_inicial.png)

### Visualização do estoque

Listagem de todos os produtos, com valor total por item e valor total do estoque.

![Visualização de todos os produtos](imagens/visualizar_produtos.png)

### Filtro por categoria

![Filtro de produtos por categoria](imagens/filtrar_categoria.png)

### Cadastro de novo produto

O sistema reaproveita categorias já existentes, mesmo que digitadas de forma diferente (`moveis` → `Móveis`), e pede confirmação antes de salvar.

![Cadastro de novo produto](imagens/cadastro_produto.png)

### Produto cadastrado

O novo produto aparece normalmente na categoria existente.

![Novo produto listado na categoria Móveis](imagens/novo_produto_categoria.png)

### Sincronização dos dados

O sistema detecta alterações no `estoque.json` e atualiza o banco SQLite, informando o que foi atualizado e o que foi adicionado.

![Sincronização entre JSON e SQLite](imagens/sincronizacao.png)

## 🗂️ Estrutura do projeto

```text
controle-estoque/
├── main.py
├── database.py
├── README.md
├── LICENSE
├── .gitignore
├── estoque.exemplo.json
└── imagens/
    ├── menu_inicial.png
    ├── visualizar_produtos.png
    ├── filtrar_categoria.png
    ├── cadastro_produto.png
    ├── novo_produto_categoria.png
    └── sincronizacao.png
```

### Banco de dados

O banco SQLite possui as seguintes tabelas:

| Tabela | Descrição |
|---|---|
| `categorias` | Armazena as categorias e informações utilizadas na geração dos códigos. |
| `produtos` | Armazena os produtos, suas quantidades, preços, códigos e status. |
| `movimentacoes` | Estrutura preparada para armazenar o histórico de entradas e saídas. |
| `sincronizacao` | Registra o hash e a data da última sincronização. |

## 🚀 Como executar

### Requisitos

- Python 3 instalado.
- Nenhuma biblioteca externa é necessária. O projeto utiliza módulos da biblioteca padrão do Python, como `json`, `sqlite3`, `hashlib`, `os`, `unicodedata` e `datetime`.

### Arquivo de exemplo: `estoque.exemplo.json`

O projeto disponibiliza o arquivo `estoque.exemplo.json` com alguns produtos fictícios, como referência para a estrutura dos dados utilizados pelo sistema.

Ele pode ser consultado para entender como os produtos devem ser organizados no formato JSON, incluindo informações como nome, quantidade, preço e categoria.

**Observação:** esse arquivo não é carregado automaticamente pelo sistema. Na primeira execução, o programa cria um `estoque.json` vazio, que será utilizado como fonte principal dos dados.

### Passos

1. Clone o repositório:

```bash
git clone https://github.com/ArthurViturino/controle_estoque
```

2. Entre na pasta do projeto:

```bash
cd controle_estoque
```

3. Execute o sistema:

```bash
python main.py
```

Na primeira execução, o sistema realiza a inicialização dos arquivos `estoque.json` e `estoque.db`.

### Formato do arquivo `estoque.json`

Os dados dos produtos são armazenados em formato JSON, seguindo esta estrutura:

```json
[
    {
        "nome": "Teclado",
        "quantidade": 15,
        "preco": 89.90,
        "categoria": "Periféricos"
    },
    {
        "nome": "Mouse",
        "quantidade": 30,
        "preco": 49.90,
        "categoria": "Periféricos"
    }
]
```

## 🧭 Como o sistema funciona

O arquivo JSON é a fonte principal dos dados. O SQLite mantém uma cópia sincronizada, utilizada para consultas e recuperação quando necessário.

```text
          ┌──────────────┐
          │ estoque.json │  ← fonte principal dos dados
          └──────┬───────┘
                 │
          Verificação do hash
                 │
          ┌──────▼───────┐
          │  estoque.db  │  ← última versão sincronizada
          └──────────────┘

       JSON inválido?
              │
       ┌──────┴──────┐
      Sim            Não
       │              │
       ▼              ▼
  Recuperação    Verificação de
  pelo SQLite    sincronização
       │              │
       ▼              ▼
  Somente leitura  Modo normal ou
                   somente leitura
```

## 🧠 Decisões técnicas

### Por que o JSON é a fonte principal e o SQLite uma cópia sincronizada?

Antes de adicionar o SQLite, todo o sistema já salvava seus dados em um arquivo JSON, e eu gostei muito de trabalhar assim: o formato é simples, legível e fácil de editar. Quando o banco de dados entrou no projeto, achei um desperdício abandonar o JSON para concentrar tudo no SQL.

Por isso, optei por manter o `estoque.json` como estoque principal e usar o SQLite como uma camada que **espelha** esses dados. Essa escolha trouxe benefícios práticos:

- **Recuperação:** se o JSON for corrompido, os dados da última sincronização continuam disponíveis no banco.
- **Consultas:** o SQLite permite consultar os dados de forma estruturada, com categorias e produtos relacionados.
- **Preservação de registros:** produtos removidos do JSON não são apagados do banco, apenas marcados como inativos.

### Por que usar hash para sincronizar?

Em vez de reescrever o banco a cada execução, o sistema calcula o hash SHA-256 do JSON e o compara com o da última sincronização. Assim, o banco só é atualizado quando existe uma alteração real, e o usuário decide se quer sincronizar ou continuar com os dados antigos em modo somente leitura.

## 🛣️ Próximos passos

- [ ] Registrar entradas e saídas na tabela `movimentacoes`.
- [ ] Desenvolver relatórios e histórico de movimentações.
- [ ] Expandir as funcionalidades do sistema.

## 📚 Aprendizados

O desenvolvimento deste projeto tem proporcionado experiência prática com:

- Manipulação de arquivos JSON.
- Integração e consultas em banco de dados SQLite.
- Organização de código em módulos.
- Tratamento de erros e validação de entradas.
- Utilização de hash SHA-256 para verificação de alterações.
- Modelagem e relacionamento de dados.
- Desenvolvimento de soluções para integridade e recuperação de dados.

## 👤 Autor

**Arthur Viturino**

[GitHub](https://github.com/ArthurViturino) · [LinkedIn](https://www.linkedin.com/in/arthur-viturino-91ab95353)

## 📄 Licença

Este projeto está licenciado sob os termos da licença MIT. Consulte o arquivo [LICENSE](LICENSE) para mais informações.