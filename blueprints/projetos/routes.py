from datetime import date

from flask import abort, redirect, render_template, request, url_for

from blueprints import mock
from blueprints.projetos import projetos_bp

OUTRO = "__outro__"  # valor da opção "Outro" na lista de categorias


def _buscar(projeto_id):
    projeto = next((p for p in mock.PROJETOS if p.id == projeto_id), None)
    if projeto is None:
        abort(404)
    return projeto


@projetos_bp.route("/")
def lista():
    por_categoria = [(p.categoria, 1) for p in mock.PROJETOS]
    resumo = {"projetos": len(mock.PROJETOS), "pessoas": 2, "por_categoria": por_categoria}
    return render_template("projetos/lista.html", busca="", categoria="",
                           categorias=[nome for nome, _ in por_categoria],
                           resumo=resumo, projetos=mock.PROJETOS)


@projetos_bp.route("/<int:projeto_id>")
def detalhe(projeto_id):
    return render_template("projetos/detalhe.html", projeto=_buscar(projeto_id))


def _formulario(projeto):
    dono = mock.ANA
    dados = {"nome": "", "categoria": "", "data_criacao": date.today().isoformat(),
             "link_repositorio": "", "descricao": ""}
    equipe = []
    if projeto:
        dados = {"nome": projeto.nome, "categoria": projeto.categoria,
                 "data_criacao": projeto.data_criacao.isoformat(),
                 "link_repositorio": projeto.link_repositorio or "", "descricao": projeto.descricao}
        equipe = [(p.usuario, p.funcao) for p in projeto.participacoes if p.usuario is not dono]
    return render_template(
        "projetos/formulario.html", projeto=projeto, dados=dados, equipe=equipe,
        nova={"nome": "", "email": "", "funcao": ""}, dono=dono, minha_funcao="Criador",
        hoje=date.today().isoformat(), categorias=["Aplicativo mobile", "Web"], outro=OUTRO,
        outro_escolhido=False, categoria_outra="", sugestoes=mock.USUARIOS, imagem=None,
    )


# ===== Criar e editar usam o mesmo formulário (provisório: só "salvar" sai da página) =====

@projetos_bp.route("/novo", methods=["GET", "POST"])
def novo():
    if request.method == "POST" and request.form.get("acao") == "salvar":
        return redirect(url_for("projetos.lista"))
    return _formulario(None)


@projetos_bp.route("/<int:projeto_id>/editar", methods=["GET", "POST"])
def editar(projeto_id):
    projeto = _buscar(projeto_id)
    if request.method == "POST" and request.form.get("acao") == "salvar":
        return redirect(url_for("projetos.detalhe", projeto_id=projeto_id))
    return _formulario(projeto)


# ===== Ações a partir do perfil (provisório: só voltam para o perfil) =====

@projetos_bp.route("/vincular", methods=["POST"])
def vincular():
    return redirect(url_for("usuarios.perfil"))


@projetos_bp.route("/<int:projeto_id>/deletar", methods=["POST"])
def deletar(projeto_id):
    return redirect(url_for("usuarios.perfil"))
