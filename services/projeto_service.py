from sqlalchemy import distinct, func, select

from database import db
from models import CATEGORIAS_PADRAO, Participacao, Projeto
from services.validacao import combina


def listar(busca="", categoria=""):
    projetos = db.scalars(select(Projeto).order_by(Projeto.criado_em.desc())).all()
    if categoria:
        projetos = [p for p in projetos if p.categoria.casefold() == categoria.casefold()]
    if busca:
        projetos = [p for p in projetos if combina(busca, p.nome, p.categoria, p.descricao)]
    return projetos


def resumo():
    """Totais da lista de projetos: quantidade, pessoas participando e projetos por categoria."""
    total = db.scalar(select(func.count()).select_from(Projeto))
    pessoas = db.scalar(select(func.count(distinct(Participacao.usuario_id))))
    consulta = (select(Projeto.categoria, func.count())
                .group_by(Projeto.categoria)
                .order_by(func.count().desc(), Projeto.categoria))
    por_categoria = [(categoria, quantidade) for categoria, quantidade in db.execute(consulta)]
    return {"projetos": total, "pessoas": pessoas, "por_categoria": por_categoria}


def categorias_em_uso():
    """Categorias que já têm projeto, para o filtro da lista."""
    return sorted(set(db.scalars(select(Projeto.categoria))), key=str.casefold)


def categorias():
    """Opções do formulário: as padrão mais as que outras pessoas já criaram."""
    conhecidas = {c.casefold() for c in CATEGORIAS_PADRAO}
    extras = [c for c in categorias_em_uso() if c.casefold() not in conhecidas]
    return CATEGORIAS_PADRAO + extras


def buscar(projeto_id):
    if projeto_id is None:
        return None
    return db.get(Projeto, projeto_id)


def buscar_por_nome(nome):
    return db.scalar(select(Projeto).where(Projeto.nome == nome))


def _definir_equipe(projeto, equipe):
    """equipe: lista de (usuario, funcao). Quem ficar de fora é desvinculado."""
    atuais = {p.usuario_id: p for p in projeto.participacoes}
    novas = []
    for usuario, funcao in equipe:
        participacao = atuais.get(usuario.id) or Participacao(usuario=usuario)
        participacao.funcao = funcao
        novas.append(participacao)
    projeto.participacoes = novas


def criar(dono, dados, equipe, imagem=None):
    projeto = Projeto(dono_id=dono.id, imagem=imagem, **dados)
    db.add(projeto)
    _definir_equipe(projeto, equipe)
    db.commit()
    return projeto


def atualizar(projeto, dados, equipe, imagem=None):
    for nome, valor in dados.items():
        setattr(projeto, nome, valor)
    if imagem:
        projeto.imagem = imagem
    _definir_equipe(projeto, equipe)
    db.commit()


def vincular(usuario, projeto, funcao):
    """Devolve False se a pessoa já participava."""
    if any(p.usuario_id == usuario.id for p in projeto.participacoes):
        return False
    projeto.participacoes.append(Participacao(usuario=usuario, funcao=funcao))
    db.commit()
    return True


def deletar(projeto):
    db.delete(projeto)
    db.commit()
