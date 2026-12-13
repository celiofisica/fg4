"""App da disciplina Física Geral IV (Física Moderna).

Todo o conteúdo vem de semanas.yaml. Para mudar textos, datas, vídeos ou
links de entrega, edite só aquele arquivo. Este aqui é só a "vitrine".
"""

from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import streamlit as st
import yaml

ARQUIVO_DADOS = Path(__file__).parent / "semanas.yaml"
FUSO_BRASILIA = timezone(timedelta(hours=-3))
DIAS = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]

st.set_page_config(page_title="Física Geral IV", page_icon="⚛️", layout="centered")


# ----------------------------------------------------------------- dados
@st.cache_data
def carregar(caminho: str, _versao: float) -> dict:
    with open(caminho, encoding="utf-8") as f:
        return yaml.safe_load(f)


try:
    dados = carregar(str(ARQUIVO_DADOS), ARQUIVO_DADOS.stat().st_mtime)
except yaml.YAMLError as erro:
    st.error("O arquivo semanas.yaml tem um erro de digitação e o app não conseguiu lê-lo.")
    st.code(str(erro))
    st.caption("Confira o recuo (espaços) e as aspas perto da linha indicada acima.")
    st.stop()

disc = dados.get("disciplina", {}) or {}
semanas = dados.get("semanas", []) or []
padrao = disc.get("link_entrega_padrao", {}) or {}


def ler_data(texto):
    try:
        return datetime.strptime(str(texto).strip(), "%d/%m/%Y").date()
    except (ValueError, TypeError):
        return None


def data_bonita(texto):
    d = ler_data(texto)
    return f"{DIAS[d.weekday()]}, {d.strftime('%d/%m/%Y')}" if d else None


def hoje():
    return datetime.now(FUSO_BRASILIA).date()


def semana_atual():
    inicio = ler_data(disc.get("inicio_semestre"))
    if not inicio:
        return None
    n = (hoje() - inicio).days // 7 + 1
    return min(max(n, 1), len(semanas))


def link_entrega(semana, tipo):
    proprio = ((semana.get("entrega") or {}).get(tipo) or "").strip()
    return proprio or (padrao.get(tipo) or "").strip()


def eh_prova(semana):
    return semana.get("tipo") == "prova"


def rotulo(semana):
    if eh_prova(semana):
        return f"Semana {semana['numero']} · {semana['titulo']}"
    return f"Semana {semana['numero']} · Cap. {semana['capitulo']} · {semana['titulo']}"


# ----------------------------------------------------------------- barra lateral
st.sidebar.title("Física Geral IV")
linha = " · ".join(x for x in [disc.get("periodo"), disc.get("professor")] if x)
if linha:
    st.sidebar.caption(linha)

pagina = st.sidebar.radio("Ir para", ["Semana", "Cronograma", "Como entregar"])

numeros = [s["numero"] for s in semanas]
atual = semana_atual()
try:
    pedida = int(st.query_params.get("semana", 0))
except ValueError:
    pedida = 0
inicial = pedida if pedida in numeros else (atual or numeros[0])

escolhida = st.sidebar.selectbox(
    "Semana",
    numeros,
    index=numeros.index(inicial),
    format_func=lambda n: f"Semana {n}" + ("  (atual)" if n == atual else ""),
)
st.query_params["semana"] = str(escolhida)

if disc.get("link_apostila"):
    st.sidebar.link_button("Abrir a apostila", disc["link_apostila"], width="stretch")

st.sidebar.divider()
st.sidebar.markdown(
    "**VAV e DALET:** cada uma no **seu link de entrega**, "
    "**escrita à mão** e **escaneada em PDF**, com link aberto. "
    "Comece respondendo à mão as **perguntas de controle** dos vídeos."
)


# ----------------------------------------------------------------- blocos
def aviso_entrega():
    st.info(
        "**Como entregar:** a VAV e a DALET desta semana são feitas a partir dos vídeos "
        "e entregues **cada uma no seu próprio link** (aba *Entregar*). "
        "A tarefa vale só se estiver **escrita à mão e escaneada em PDF**, "
        "num link seu e aberto a qualquer pessoa. Comece respondendo à mão a "
        "**pergunta de controle** de cada vídeo.\n\n"
        "*Por que à mão?* Um resumo feito por IA pode ser entregue sem que o vídeo "
        "tenha sido assistido. Escrevendo à mão você lê, organiza e passa o conteúdo "
        "pela cabeça, e é isso que gera aprendizado.",
        icon="✍️",
    )


def mostrar_video(v):
    nome = f"**{v['codigo']}** · {v['titulo']}"
    if v.get("opcional"):
        nome += "  *(opcional)*"
    st.markdown(nome)
    info = [x for x in [v.get("canal"), v.get("duracao")] if x]
    if v.get("idioma") == "EN":
        info.append("em inglês: ative as legendas (dá para traduzir automaticamente)")
    if v.get("obs"):
        info.append(v["obs"])
    if info:
        st.caption(" · ".join(info))
    if v.get("url"):
        st.video(v["url"])
        st.markdown(f"[Abrir no YouTube]({v['url']})")
    else:
        st.warning("Link do vídeo ainda não cadastrado.")
    if v.get("pergunta"):
        st.markdown(f"✍️ **Pergunta de controle:** {v['pergunta']}")
    st.write("")


def caixa_entrega(semana, tipo, nome, codigos):
    st.subheader(nome)
    st.caption(f"Feita a partir dos vídeos {codigos}")
    link = link_entrega(semana, tipo)
    if link:
        st.link_button(f"Entregar a {nome} da semana {semana['numero']}", link,
                       type="primary", width="stretch")
    else:
        st.warning("O link de entrega ainda não foi publicado. Volte mais tarde.", icon="⏳")


