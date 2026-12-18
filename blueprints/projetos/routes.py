from datetime import date

from flask import abort, flash, redirect, render_template, request, session, url_for

from blueprints.projetos import projetos_bp
from blueprints.utils import (campo, login_obrigatorio, salvar_imagem, usuario_logado,
                              voltar_ao_perfil)
from services import projeto_service, usuario_service
from services.validacao import link_valido

OUTRO = "__outro__"  # valor da opção "Outro" na lista de categorias


@projetos_bp.route("/")
def lista():
    busca = request.args.get("q", "").strip()
    categoria = request.args.get("categoria", "").strip()
    return render_template("projetos/lista.html", busca=busca, categoria=categoria,
                           categorias=projeto_service.categorias_em_uso(),
                           resumo=projeto_service.resumo(),
                           projetos=projeto_service.listar(busca, categoria))


@projetos_bp.route("/<int:projeto_id>")
def detalhe(projeto_id):
    projeto = projeto_service.buscar(projeto_id)
    if projeto is None:
        abort(404)
    return render_template("projetos/detalhe.html", projeto=projeto)


def _projeto_do_dono(projeto_id):
    projeto = projeto_service.buscar(projeto_id)
    if projeto is None:
        abort(404)
    if projeto.dono_id != usuario_logado().id:
        abort(403)
    return projeto


# ===== Criar e editar usam o mesmo formulário =====

@projetos_bp.route("/novo", methods=["GET", "POST"])
@login_obrigatorio
def novo():
    return _formulario(None)


@projetos_bp.route("/<int:projeto_id>/editar", methods=["GET", "POST"])
@login_obrigatorio
def editar(projeto_id):
    return _formulario(_projeto_do_dono(projeto_id))


def _dados_iniciais(projeto):
    if projeto is None:
        return {"nome": "", "categoria": "", "data_criacao": date.today().isoformat(),
                "link_repositorio": "", "descricao": ""}
    return {"nome": projeto.nome, "categoria": projeto.categoria,
            "data_criacao": projeto.data_criacao.isoformat(),
            "link_repositorio": projeto.link_repositorio or "",
            "descricao": projeto.descricao}


def _equipe_do_formulario(dono):
    """Pessoas já vinculadas viajam em campos escondidos até o projeto ser salvo."""
    equipe, vistos = [], {dono.id}
    ids = request.form.getlist("participante_id", type=int)
    funcoes = request.form.getlist("participante_funcao")
    for usuario_id, funcao in zip(ids, funcoes):
        pessoa = usuario_service.buscar(usuario_id)
        if pessoa and pessoa.id not in vistos:
            equipe.append((pessoa, funcao[:60]))
            vistos.add(pessoa.id)
    return equipe


def _adicionar_pessoa(equipe, nova, dono):
    """Acrescenta a pessoa digitada à equipe. Devolve a mensagem de erro, se houver."""
    if nova["email"]:
        pessoa = usuario_service.buscar_por_email(nova["email"])
        if pessoa is None:
            return "Não existe conta com esse email. A pessoa precisa se cadastrar antes."
    elif nova["nome"]:
        achados = usuario_service.buscar_por_nome(nova["nome"])
        if not achados:
            return "Nenhum perfil com esse nome."
        if len(achados) > 1:
            return "Há mais de um perfil com esse nome. Informe o email."
        pessoa = achados[0]
    else:
        return "Informe o email ou o nome do perfil de quem quer vincular."

    if pessoa.id == dono.id:
        return "Você já faz parte do projeto."
    if any(membro.id == pessoa.id for membro, _ in equipe):
        return "Essa pessoa já foi vinculada."
    equipe.append((pessoa, nova["funcao"][:60] or "Participante"))
    return None


def _ler_categoria(categorias):
    """Devolve (categoria, escolheu_outro, texto_digitado)."""
    escolha, digitada = campo("categoria"), campo("categoria_outra")[:60]
    if escolha != OUTRO:
        return (escolha if escolha in categorias else ""), False, ""
    # Se a pessoa digitou uma categoria que já existe, usa a grafia que já está na lista
    existente = next((c for c in categorias if c.casefold() == digitada.casefold()), None)
    if existente:
        return existente, False, ""
    return digitada, True, digitada


