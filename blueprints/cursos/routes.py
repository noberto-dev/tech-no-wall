from flask import flash, request

from blueprints.cursos import cursos_bp
from blueprints.utils import login_obrigatorio, usuario_logado, voltar_ao_perfil
from services import curso_service, usuario_service


@cursos_bp.route("/definir", methods=["POST"])
@login_obrigatorio
def definir():
    curso = curso_service.buscar(request.form.get("curso", type=int))
    if curso is None:
        return voltar_ao_perfil("curso", "Selecione um curso.")
    usuario_service.atualizar(usuario_logado(), curso=curso)
    flash("Curso atualizado.")
    return voltar_ao_perfil()
