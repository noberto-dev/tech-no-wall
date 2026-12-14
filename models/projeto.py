from datetime import date, datetime
from typing import Optional

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

# Opções da lista de categoria. Quem escolher "Outro" digita a própria,
# e ela passa a aparecer na lista para os próximos projetos.
CATEGORIAS_PADRAO = [
    "Aplicativo mobile",
    "Design e moda",
    "Eletrotécnica",
    "Inteligência artificial",
    "Jogo",
    "Pesquisa científica",
    "Robótica e IoT",
    "Web",
]


class Projeto(Base):
    __tablename__ = "projetos"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120), unique=True)
    categoria: Mapped[str] = mapped_column(String(60))
    data_criacao: Mapped[date]
    link_repositorio: Mapped[Optional[str]] = mapped_column(String(255))
    descricao: Mapped[str] = mapped_column(Text)
    imagem: Mapped[Optional[str]] = mapped_column(String(255))
    dono_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    criado_em: Mapped[datetime] = mapped_column(default=datetime.now)  # para ordenar

    participacoes: Mapped[list["Participacao"]] = relationship(
        back_populates="projeto", cascade="all, delete-orphan"
    )
