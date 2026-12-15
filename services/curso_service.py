from sqlalchemy import select

from database import db
from models import CURSOS_PADRAO, Curso


def listar():
    return db.scalars(select(Curso).order_by(Curso.nome)).all()


def buscar(curso_id):
    if curso_id is None:
        return None
    return db.get(Curso, curso_id)


def garantir_cursos():
    """Cadastra os cursos padrão que ainda não estiverem no banco."""
    existentes = set(db.scalars(select(Curso.nome)).all())
    db.add_all(Curso(nome=nome) for nome in CURSOS_PADRAO if nome not in existentes)
    db.commit()
