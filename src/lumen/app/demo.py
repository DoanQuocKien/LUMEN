"""Streamlit demo: query box, ranked links, snippets, 'from PDF' badge, S0 vs S5 toggle. [W4-2]

Run: streamlit run src/lumen/app/demo.py   (from the repo root; S4/S5 load bge-m3 on first use)
Student IDs and names are masked in every snippet (docs/PROJECT_SPECIFICATION.md PR2).
"""
import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))   # so `streamlit run` finds the lumen package

from lumen.text.normalize import fold, tokens
from lumen.text.pii import mask_mssv, scrub_student_rows

SYSTEMS = {"S0": "S0 site-style Boolean AND", "S2": "S2 BM25F", "S5": "S5 RRF(BM25F, dense)"}


def url_of(doc_id: str) -> str:
    """doc ids are URL paths; 'daa/...' pages live on daa.uit.edu.vn."""
    host = "https://daa.uit.edu.vn/" + doc_id[4:] if doc_id.startswith("daa/") else "https://ctsv.uit.edu.vn/" + doc_id
    return host


def safe(text: str) -> str:
    return mask_mssv(scrub_student_rows(text or ""))


def snippet(doc: dict, query: str, width: int = 240) -> tuple[str, bool]:
    """Best window of body or attachment text for the query; second value says it came from an attachment."""
    q = set(tokens(query, stop=True))
    best, best_score, from_att = "", -1, False
    for field in ("body", "attachment"):
        words = (doc.get(field) or "").split()
        step = 30
        for s in range(0, max(len(words), 1), step):
            win = words[s:s + 40]
            score = len(q & set(tokens(" ".join(win))))
            if score > best_score:
                best, best_score, from_att = " ".join(win), score, field == "attachment"
    return safe(best)[:width], from_att


def highlight(text: str, query: str) -> str:
    """HTML-escape, then bold whole words that match a query term (accent-insensitive)."""
    q = set(tokens(query, stop=True))
    out = []
    for part in re.split(r"(\s+)", text):
        w = fold(re.sub(r"\W+", "", part))
        out.append(f"<b>{html.escape(part)}</b>" if w and w in q else html.escape(part))
    return "".join(out)


def results(search, docs_by_id: dict, query: str, k: int = 10) -> list[dict]:
    rows = []
    for rank, (doc_id, score) in enumerate(search(query, k), 1):
        d = docs_by_id[doc_id]
        snip, from_pdf = snippet(d, query)
        rows.append({"rank": rank, "doc_id": doc_id, "url": url_of(doc_id), "title": safe(d.get("title", "")),
                     "date": (d.get("date") or "")[:10], "snippet": snip, "from_pdf": from_pdf, "score": score})
    return rows


def _load():
    import streamlit as st
    from lumen.config import load_config
    from lumen.retrieve.systems import build, load_docs

    @st.cache_resource(show_spinner="Loading corpus and indexes")
    def get(system):
        cfg = load_config()
        docs = load_docs(cfg)
        return build(system, docs, cfg), {d["doc_id"]: d for d in docs}
    return st, get


def main():
    st, get = _load()
    st.set_page_config(page_title="LUMEN", layout="wide")
    st.title("LUMEN: searching UIT student-affairs posts")
    query = st.text_input("Query", placeholder="e.g. học bổng khuyến khích học tập HK1 2026-2027")
    cols_pick = st.multiselect("Systems to compare", list(SYSTEMS), default=["S0", "S5"], format_func=SYSTEMS.get)
    k = st.slider("Results", 5, 20, 10)
    if not query.strip() or not cols_pick:
        st.info("Type a query. S0 mimics the site search (all words must match); S5 is the best ranked system on our dev set.")
        return
    for col, system in zip(st.columns(len(cols_pick)), cols_pick):
        with col:
            search, by_id = get(system)
            rows = results(search, by_id, query, k)
            st.subheader(SYSTEMS[system])
            if not rows:
                st.warning("No results.")
            for r in rows:
                badge = " :red[from PDF]" if r["from_pdf"] else ""
                st.markdown(f"**{r['rank']}. [{r['title']}]({r['url']})**{badge}  \n{r['date']}")
                st.markdown(f"<small>{highlight(r['snippet'], query)}</small>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
