"""Dados de exemplo para navegar pelas telas antes de existir banco de dados.

Provisório: some quando as rotas passarem a usar os services.
"""
from datetime import date, datetime
from types import SimpleNamespace as Obj

CURSOS = [
    Obj(id=1, nome="Técnico em Informática para Internet"),
    Obj(id=2, nome="Técnico em Eletrotécnica"),
]


def _usuario(pk, nome, curso):
    return Obj(id=pk, nome=nome, email=f"{nome.split()[0].lower()}@exemplo.com",
               telefone="(84) 99999-0001", idade=18, descricao="Descrição de exemplo.",
               foto=None, curso=curso, projetos=[], colaboradores=[])


ANA = _usuario(1, "Ana Souza", CURSOS[0])
BRUNO = _usuario(2, "Bruno Lima", CURSOS[0])
CARLA = _usuario(3, "Carla Medeiros", CURSOS[1])
USUARIOS = [ANA, BRUNO, CARLA]
ANA.colaboradores = [BRUNO, CARLA]
BRUNO.colaboradores = [ANA]


def _projeto(pk, nome, categoria, equipe):
    return Obj(id=pk, nome=nome, categoria=categoria, data_criacao=date(2026, 11, 1),
               link_repositorio="https://github.com/", descricao="Descrição de exemplo do projeto.",
               imagem=None, dono_id=ANA.id,
               participacoes=[Obj(usuario=usuario, funcao=funcao) for usuario, funcao in equipe])


PROJETOS = [
    _projeto(1, "TechNoWall", "Web", [(ANA, "Back-end"), (BRUNO, "Front-end")]),
    _projeto(2, "Agenda Escolar", "Aplicativo mobile", [(ANA, "Testes"), (BRUNO, "Desenvolvimento")]),
]
ANA.projetos = PROJETOS

MENSAGENS = [
    Obj(id=1, assunto="Bem-vinda ao grupo!", conteudo="Oi, Ana! Já subi a tela inicial. Dá uma olhada?",
        enviada_em=datetime(2026, 12, 8, 10, 30), lida=False, remetente=BRUNO),
    Obj(id=2, assunto="Reunião de quinta", conteudo="A reunião continua de pé na quinta.",
        enviada_em=datetime(2026, 12, 7, 15, 0), lida=True, remetente=CARLA),
]
