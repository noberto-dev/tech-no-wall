from datetime import date

from flask import abort, flash, redirect, render_template, request, session, url_for

from blueprints import mock
from blueprints.usuarios import usuarios_bp
from blueprints.utils import campo
from services import curso_service, usuario_service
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


# ===== Páginas de perfil (provisório: sempre mostram os dados de exemplo) =====

@usuarios_bp.route("/perfil")
def perfil():
    popup = request.args.get("popup")
    if popup == "mensagem":  # o envelope do próprio perfil abre a caixa de mensagens
        return redirect(url_for("mensagens.caixa"))
    if popup not in POPUPS:
        popup = None
    return render_template("usuarios/perfil.html", usuario=mock.ANA, meu=True, popup=popup,
                           popup_html=POPUPS.get(popup), projeto_alvo=mock.PROJETOS[0],
                           cursos=mock.CURSOS, novas=2)


@usuarios_bp.route("/usuarios/<int:usuario_id>")
def ver(usuario_id):
    usuario = next((u for u in mock.USUARIOS if u.id == usuario_id), None)
    if usuario is None:
        abort(404)
    if usuario is mock.ANA:
        return redirect(url_for("usuarios.perfil"))
    popup = "mensagem" if request.args.get("popup") == "mensagem" else None
    return render_template(
        "usuarios/perfil.html", usuario=usuario, meu=False, popup=popup,
        popup_html=POPUPS.get(popup), afiliado=False, sugestoes=mock.USUARIOS,
        para=usuario.email, assunto="", origem=usuario.id, texto="",
    )


# ===== Edição do perfil (provisório: só volta para a página) =====

@usuarios_bp.route("/perfil/trocar/<dado>", methods=["POST"])
def trocar_dado(dado):
    return redirect(url_for("usuarios.perfil"))


@usuarios_bp.route("/perfil/descricao", methods=["POST"])
def descricao():
    return redirect(url_for("usuarios.perfil"))


@usuarios_bp.route("/perfil/foto", methods=["POST"])
def foto():
    return redirect(url_for("usuarios.perfil"))


@usuarios_bp.route("/usuarios/<int:usuario_id>/afiliar", methods=["POST"])
def afiliar(usuario_id):
    return redirect(url_for("usuarios.ver", usuario_id=usuario_id))
