from flask import Blueprint

mensagens_bp = Blueprint("mensagens", __name__, template_folder="templates", url_prefix="/mensagens")

from blueprints.mensagens import routes  
