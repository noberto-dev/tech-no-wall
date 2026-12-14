from datetime import date
from typing import Optional

from sqlalchemy import Column, ForeignKey, String, Table, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

# "Colaboradores afiliados": um usuário ligado a outros usuários.
afiliacoes = Table(
    "afiliacoes",
    Base.metadata,
    Column("usuario_id", ForeignKey("usuarios.id"), primary_key=True),
    Column("colaborador_id", ForeignKey("usuarios.id"), primary_key=True),
)


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(120), unique=True)
    senha_hash: Mapped[str] = mapped_column(String(255))
    telefone: Mapped[str] = mapped_column(String(20))
    data_nascimento: Mapped[date]
    descricao: Mapped[Optional[str]] = mapped_column(Text)
    foto: Mapped[Optional[str]] = mapped_column(String(255))
    curso_id: Mapped[int] = mapped_column(ForeignKey("cursos.id"))

    curso: Mapped["Curso"] = relationship(back_populates="usuarios")
    participacoes: Mapped[list["Participacao"]] = relationship(
        back_populates="usuario", cascade="all, delete-orphan"
    )
    colaboradores: Mapped[list["Usuario"]] = relationship(
        secondary=afiliacoes,
        primaryjoin=lambda: Usuario.id == afiliacoes.c.usuario_id,
        secondaryjoin=lambda: Usuario.id == afiliacoes.c.colaborador_id,
    )

    @property
    def projetos(self):
        return [participacao.projeto for participacao in self.participacoes]

    @property
    def idade(self):
        """Calculada a cada acesso: muda sozinha a cada aniversário."""
        hoje = date.today()
        nasc = self.data_nascimento
        return hoje.year - nasc.year - ((hoje.month, hoje.day) < (nasc.month, nasc.day))
