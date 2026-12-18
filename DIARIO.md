# Diário de desenvolvimento

## 08/12/2026
- Estrutura do projeto e blueprints
- Entidades em SQLAlchemy e seed de exemplo
- Telas: home, login, cadastro, perfil e popups
- Telas sem protótipo no Figma, a validar: projetos, detalhe, recuperar senha, perfil de colaborador

- Removido o JavaScript: popups e avisos agora são do Flask
- Cadastro, login, edição de perfil, projetos, colaboradores e envio de mensagens
- Reorganizado: um pacote por entidade em blueprints/, com routes.py e templates próprios
- Telas de lista, detalhe e criação de projetos conforme o protótipo
- Telefone validado; curso por seleção; idade calculada e não editável
- Categoria por lista com opção "Outro"; filtro por categoria na lista de projetos
- Rótulos em negrito no perfil; sugestão de emails (datalist)
- Caixa de mensagens com contador no envelope, responder e envio com email preenchido
- Ícones em static/img (removido o partial de ícones em HTML)
- Resumo dos dados na lista de projetos; seed com 8 usuários e 9 projetos
- Chaves estrangeiras ativas no SQLite; validação de email no servidor

### Próximos passos
- Testar com o banco real
- Recuperação de senha
