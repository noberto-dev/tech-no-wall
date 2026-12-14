"""Cria o banco e insere dados fictícios de demonstração.

    python seed.py             cria e popula (não mexe em um banco que já tem dados)
    python seed.py --recriar   apaga tudo e popula de novo

Todos os usuários têm a senha 123456. Exemplo de login: ana@exemplo.com
"""
import sys
from datetime import date, timedelta

from sqlalchemy import select
from werkzeug.security import generate_password_hash

from database import Base, Session, engine
from models import CURSOS_PADRAO, Curso, Mensagem, Participacao, Projeto, Usuario

SENHA = "123456"

INFORMATICA = "Técnico em Informática para Internet"
ELETROTECNICA = "Técnico em Eletrotécnica"
VESTUARIO = "Técnico em Vestuário"
FISICA = "Licenciatura em Física"
MODA = "Tecnologia em Design de Moda"

# nome, email, telefone, nascimento, curso, descrição
USUARIOS = [
    ("Ana Souza", "ana@exemplo.com", "(84) 99999-0001", date(2006, 3, 14), INFORMATICA,
     "Gosto de back-end e de organizar projetos em equipe."),
    ("Bruno Lima", "bruno@exemplo.com", "(84) 99999-0002", date(2005, 7, 2), INFORMATICA,
     "Front-end e aplicativos mobile."),
    ("Carla Medeiros", "carla@exemplo.com", "(84) 99999-0003", date(2006, 11, 25), INFORMATICA,
     "Design de interfaces e identidade visual."),
    ("Daniel Rocha", "daniel@exemplo.com", "(84) 99999-0004", date(2004, 1, 30), ELETROTECNICA,
     "Sensores, microcontroladores e automação."),
    ("Elisa Fernandes", "elisa@exemplo.com", "(84) 99999-0005", date(2005, 9, 8), VESTUARIO,
     "Modelagem e produção de roupas."),
    ("Felipe Araújo", "felipe@exemplo.com", "(84) 99999-0006", date(2003, 5, 19), FISICA,
     "Física aplicada e análise de dados."),
    ("Gabriela Nunes", "gabriela@exemplo.com", "(84) 99999-0007", date(2007, 2, 11), MODA,
     "Moda sustentável e fotografia de produto."),
    ("Heitor Costa", "heitor@exemplo.com", "(84) 99999-0008", date(2006, 8, 21), ELETROTECNICA,
     "Eletrônica e jogos educativos."),
]

# (quem, colaborador)
COLABORADORES = [
    ("ana@exemplo.com", "bruno@exemplo.com"), ("ana@exemplo.com", "carla@exemplo.com"),
    ("ana@exemplo.com", "daniel@exemplo.com"), ("bruno@exemplo.com", "ana@exemplo.com"),
    ("bruno@exemplo.com", "elisa@exemplo.com"), ("daniel@exemplo.com", "felipe@exemplo.com"),
    ("elisa@exemplo.com", "gabriela@exemplo.com"),
]

