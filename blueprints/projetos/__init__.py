from flask import Blueprint

projetos_bp = Blueprint("projetos", __name__, template_folder="templates", url_prefix="/projetos")

from blueprints.projetos import routes  
