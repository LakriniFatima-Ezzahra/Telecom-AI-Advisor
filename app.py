"""Interface locale de Telecom AI Advisor."""

import base64
import csv
import io
import re
from html import escape

import pymupdf
import streamlit as st
from core import ROOT, OPS, QUESTIONS, search, norm
import rag

st.set_page_config(page_title="Telecom AI Advisor", layout="wide", page_icon="📡")
state = st.session_state
state.setdefault("question", QUESTIONS[0])
state.setdefault("history", [])
state.setdefault("revision", 0)


@st.cache_resource
def engine():
    return rag.index()


@st.cache_data(max_entries=20)
def page_image(filename, number):
    with pymupdf.open(ROOT / "data" / filename) as doc:
        page = doc[number - 1]
        return page.get_pixmap(matrix=pymupdf.Matrix(1.7, 1.7)).tobytes("png")


@st.dialog("Vérifier dans le catalogue", width="large")
def proof(offer):
    file = offer["source"]
    st.markdown(
        f"**{offer['operator']} · {offer['title']}** — page PDF {offer['page']}"
    )
    st.image(page_image(file, offer["page"]), width="stretch")
    st.download_button(
        "Télécharger le catalogue", (ROOT / "data" / file).read_bytes(), file
    )


def scenario(index):
    state.question = QUESTIONS[index]
    state.update(op="", client="", service="", budget=0, speed=0, volume=0)
    state.revision += 1


def restore(q):
    state.question = q
    state.revision += 1


def export(rows):
    out = io.StringIO()
    writer = csv.writer(out, delimiter=";")
    writer.writerow(
        [
            "Réf.",
            "Opérateur",
            "Offre",
            "Public",
            "DH/mois",
            "Go",
            "Mb/s",
            "Conditions",
            "PDF",
            "Page",
        ]
    )
    for a in rows:
        writer.writerow(
            [
                a[k] or ""
                for k in (
                    "id",
                    "operator",
                    "title",
                    "public",
                    "price",
                    "go",
                    "speed",
                    "detail",
                    "source",
                    "page",
                )
            ]
        )
    return out.getvalue().encode("utf-8-sig")


def wave():
    lines = []
    for i in range(21):
        y = 28 + 4 * i
        lines.append(
            f'<path d="M0 {y} C120 {y+100},200 {140-6*i},290 {65-i*2} S420 {100+i*3},520 {i*5}" />'
        )
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="520" height="160" fill="none" stroke="#58e8d1" opacity=".54">'
        + "".join(lines)
        + "</svg>"
    )
    return base64.b64encode(svg.encode()).decode()


st.markdown(
    "<style>"
    + (ROOT / "style.css").read_text(encoding="utf8").replace("WAVES", wave())
    + "</style>",
    unsafe_allow_html=True,
)
for name in OPS:
    if not (ROOT / "data" / f"{name}.pdf").is_file():
        st.error(f"Catalogue manquant dans data : {name}.pdf")
        st.stop()
with st.sidebar:
    st.markdown(
        '<div class="brand"><b>TA</b> Telecom AI Advisor</div>', unsafe_allow_html=True
    )
    st.markdown(
        '<div class="filters">FILTRES DE RECHERCHE</div>', unsafe_allow_html=True
    )
    op = st.selectbox(
        "Opérateur",
        [""] + list(OPS),
        format_func=lambda k: OPS.get(k, "Tous les opérateurs"),
        key="op",
    )
    client = st.selectbox(
        "Clientèle",
        ["", "Particulier", "Entreprise"],
        format_func=lambda k: k or "Toutes",
        key="client",
    )
    labels = {
        "": "Automatique",
        "mobile": "Forfaits mobiles",
        "internet": "Accès Internet",
        "data": "Data",
        "vpn": "VPN",
    }
    service = st.selectbox(
        "Service", list(labels), format_func=labels.get, key="service"
    )
    budget = st.number_input("Budget mensuel (DH)", 0, 100000, step=10, key="budget")
    volume = st.number_input("Volume minimal (Go)", 0, 10000, key="volume")
    speed = st.number_input("Débit minimal (Mb/s)", 0, 10000, step=10, key="speed")
    st.caption("0 = aucune limite. Les frais ponctuels sont exclus du budget.")
    st.button("Réinitialiser", on_click=scenario, args=(0,), width="stretch")
    st.divider()
    ai = st.toggle(
        "RAG avec Ollama",
        help="Active MiniLM, ChromaDB et Qwen. Voir README.md pour l’installation.",
    )
    st.caption("Qwen 2.5 · 3B" if ai else "Mode local · 31 fiches tarifaires")
    with st.expander("Catalogues PDF"):
        for key, label in OPS.items():
            st.download_button(
                label,
                (ROOT / "data" / f"{key}.pdf").read_bytes(),
                f"{key}.pdf",
                key=key,
            )
    if state.history:
        with st.expander("Historique de la session"):
            for i, q in enumerate(state.history):
                st.button(q, key=f"hist{i}", on_click=restore, args=(q,))
            st.button("Effacer", on_click=state.history.clear)

