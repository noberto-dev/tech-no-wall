from flask import redirect, render_template, request, url_for

from blueprints import mock
from blueprints.mensagens import mensagens_bp


@mensagens_bp.route("/")
def caixa():
    popup = "enviar" if request.args.get("popup") == "enviar" else None
    return render_template(
        "mensagens/caixa.html", mensagens=mock.MENSAGENS, ids_novas={1}, popup=popup,
        para=request.args.get("para", "").strip(),
        assunto=request.args.get("assunto", "").strip()[:100],
        origem="caixa", fechar_url=url_for("mensagens.caixa"), texto="",
        sugestoes=mock.USUARIOS if popup else [],
    )


@mensagens_bp.route("/enviar", methods=["POST"])
def enviar():
    return redirect(url_for("mensagens.caixa"))
