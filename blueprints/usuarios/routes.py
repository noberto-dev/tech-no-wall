from datetime import date

from flask import abort, flash, redirect, render_template, request, session, url_for

from blueprints.usuarios import usuarios_bp
from blueprints.utils import (campo, login_obrigatorio, salvar_imagem, usuario_logado,
                              voltar_ao_perfil)
from services import curso_service, mensagem_service, projeto_service, usuario_service
from services.validacao import email_valido, formatar_telefone, ler_nascimento

TELEFONE_INVALIDO = "Número inválido. Use DDD e número, como (84) 99999-9999."

# Nome do popup na URL -> arquivo HTML (cada entidade guarda os seus)
POPUPS = {
    "nome": "usuarios/popup_dado.html",
    "numero": "usuarios/popup_dado.html",
    "email": "usuarios/popup_dado.html",
    "descricao": "usuarios/popup_descricao.html",
    "foto": "usuarios/popup_foto.html",
    "curso": "cursos/popup_curso.html",
    "mensagem": "mensagens/popup_mensagem.html",
    "vincular": "projetos/popup_vincular.html",
    "deletar": "projetos/popup_deletar.html",
}


# ===== Autenticação =====

def _iniciar_sessao(usuario):
    session.clear()
    session["usuario_id"] = usuario.id
    return redirect(url_for("usuarios.perfil"))


@usuarios_bp.route("/entrar", methods=["GET", "POST"])
def entrar():
    if request.method == "POST":
        usuario = usuario_service.autenticar(campo("email"), request.form.get("senha", ""))
        if usuario:
            return _iniciar_sessao(usuario)
        flash("Email ou senha incorretos.")
    return render_template("usuarios/login.html")


@usuarios_bp.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        nome, email = campo("nome"), campo("email")
        senha = request.form.get("senha", "")
        telefone = formatar_telefone(campo("telefone"))
        nascimento, erro_data = ler_nascimento(campo("nascimento"))
        curso = curso_service.buscar(request.form.get("curso", type=int))

        if not (nome and email):
            flash("Preencha todos os campos.")
        elif not email_valido(email):
            flash("Informe um email válido, como nome@exemplo.com.")
        elif len(senha) < 6:
            flash("A senha precisa ter pelo menos 6 caracteres.")
        elif telefone is None:
            flash(TELEFONE_INVALIDO)
        elif erro_data:
            flash(erro_data)
        elif curso is None:
            flash("Selecione o seu curso.")
        elif usuario_service.buscar_por_email(email):
            flash("Esse email já está cadastrado.")
        else:
            return _iniciar_sessao(
                usuario_service.criar(nome, email, senha, telefone, nascimento, curso)
            )
    return render_template("usuarios/cadastro.html", cursos=curso_service.listar(),
                           hoje=date.today().isoformat())


@usuarios_bp.route("/sair")
def sair():
    session.clear()
    return redirect(url_for("main.home"))


@usuarios_bp.route("/esqueci-senha", methods=["GET", "POST"])
def esqueci_senha():
    if request.method == "POST":
        flash("A recuperação por email ainda não está disponível.")
    return render_template("usuarios/esqueci_senha.html")


# ===== Páginas de perfil =====

def _sugestoes(popup):
    """Emails que o campo "Para" do popup de mensagem sugere ao digitar."""
    if popup != "mensagem":
        return []
    return usuario_service.listar(exceto=[usuario_logado()])


@usuarios_bp.route("/perfil")
@login_obrigatorio
def perfil():
    usuario = usuario_logado()
    popup = request.args.get("popup")
    if popup == "mensagem":  # o envelope do próprio perfil abre a caixa de mensagens
        return redirect(url_for("mensagens.caixa"))
    if popup not in POPUPS:
        popup = None

    projeto_alvo = None
    if popup == "deletar":
        projeto_alvo = projeto_service.buscar(request.args.get("projeto", type=int))
        if projeto_alvo is None or projeto_alvo.dono_id != usuario.id:
            abort(404)

    return render_template("usuarios/perfil.html", usuario=usuario, meu=True, popup=popup,
                           popup_html=POPUPS.get(popup), projeto_alvo=projeto_alvo,
                           cursos=curso_service.listar() if popup == "curso" else [],
                           novas=mensagem_service.contar_nao_lidas(usuario))


@usuarios_bp.route("/usuarios/<int:usuario_id>")
@login_obrigatorio
def ver(usuario_id):
    if usuario_id == usuario_logado().id:
        return redirect(url_for("usuarios.perfil"))
    usuario = usuario_service.buscar(usuario_id)
    if usuario is None:
        abort(404)
    popup = "mensagem" if request.args.get("popup") == "mensagem" else None
    return render_template(
        "usuarios/perfil.html", usuario=usuario, meu=False, popup=popup,
        popup_html=POPUPS.get(popup), afiliado=usuario in usuario_logado().colaboradores,
        sugestoes=_sugestoes(popup), para=usuario.email, assunto="", origem=usuario.id,
        texto=session.pop("rascunho_mensagem", "") if popup else "",
    )


# ===== Edição do perfil =====

@usuarios_bp.route("/perfil/trocar/<dado>", methods=["POST"])
@login_obrigatorio
def trocar_dado(dado):
    if dado not in ("nome", "numero", "email"):
        abort(404)
    usuario = usuario_logado()
    valor, confirmacao = campo("valor"), campo("confirmacao")

    if dado == "numero":
        valor, confirmacao = formatar_telefone(valor), formatar_telefone(confirmacao)
        if valor is None:
            return voltar_ao_perfil(dado, TELEFONE_INVALIDO)
    elif dado == "email":
        valor, confirmacao = valor.lower(), confirmacao.lower()

    if not valor:
        return voltar_ao_perfil(dado, "Preencha o campo.")
    if valor != confirmacao:
        return voltar_ao_perfil(dado, "Os campos não são iguais.")

    if dado == "email":
        if not email_valido(valor):
            return voltar_ao_perfil(dado, "Informe um email válido, como nome@exemplo.com.")
        outro = usuario_service.buscar_por_email(valor)
        if outro and outro.id != usuario.id:
            return voltar_ao_perfil(dado, "Esse email já está em uso.")

    coluna = "telefone" if dado == "numero" else dado
    usuario_service.atualizar(usuario, **{coluna: valor})
    flash("Dados atualizados.")
    return voltar_ao_perfil()


@usuarios_bp.route("/perfil/descricao", methods=["POST"])
@login_obrigatorio
def descricao():
    usuario_service.atualizar(usuario_logado(), descricao=campo("descricao") or None)
    flash("Descrição atualizada.")
    return voltar_ao_perfil()


@usuarios_bp.route("/perfil/foto", methods=["POST"])
@login_obrigatorio
def foto():
    nome_arquivo = salvar_imagem(request.files.get("foto"))
    if nome_arquivo is None:
        return voltar_ao_perfil("foto", "Envie uma imagem PNG, JPG, GIF ou WEBP.")
    usuario_service.atualizar(usuario_logado(), foto=nome_arquivo)
    flash("Foto atualizada.")
    return voltar_ao_perfil()


@usuarios_bp.route("/usuarios/<int:usuario_id>/afiliar", methods=["POST"])
@login_obrigatorio
def afiliar(usuario_id):
    outro = usuario_service.buscar(usuario_id)
    if outro is None or outro.id == usuario_logado().id:
        abort(404)
    usuario_service.alternar_colaborador(usuario_logado(), outro)
    return redirect(url_for("usuarios.ver", usuario_id=usuario_id))
