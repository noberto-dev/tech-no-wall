from flask import flash, redirect, render_template, request, session, url_for

from blueprints.mensagens import mensagens_bp
from blueprints.utils import campo, login_obrigatorio, usuario_logado
from services import mensagem_service, usuario_service


@mensagens_bp.route("/")
@login_obrigatorio
def caixa():
    """Mensagens recebidas. Abrir a página marca todas como lidas."""
    usuario = usuario_logado()
    mensagens = mensagem_service.recebidas(usuario)
    ids_novas = {m.id for m in mensagens if not m.lida}
    if ids_novas:
        mensagem_service.marcar_lidas(usuario)

    popup = "enviar" if request.args.get("popup") == "enviar" else None
    return render_template(
        "mensagens/caixa.html", mensagens=mensagens, ids_novas=ids_novas, popup=popup,
        # Resposta e envio a um colaborador chegam com o email já preenchido
        para=request.args.get("para", "").strip(),
        assunto=request.args.get("assunto", "").strip()[:100],
        origem="caixa", fechar_url=url_for("mensagens.caixa"),
        texto=session.pop("rascunho_mensagem", "") if popup else "",
        sugestoes=usuario_service.listar(exceto=[usuario]) if popup else [],
    )


@mensagens_bp.route("/enviar", methods=["POST"])
@login_obrigatorio
def enviar():
    email, assunto, conteudo = campo("email"), campo("assunto")[:100], campo("conteudo")
    origem = campo("origem")  # "caixa", ou o id do perfil de onde o popup foi aberto
    usuario = usuario_logado()
    destinatario = usuario_service.buscar_por_email(email)

    erro = None
    if destinatario is None:
        erro = "Não existe conta com esse email."
    elif destinatario.id == usuario.id:
        erro = "Você não pode enviar uma mensagem para você mesmo."
    elif not conteudo:
        erro = "Escreva a mensagem."

    if erro:
        flash(erro)
        session["rascunho_mensagem"] = conteudo  # o texto não se perde ao corrigir o erro
        if origem.isdigit():
            return redirect(url_for("usuarios.ver", usuario_id=int(origem), popup="mensagem"))
        return redirect(url_for("mensagens.caixa", popup="enviar", para=email, assunto=assunto))

    session.pop("rascunho_mensagem", None)
    mensagem_service.enviar(usuario, destinatario, assunto, conteudo)
    flash("Mensagem enviada.")
    if origem.isdigit():
        return redirect(url_for("usuarios.ver", usuario_id=destinatario.id))
    return redirect(url_for("mensagens.caixa"))
