from flask import redirect, url_for

from blueprints.cursos import cursos_bp


@cursos_bp.route("/definir", methods=["POST"])
def definir():
    return redirect(url_for("usuarios.perfil"))