# nome, categoria, dono, descrição, criado há N dias, equipe [(email, função)]
PROJETOS = [
    ("TechNoWall", "Web", "ana@exemplo.com",
     "Plataforma para exibir projetos acadêmicos e conectar estudantes e profissionais.", 40,
     [("ana@exemplo.com", "Back-end"), ("bruno@exemplo.com", "Front-end"), ("carla@exemplo.com", "Design")]),
    ("Portal de Eventos do Campus", "Web", "carla@exemplo.com",
     "Agenda online de palestras, oficinas e feiras do campus, com inscrição.", 25,
     [("carla@exemplo.com", "Design"), ("ana@exemplo.com", "Back-end")]),
    ("Loja Virtual de Artesanato", "Web", "gabriela@exemplo.com",
     "Vitrine online para artesãs da região venderem seus produtos.", 12,
     [("gabriela@exemplo.com", "Fotografia"), ("elisa@exemplo.com", "Curadoria"), ("bruno@exemplo.com", "Front-end")]),
    ("Agenda Escolar", "Aplicativo mobile", "bruno@exemplo.com",
     "Aplicativo para organizar provas, trabalhos e horários de aula.", 33,
     [("bruno@exemplo.com", "Desenvolvimento"), ("ana@exemplo.com", "Testes"), ("heitor@exemplo.com", "Ideia")]),
    ("Horta Inteligente", "Robótica e IoT", "daniel@exemplo.com",
     "Sensores de umidade e irrigação automática para a horta da escola.", 50,
     [("daniel@exemplo.com", "Líder"), ("heitor@exemplo.com", "Eletrônica"), ("felipe@exemplo.com", "Análise de dados")]),
    ("Monitor de Energia", "Robótica e IoT", "felipe@exemplo.com",
     "Medidor de consumo elétrico dos laboratórios com painel de gráficos.", 18,
     [("felipe@exemplo.com", "Pesquisa"), ("daniel@exemplo.com", "Hardware")]),
    ("Catálogo de Moda Local", "Design e moda", "elisa@exemplo.com",
     "Catálogo digital de peças produzidas por estudantes de vestuário.", 21,
     [("elisa@exemplo.com", "Modelagem"), ("gabriela@exemplo.com", "Fotografia")]),
    ("Classificador de Resíduos", "Inteligência artificial", "felipe@exemplo.com",
     "Modelo que identifica o tipo de resíduo a partir de uma foto.", 9,
     [("felipe@exemplo.com", "Modelo"), ("ana@exemplo.com", "Integração")]),
    ("Jogo da Memória Educativo", "Jogo", "heitor@exemplo.com",
     "Jogo para ensinar símbolos de circuitos elétricos.", 5,
     [("heitor@exemplo.com", "Programação")]),
]

# remetente, destinatário, assunto, conteúdo, lida
MENSAGENS = [
    ("bruno@exemplo.com", "ana@exemplo.com", "Bem-vinda ao grupo!",
     "Oi, Ana! Já subi a tela inicial do TechNoWall. Dá uma olhada?", False),
    ("carla@exemplo.com", "ana@exemplo.com", "Cores do projeto",
     "Montei a paleta em branco, cinza e preto. Posso te mandar os arquivos?", False),
    ("daniel@exemplo.com", "ana@exemplo.com", "Reunião de quinta",
     "A reunião sobre a horta continua de pé na quinta, no laboratório.", True),
    ("ana@exemplo.com", "bruno@exemplo.com", "Re: Bem-vinda ao grupo!",
     "Vi sim, ficou ótima. Vou começar o cadastro hoje.", True),
]


def popular(recriar=False):
    if recriar:
        Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    with Session() as sessao:
        if sessao.scalar(select(Usuario).limit(1)):
            print("O banco já tem dados. Nada foi alterado (use --recriar para começar de novo).")
            return

        cursos = {curso.nome: curso for curso in sessao.scalars(select(Curso))}
        for nome in CURSOS_PADRAO:
            if nome not in cursos:
                cursos[nome] = Curso(nome=nome)
                sessao.add(cursos[nome])

        usuarios = {}
        for nome, email, telefone, nascimento, curso, descricao in USUARIOS:
            usuarios[email] = Usuario(
                nome=nome, email=email, telefone=telefone, data_nascimento=nascimento,
                descricao=descricao, curso=cursos[curso],
                senha_hash=generate_password_hash(SENHA),
            )
        sessao.add_all(usuarios.values())
        sessao.flush()  # gera os ids antes de criar os projetos

        for email, colaborador in COLABORADORES:
            usuarios[email].colaboradores.append(usuarios[colaborador])

        for nome, categoria, dono, descricao, dias, equipe in PROJETOS:
            projeto = Projeto(
                nome=nome, categoria=categoria, descricao=descricao,
                data_criacao=date.today() - timedelta(days=dias),
                dono_id=usuarios[dono].id,
            )
            sessao.add(projeto)
            for email, funcao in equipe:
                projeto.participacoes.append(Participacao(usuario=usuarios[email], funcao=funcao))

        for remetente, destinatario, assunto, conteudo, lida in MENSAGENS:
            sessao.add(Mensagem(remetente=usuarios[remetente], destinatario=usuarios[destinatario],
                                assunto=assunto, conteudo=conteudo, lida=lida))

        sessao.commit()
        print(f"Banco criado: {len(USUARIOS)} usuários, {len(PROJETOS)} projetos, "
              f"{len(MENSAGENS)} mensagens.")
        print(f"Entre com ana@exemplo.com e a senha {SENHA}.")


if __name__ == "__main__":
    popular(recriar="--recriar" in sys.argv)