def _validar(dados, projeto):
    """Devolve (dados prontos para o banco, erro)."""
    if not (dados["nome"] and dados["categoria"] and dados["descricao"]):
        return None, "Preencha nome, categoria e descrição."
    try:
        data_criacao = date.fromisoformat(dados["data_criacao"])
    except ValueError:
        return None, "Informe a data de criação."
    if data_criacao > date.today():
        return None, "A data de criação não pode estar no futuro."
    if dados["link_repositorio"] and not link_valido(dados["link_repositorio"]):
        return None, "O link do repositório precisa começar com http:// ou https://"

    outro = projeto_service.buscar_por_nome(dados["nome"])
    if outro and (projeto is None or outro.id != projeto.id):
        return None, "Já existe um projeto com esse nome."

    return {**dados, "data_criacao": data_criacao,
            "link_repositorio": dados["link_repositorio"] or None}, None


def _formulario(projeto):
    dono = usuario_logado()
    rascunho = f"imagem_{projeto.id if projeto else 'novo'}"
    nova = {"nome": "", "email": "", "funcao": ""}
    categorias = projeto_service.categorias()
    outro_escolhido, categoria_outra = False, ""

    if request.method == "GET":
        session.pop(rascunho, None)
        dados = _dados_iniciais(projeto)
        participacoes = projeto.participacoes if projeto else []
        minha_funcao = next((p.funcao for p in participacoes if p.usuario.id == dono.id), "Criador")
        equipe = [(p.usuario, p.funcao) for p in participacoes if p.usuario.id != dono.id]
    else:
        dados = {chave: campo(chave) for chave in _dados_iniciais(None)}
        dados["categoria"], outro_escolhido, categoria_outra = _ler_categoria(categorias)
        minha_funcao = campo("minha_funcao")[:60] or "Criador"
        equipe = _equipe_do_formulario(dono)
        nova = {"nome": campo("novo_nome"), "email": campo("novo_email"),
                "funcao": campo("nova_funcao")}

        # A página recarrega a cada "Vincular", então a imagem é guardada já no envio.
        arquivo = request.files.get("imagem")
        if arquivo and arquivo.filename:
            nome_arquivo = salvar_imagem(arquivo)
            if nome_arquivo:
                session[rascunho] = nome_arquivo
            else:
                flash("Envie uma imagem PNG, JPG, GIF ou WEBP.")

        remover = request.form.get("remover", type=int)
        if remover:
            equipe = [(pessoa, funcao) for pessoa, funcao in equipe if pessoa.id != remover]
        elif request.form.get("acao") == "vincular":
            erro = _adicionar_pessoa(equipe, nova, dono)
            if erro:
                flash(erro)
            else:
                nova = {"nome": "", "email": "", "funcao": ""}
        else:
            erro = None
            # Quem foi digitado e não vinculado entra junto ao salvar.
            if nova["nome"] or nova["email"]:
                erro = _adicionar_pessoa(equipe, nova, dono)
                if not erro:
                    nova = {"nome": "", "email": "", "funcao": ""}
            if not erro:
                prontos, erro = _validar(dados, projeto)
            if erro:
                flash(erro)
            else:
                completa = [(dono, minha_funcao)] + equipe
                imagem = session.pop(rascunho, None)
                if projeto:
                    projeto_service.atualizar(projeto, prontos, completa, imagem)
                    flash("Projeto atualizado.")
                    return redirect(url_for("projetos.detalhe", projeto_id=projeto.id))
                criado = projeto_service.criar(dono, prontos, completa, imagem)
                flash("Projeto criado.")
                return redirect(url_for("projetos.detalhe", projeto_id=criado.id))

    return render_template(
        "projetos/formulario.html", projeto=projeto, dados=dados, equipe=equipe, nova=nova,
        dono=dono, minha_funcao=minha_funcao, hoje=date.today().isoformat(),
        categorias=categorias, outro=OUTRO, outro_escolhido=outro_escolhido,
        categoria_outra=categoria_outra,
        sugestoes=usuario_service.listar(exceto=[dono] + [pessoa for pessoa, _ in equipe]),
        imagem=session.get(rascunho) or (projeto.imagem if projeto else None),
    )


# ===== Ações a partir do perfil =====

@projetos_bp.route("/vincular", methods=["POST"])
@login_obrigatorio
def vincular():
    projeto = projeto_service.buscar_por_nome(campo("nome"))
    if projeto is None:
        return voltar_ao_perfil("vincular", "Nenhum projeto com esse nome.")
    if not projeto_service.vincular(usuario_logado(), projeto, campo("funcao")[:60] or "Participante"):
        return voltar_ao_perfil("vincular", "Você já participa desse projeto.")
    flash("Projeto vinculado.")
    return voltar_ao_perfil()


@projetos_bp.route("/<int:projeto_id>/deletar", methods=["POST"])
@login_obrigatorio
def deletar(projeto_id):
    projeto_service.deletar(_projeto_do_dono(projeto_id))
    flash("Projeto deletado.")
    return voltar_ao_perfil()