def pagina_semana(semana):
    if eh_prova(semana):
        st.title(f"Semana {semana['numero']}")
        st.header(semana["titulo"])
        if data_bonita(semana.get("data_prova")):
            st.markdown(f"**Data da prova:** {data_bonita(semana['data_prova'])}")
        else:
            st.markdown("**Data da prova:** a definir")
        if data_bonita(semana.get("data_entrega")):
            st.markdown(f"**Entrega do relatório:** {data_bonita(semana['data_entrega'])}")
        st.markdown(semana.get("texto", ""))
        return

    st.caption(f"Semana {semana['numero']} · Capítulo {semana['capitulo']} da apostila")
    st.title(semana["titulo"])

    prazo = data_bonita(semana.get("data_entrega"))
    if prazo:
        st.markdown(f"**Prazo da VAV e da DALET:** {prazo}")
        if ler_data(semana["data_entrega"]) < hoje():
            st.caption("O prazo já passou. Veja a recuperação paralela em *Como entregar*.")
    else:
        st.markdown("**Prazo da VAV e da DALET:** a definir")

    aviso_entrega()

    aba_resumo, aba_vav, aba_dalet, aba_entrega = st.tabs(
        ["Resumo", "Vídeos VAV", "Vídeo DALET", "Entregar"]
    )

    with aba_resumo:
        st.markdown(semana.get("resumo", ""))
        if semana.get("formulas"):
            st.markdown("##### Fórmulas da semana")
            for f in semana["formulas"]:
                st.latex(f)
        if semana.get("topicos"):
            st.markdown("##### Tópicos")
            st.markdown("\n".join(f"- {t}" for t in semana["topicos"]))
        if semana.get("experimento"):
            st.markdown(f"##### Experimento da apostila\n{semana['experimento']}")
        st.caption(
            f"Leia o capítulo {semana['capitulo']} da apostila e o mesmo tema no "
            "livro-texto (sugestão: Halliday, vol. 4) antes dos vídeos."
        )

    videos = semana.get("videos", {}) or {}
    with aba_vav:
        st.caption("V.1 = aula conceitual do tema · V.2 = experimento ou demonstração")
        for v in videos.get("vav", []):
            mostrar_video(v)

    with aba_dalet:
        st.caption("D.1 = documentário, história ou aplicação")
        for v in videos.get("dalet", []):
            mostrar_video(v)

    with aba_entrega:
        st.markdown(
            "Cada atividade tem **o seu próprio link de entrega**. "
            "Envie o PDF da VAV no link da VAV e o PDF da DALET no link da DALET."
        )
        cod_vav = ", ".join(v["codigo"] for v in videos.get("vav", []) if not v.get("opcional"))
        cod_dalet = ", ".join(v["codigo"] for v in videos.get("dalet", []))
        col1, col2 = st.columns(2)
        with col1:
            caixa_entrega(semana, "vav", "VAV", cod_vav)
        with col2:
            caixa_entrega(semana, "dalet", "DALET", cod_dalet)

        st.markdown("##### Antes de enviar, confira")
        n = semana["numero"]
        itens = [
            "Fiz a tarefa **à mão**, no meu caderno.",
            "Respondi à mão a **pergunta de controle** de cada vídeo da atividade.",
            "Escrevi no topo: nome, turma, semana e se é VAV ou DALET.",
            "Escaneei as folhas num **PDF** legível.",
            "O PDF está numa conta **minha** e o link está **aberto a qualquer pessoa**.",
            "Testei o link numa janela anônima e ele abriu.",
        ]
        marcados = [st.checkbox(t, key=f"chk-{n}-{i}") for i, t in enumerate(itens)]
        if all(marcados):
            st.success("Tudo certo. Agora é só colar o link no formulário de entrega.")


def pagina_cronograma():
    st.title("Cronograma")
    if atual:
        st.caption(f"Hoje estamos na semana {atual}.")
    linhas = []
    for s in semanas:
        if eh_prova(s):
            tema = s["titulo"]
            prazo = data_bonita(s.get("data_prova")) or "a definir"
        else:
            tema = f"Cap. {s['capitulo']} – {s['titulo']}"
            prazo = data_bonita(s.get("data_entrega")) or "a definir"
        linhas.append({
            "Semana": s["numero"],
            "Tema": tema,
            "Prazo / data": prazo,
            "Entrega VAV": "" if eh_prova(s) else (link_entrega(s, "vav") or None),
            "Entrega DALET": "" if eh_prova(s) else (link_entrega(s, "dalet") or None),
        })
    st.dataframe(
        linhas,
        hide_index=True,
        width="stretch",
        column_config={
            "Semana": st.column_config.NumberColumn(width="small"),
            "Tema": st.column_config.TextColumn(width="large"),
            "Entrega VAV": st.column_config.LinkColumn(display_text="abrir"),
            "Entrega DALET": st.column_config.LinkColumn(display_text="abrir"),
        },
    )
    st.caption("Links vazios ainda não foram publicados pelo professor.")


# ----------------------------------------------------------------- roteamento
if not semanas:
    st.warning("Nenhuma semana cadastrada em semanas.yaml.")
elif pagina == "Semana":
    pagina_semana(next(s for s in semanas if s["numero"] == escolhida))
elif pagina == "Cronograma":
    pagina_cronograma()
else:
    st.title("Como entregar a VAV e a DALET")
    st.markdown(dados.get("como_entregar", ""))
