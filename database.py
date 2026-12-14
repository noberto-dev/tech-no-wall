from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, scoped_session, sessionmaker

CAMINHO_BANCO = Path(__file__).parent / "technowall.db"

engine = create_engine(f"sqlite:///{CAMINHO_BANCO}")


@event.listens_for(engine, "connect")
def ativar_chaves_estrangeiras(conexao, _registro):
    """O SQLite ignora FOREIGN KEY por padrão. Com isso, o banco recusa vínculos inexistentes."""
    cursor = conexao.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


Session = sessionmaker(bind=engine)
db = scoped_session(Session)  # uma sessão por requisição


class Base(DeclarativeBase):
    pass
