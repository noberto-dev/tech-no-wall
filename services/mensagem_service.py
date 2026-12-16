from sqlalchemy import func, select, update

from database import db
from models import Mensagem


def enviar(remetente, destinatario, assunto, conteudo):
    db.add(Mensagem(remetente=remetente, destinatario=destinatario,
                    assunto=assunto or "Sem assunto", conteudo=conteudo))
    db.commit()


def recebidas(usuario):
    """Mais recentes primeiro."""
    consulta = (select(Mensagem).where(Mensagem.destinatario_id == usuario.id)
                .order_by(Mensagem.enviada_em.desc(), Mensagem.id.desc()))
    return db.scalars(consulta).all()


def contar_nao_lidas(usuario):
    consulta = (select(func.count()).select_from(Mensagem)
                .where(Mensagem.destinatario_id == usuario.id, Mensagem.lida.is_(False)))
    return db.scalar(consulta)


def marcar_lidas(usuario):
    db.execute(update(Mensagem)
               .where(Mensagem.destinatario_id == usuario.id, Mensagem.lida.is_(False))
               .values(lida=True))
    db.commit()
