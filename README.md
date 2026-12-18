# TechNoWall

Plataforma em Flask + SQLAlchemy, **sem JavaScript**: popups, avisos e validações
são feitos pelo Python (e pelo CSS).

# Integrantes
- Pedro Henrique Medeiros dos Santos
- João Victor Noberto Tomaz Santana
- João Victor Rocha dos Santos

## Como rodar (Windows)

```
python -m venv env
env\Scripts\activate
pip install -r requirements.txt
python seed.py
python app.py
```

Abra http://127.0.0.1:5000 e entre com `ana@exemplo.com` / `123456`.

O `seed.py` cria o banco `technowall.db` com dados fictícios (8 usuários, 9 projetos em 6 categorias,
colaboradores e mensagens). Todos os usuários de demonstração usam a senha `123456`.
Sem rodar o seed, o app também funciona: as tabelas são criadas na primeira execução e você cadastra tudo.

Para recomeçar do zero: `python seed.py --recriar` (ou apague o arquivo `technowall.db`).
Os dados continuam salvos depois de fechar e abrir o app de novo.

## O que dá para fazer

- Cadastro com email, telefone (DDD + número), data de nascimento e curso, tudo validado no servidor
- A idade é calculada pela data de nascimento e não pode ser editada
- Editar nome, número, email, curso, descrição e foto
- Pesquisar projetos (sem diferenciar acentos) e filtrar por categoria
- Resumo na lista de projetos: total, pessoas participando e projetos por categoria (cada categoria é um link de filtro)
- Categoria por lista, com "Outro" para digitar uma nova (ela entra na lista depois)
- Sugestão de emails e nomes ao vincular pessoas e enviar mensagens
- Criar e editar projetos com imagem, repositório e várias pessoas com função
- Vincular-se a um projeto existente; só o dono edita e deleta
- Adicionar e remover colaboradores
- Caixa de mensagens: o envelope do perfil mostra quantas são novas (de 1 a 9+, ou + se não há nenhuma), dá para responder e enviar para quem você quiser
- Ícones são imagens em `static/img/` (sem HTML de ícone); no template, `{{ icone("mais") }}`

## Como os popups funcionam sem JavaScript

O lápis é um link para `/perfil?popup=nome`. O Flask devolve a página já com o popup;
fechar é um link de volta para `/perfil`.

## Integridade dos dados

O SQLite não aplica chaves estrangeiras por padrão; `database.py` ativa `PRAGMA foreign_keys=ON` a cada conexão.
Projeto e participações têm exclusão em cascata; o nome do projeto e o email do usuário são únicos.

## Estrutura

```
app.py  database.py  seed.py
blueprints/
  utils.py              funções comuns (login, formulários)
  main/                 home
  usuarios/             login, cadastro e perfil
  projetos/             lista, detalhe, vincular, editar, deletar
  cursos/               troca de curso
  mensagens/            envio de mensagem
    __init__.py         cria o blueprint
    routes.py           rotas e a lógica de cada uma
    templates/<nome>/   HTML daquela entidade
models/                 entidades do banco
services/               consultas e gravações
static/                 CSS e fotos enviadas
templates/              base.html e partes compartilhadas
```

A subpasta com o nome do blueprint dentro de `templates/` evita que dois arquivos
com o mesmo nome se sobrescrevam no Flask.

## Rotas

| Rota | Tela |
|---|---|
| `/` | Home |
| `/entrar`, `/cadastro`, `/sair` | Autenticação |
| `/esqueci-senha` | Recuperar senha |
| `/perfil` | Meu perfil e popups |
| `/mensagens/` | Caixa de mensagens e envio |
| `/usuarios/<id>` | Perfil de um colaborador |
| `/projetos/`, `/projetos/<id>` | Lista (com pesquisa) e detalhe |
| `/projetos/novo`, `/projetos/<id>/editar` | Criar e editar |

## Entidades

- **Usuario**: nome, email, senha (hash), telefone, data de nascimento (calcula a idade), descrição, foto, curso
- **Curso**: nome
- **Projeto**: nome, categoria, data de criação, repositório, descrição, imagem, dono
- **Participacao**: usuário, projeto e função
- **Mensagem**: remetente, destinatário, assunto, conteúdo, data, lida
- `afiliacoes`: Usuario ↔ Usuario (colaboradores)
