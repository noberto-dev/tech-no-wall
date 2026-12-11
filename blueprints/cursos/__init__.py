from flask import Blueprint

cursos_bp = Blueprint("cursos", __name__, template_folder="templates", url_prefix="/cursos")

from blueprints.cursos import routes  # noqa: E402,F401  (registra as rotas)