st.markdown(
    """<div class="hero"><small>MAROC &nbsp; · &nbsp; 3 OPÉRATEURS &nbsp; · &nbsp; 31 OFFRES</small>
<div>Trouvez votre offre télécom</div>Comparez les tarifs et les débits, puis vérifiez les conditions dans les catalogues.</div>""",
    unsafe_allow_html=True,
)
with st.form("ask", border=False):
    field, send = st.columns([5, 1.15], vertical_alignment="bottom")
    q = field.text_input(
        "Votre besoin",
        key="question",
        label_visibility="collapsed",
        placeholder="Ex. Fibre 200 Mb/s pour 500 DH",
    )
    submitted = send.form_submit_button("Rechercher", type="primary", width="stretch")
if submitted:
    state.revision += 1
    if q.strip():
        state.history = ([q] + [x for x in state.history if x != q])[:8]
for i, (col, label) in enumerate(
    zip(
        st.columns(3), ["Forfaits mobiles", "Data entreprise", "Internet professionnel"]
    )
):
    col.button(
        label,
        on_click=scenario,
        args=(i,),
        width="stretch",
        help="Charger ce scénario et remettre les filtres à zéro",
    )
if not q.strip():
    st.info("Saisissez une demande ou choisissez un scénario.")
    st.stop()
query = q
if (
    len(state.history) > 1
    and q == state.history[0]
    and re.match(r"^(et |avec |moins de )", norm(q))
):
    query = (
        re.sub(r"\d+\s*(dh|mad|dirhams?)", "", state.history[1], flags=re.I) + " " + q
    )
    st.caption("Recherche contextualisée · " + query)
if speed and not service and query == QUESTIONS[0]:
    query = "Internet"
    st.caption("Recherche par débit · accès Internet")
result = search(query, budget, op, service, client)
rows = [a for a in result["rows"] if a["go"] >= volume and a["speed"] >= speed]
if not rows:
    st.warning(
        "Aucune fiche ne satisfait tous ces critères. Vérifiez le service, la clientèle et le budget."
    )
    if client == "Entreprise" or "entrepris" in norm(query):
        st.info("La brochure inwi fournie concerne uniquement les particuliers.")
    st.stop()
key = (query, budget, op, service, client, volume, speed, ai, state.revision)
if ai and state.get("last") != key:
    state.answer = ""
    state.evidence = []
    state.problem = ""
    try:
        with st.spinner("Recherche dans ChromaDB et classement par Qwen…"):
            state.evidence = rag.retrieve(engine(), query, rows)
            state.answer = rag.generate(query, state.evidence, "qwen2.5:3b")
    except Exception as exc:
        state.problem = str(exc)[:270]
    state.last = key
if ai:
    if state.problem:
        st.warning("Mode local de secours · " + state.problem)
    else:
        st.markdown("#### Sélection de Qwen")
        st.write(state.answer)
    if state.evidence:
        with st.expander("Passages et fiches retrouvés"):
            for ident, body, meta in state.evidence:
                st.caption(f"{ident} · {meta['source']} · p. {meta['page']}")
                st.text(body)

count = len(rows)
st.markdown(
    f'<div class="results">Offres compatibles <b>{count}</b></div>',
    unsafe_allow_html=True,
)
if volume or speed:
    st.caption("Les valeurs absentes sont exclues lorsqu’un minimum est demandé.")
    if "grand public" in result["message"]:
        st.caption("inwi · La brochure fournie concerne les particuliers.")
else:
    st.caption(result["message"])
palette = {"orange": "#bd5208", "inwi": "#7f41b8", "iam": "#1468bd"}
for col, a in zip(st.columns(min(3, count)), rows):
    with col.container(border=True, key="card_" + a["op"] + "_" + a["id"]):
        price = (
            str(a["price"]) + " <small>DH / mois</small>"
            if a["price"]
            else "Prix inconnu"
        )
        st.markdown(
            f"""<div class="offer"><div class="operator" style="color:{palette[a['op']]}"><i></i>{a['operator']} <span>{a['public']}</span></div>
        <div class="name">{a['title']}</div><div class="price">{price}</div>
        <div class="detail">{escape(a['detail'])}</div></div>""",
            unsafe_allow_html=True,
        )
        if st.button(
            f"Voir la source · p. {a['page']}", key="view" + a["id"], width="stretch"
        ):
            proof(a)
with st.expander("Comparateur et export CSV", expanded=True):
    choices = {a["id"]: a for a in rows}
    chosen = st.multiselect(
        "Limiter la comparaison à certaines offres",
        list(choices),
        format_func=lambda k: choices[k]["operator"] + " · " + choices[k]["title"],
        placeholder="Toutes les offres compatibles",
    )
    selected = [choices[k] for k in chosen] or rows
    st.dataframe(
        [
            {
                "Opérateur": a["operator"],
                "Offre": a["title"],
                "DH/mois": a["price"],
                "Go": str(a["go"] or "—"),
                "Mb/s": str(a["speed"] or "—"),
                "Client": a["public"],
                "Source": f"{a['source']} p. {a['page']}",
            }
            for a in selected
        ],
        hide_index=True,
        width="stretch",
    )
    st.caption(
        "Un tiret ou une case vide indique une donnée non renseignée. Prix issus des catalogues fournis, à confirmer avant souscription."
    )
    left, right = st.columns(2)
    ref = left.selectbox(
        "Consulter une page",
        selected,
        format_func=lambda a: a["operator"] + " · " + a["title"],
    )
    if left.button("Ouvrir la page PDF"):
        proof(ref)
    right.download_button(
        "Exporter la sélection", export(selected), "offres.csv", "text/csv"
    )
