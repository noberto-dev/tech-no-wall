from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class Participacao(Base):
    """Liga um usuário a um projeto e guarda a função dele."""

    __tablename__ = "participacoes"

    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), primary_key=True)
    projeto_id: Mapped[int] = mapped_column(ForeignKey("projetos.id"), primary_key=True)
    funcao: Mapped[str] = mapped_column(String(60), default="Participante")

    usuario: Mapped["Usuario"] = relationship(back_populates="participacoes")
    projeto: Mapped["Projeto"] = relationship(back_populates="participacoes")
