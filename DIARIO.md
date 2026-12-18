# Diário de desenvolvimento

## 22/07/2026
- Repositório criado no GitHub (README e .gitignore)

## 08/12/2026
- Estrutura básica do projeto: app.py, database.py, seed.py, requirements.txt, pastas blueprints/, models/, services/, static/css e templates/base.html
- Criado este diário

## 09/12/2026
- Camada View: templates HTML e CSS de todas as telas, com dados fictícios fixos (blueprints/mock.py), sem lógica de backend e sem banco
- Telas: home, login, cadastro, recuperar senha, perfil, lista, detalhe e formulário de projetos, caixa de mensagens e popups
- Telas sem protótipo no Figma, a validar: projetos, detalhe, recuperar senha, perfil de colaborador
- Sem JavaScript: popups e avisos são do Flask
- Organizado em um pacote por entidade em blueprints/ (cursos, main, mensagens, projetos, usuarios), com routes.py e templates próprios
- Ícones em static/img (sem partial de ícones em HTML)
- Rótulos em negrito no perfil; sugestão de emails (datalist)
- Categoria do projeto por lista com opção "Outro"

## 11/12/2026
- Configuração inicial do banco com SQLAlchemy e SQLite (database.py)
- Chaves estrangeiras ativas no SQLite
- Entidades de Projeto, Curso e Usuário (pacote models/); idade calculada a partir da data de nascimento, não editável
- Colaboradores: usuário ligado a outros usuários

## 12/12/2026
- Entidades de Participação e Mensagem, com os vínculos entre as tabelas

## 14/12/2026
- Tabelas criadas no banco ao iniciar o app
- Seed com dados de exemplo para testes (8 usuários e 9 projetos)

## 15/12/2026
- curso_service: lista e busca cursos e garante que os cursos padrão existam ao iniciar o app
- A sessão do banco é fechada ao fim de cada requisição

## 16/12/2026
- Services de Usuário, Projeto e Mensagem
- Utilitários comuns (login obrigatório, upload de imagem), proteção CSRF e limite de 2 MB para upload de fotos
- Login, cadastro e sair com banco de dados: validação no servidor de nome, email, senha (mínimo 6), telefone com DDD, data de nascimento e curso; senha guardada em hash; usuário na sessão
- Perfil próprio e de outros usuários com popups (nome, número, email, descrição, foto, curso, vincular e deletar)
- Edição de dados com confirmação, upload de foto, adicionar e remover colaborador, troca de curso
- Rotas protegidas por login

## 18/12/2026
- Projetos: lista, detalhe, criação, edição e exclusão
- Pesquisa sem acento e filtro por categoria, com resumo dos dados na lista
- Formulário único para criar e editar, com imagem, categoria "Outro" e link do repositório validado
- Equipe com função; vincular e remover sem JavaScript
- Vincular-se a um projeto existente; só o dono edita e deleta
- Caixa de mensagens: abrir a caixa marca como lidas e o envelope mostra o contador de novas
- Responder e enviar com email e assunto preenchidos; envio validado (destinatário existente, não enviar para si mesmo, texto obrigatório) e o texto digitado não se perde ao corrigir o erro
- Telas passam a usar as rotas reais, no lugar dos dados de exemplo
- README (como rodar no Windows, estrutura de pastas, rotas, entidades e funcionamento dos popups) e atualização do diário

### Próximos passos
- Testar com o banco real
- Recuperação de senha
