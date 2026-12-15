import secrets

from flask import Flask, session, url_for
from markupsafe import Markup

import models  # noqa: F401  (registra as tabelas)
from blueprints.cursos import cursos_bp
from blueprints.main import main_bp
from blueprints.mensagens import mensagens_bp
from blueprints.projetos import projetos_bp
from blueprints.usuarios import usuarios_bp
from database import Base, db, engine
from services import curso_service


def csrf_token():
    """Token que impede que outro site envie formulários em nome do usuário."""
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    return session["csrf"]


def icone(nome):
    """Ícone de static/img/<nome>.png. Nos templates: {{ icone("mais") }}"""
    return Markup('<img class="icone icone-{}" src="{}" alt="" aria-hidden="true">').format(
        nome, url_for("static", filename=f"img/{nome}.png"))


def create_app():
    app = Flask(__name__)
    # Chave apenas para desenvolvimento. Trocar antes de publicar.
    app.secret_key = "dev-technowall"

    Base.metadata.create_all(engine)
    curso_service.garantir_cursos()
    db.remove()

    app.register_blueprint(main_bp)
    app.register_blueprint(usuarios_bp)
    app.register_blueprint(projetos_bp)
    app.register_blueprint(cursos_bp)
    app.register_blueprint(mensagens_bp)

    app.jinja_env.globals["csrf_token"] = csrf_token
    app.jinja_env.globals["icone"] = icone

    @app.context_processor
    def estado_da_navegacao():
        # Provisório: sem banco ainda, "logado" só marca que a tela de login foi enviada.
        return {"logado": bool(session.get("logado"))}

    @app.teardown_appcontext
    def fechar_sessao(_erro=None):
        db.remove()

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
