from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

# Cursos citados na página do IFRN Campus Caicó
CURSOS_PADRAO = [
    "Técnico em Informática para Internet",
    "Técnico em Eletrotécnica",
    "Técnico em Têxtil",
    "Técnico em Vestuário",
    "Licenciatura em Física",
    "Tecnologia em Design de Moda",
]


class Curso(Base):
    __tablename__ = "cursos"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100), unique=True)

    usuarios: Mapped[list["Usuario"]] = relationship(back_populates="curso")
