from datetime import datetime

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class Mensagem(Base):
    """Mensagem de um usuário para outro (ícone de envelope no perfil)."""

    __tablename__ = "mensagens"

    id: Mapped[int] = mapped_column(primary_key=True)
    remetente_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    destinatario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    assunto: Mapped[str] = mapped_column(String(100), default="Sem assunto")
    conteudo: Mapped[str] = mapped_column(Text)
    enviada_em: Mapped[datetime] = mapped_column(default=datetime.now)
    lida: Mapped[bool] = mapped_column(default=False)

    remetente: Mapped["Usuario"] = relationship(foreign_keys=[remetente_id])
    destinatario: Mapped["Usuario"] = relationship(foreign_keys=[destinatario_id])
