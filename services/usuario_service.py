from sqlalchemy import select
from werkzeug.security import check_password_hash, generate_password_hash

from database import db
from models import Usuario


def buscar(usuario_id):
    return db.get(Usuario, usuario_id)


def buscar_por_email(email):
    return db.scalar(select(Usuario).where(Usuario.email == email.strip().lower()))


def listar(exceto=()):
    """Todos os usuários por ordem de nome, menos os de `exceto`. Alimenta as sugestões de email."""
    ignorados = {u.id for u in exceto}
    usuarios = db.scalars(select(Usuario).order_by(Usuario.nome)).all()
    return [u for u in usuarios if u.id not in ignorados]


def buscar_por_nome(nome):
    """Pode haver mais de uma pessoa com o mesmo nome: devolve uma lista."""
    return [u for u in db.scalars(select(Usuario)) if u.nome.casefold() == nome.casefold()]


def criar(nome, email, senha, telefone, data_nascimento, curso):
    usuario = Usuario(
        nome=nome,
        email=email.lower(),
        senha_hash=generate_password_hash(senha),
        telefone=telefone,
        data_nascimento=data_nascimento,
        curso=curso,
    )
    db.add(usuario)
    db.commit()
    return usuario


def autenticar(email, senha):
    usuario = buscar_por_email(email)
    if usuario and check_password_hash(usuario.senha_hash, senha):
        return usuario
    return None


def atualizar(usuario, **campos):
    for nome, valor in campos.items():
        setattr(usuario, nome, valor)
    db.commit()


def alternar_colaborador(usuario, outro):
    if outro in usuario.colaboradores:
        usuario.colaboradores.remove(outro)
    else:
        usuario.colaboradores.append(outro)
    db.commit()
