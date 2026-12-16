"""Funções usadas por mais de um blueprint."""
import uuid
from functools import wraps
from pathlib import Path

from flask import current_app, flash, g, redirect, request, session, url_for

from services import usuario_service

EXTENSOES_IMAGEM = {".png", ".jpg", ".jpeg", ".gif", ".webp"}


def usuario_logado():
    if "usuario" not in g:
        usuario_id = session.get("usuario_id")
        g.usuario = usuario_service.buscar(usuario_id) if usuario_id else None
    return g.usuario


def login_obrigatorio(funcao):
    @wraps(funcao)
    def protegida(*args, **kwargs):
        if usuario_logado() is None:
            flash("Entre na sua conta para continuar.")
            return redirect(url_for("usuarios.entrar"))
        return funcao(*args, **kwargs)

    return protegida


def campo(nome):
    """Valor de um campo do formulário, sem espaços sobrando."""
    return request.form.get(nome, "").strip()


def salvar_imagem(arquivo):
    """Grava em static/uploads. Devolve o nome do arquivo, ou None se não for imagem."""
    extensao = Path(arquivo.filename).suffix.lower() if arquivo else ""
    if extensao not in EXTENSOES_IMAGEM:
        return None
    pasta = Path(current_app.static_folder) / "uploads"
    pasta.mkdir(exist_ok=True)
    nome = f"{uuid.uuid4().hex}{extensao}"
    arquivo.save(pasta / nome)
    return nome


def voltar_ao_perfil(popup=None, erro=None):
    """Volta ao perfil. Com erro, reabre o popup mostrando a mensagem."""
    if erro:
        flash(erro)
        return redirect(url_for("usuarios.perfil", popup=popup))
    return redirect(url_for("usuarios.perfil"))
