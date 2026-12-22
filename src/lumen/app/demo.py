"""Streamlit demo: query box, ranked links, snippets, attachment-type badge, S0/S2/S5 toggle. [W4-2]

Run: streamlit run src/lumen/app/demo.py   (from the repo root; S4/S5 load bge-m3 on first use)
Corpus: paths.docs in configs/default.yaml, or the file named by the LUMEN_DOCS environment variable.

Privacy (docs/PROJECT_SPECIFICATION.md PR2). Snippets are built only from lines that are safe to show: each body or
attachment text is split into lines first, every line holding an MSSV is dropped (not just masked), and so are lines
that are only a person-style name (a student-list row wrapped onto its own line). Windows never cross an attachment
boundary. Titles are masked with the same helpers. Limits: a name with no MSSV on its line and not on a line of its
own (for example inside a sentence) cannot be detected, and lowercase or single-word names are not recognised.
"""
import html
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))   # so `streamlit run` finds the lumen package

from lumen.text.normalize import fold, tokens
from lumen.text.pii import has_mssv, looks_like_name_row, mask_mssv, scrub_student_rows

SYSTEMS = {"S0": "S0 site-style Boolean AND", "S2": "S2 BM25F", "S5": "S5 RRF(BM25F, dense)"}
HOSTS = {"ctsv.uit.edu.vn", "daa.uit.edu.vn"}
_PATH_ID = re.compile(r"^(?:daa/)?[a-z0-9][a-z0-9_.%/-]*$")
_HASH_ID = re.compile(r"^[0-9a-f]{12}$")


def url_of(doc: dict) -> str | None:
    """Stored source URL if it is https on a UIT host; else a link built from a recognised path id; else None."""
    u = doc.get("url") or ""
    sp = urlsplit(u)
    if sp.scheme == "https" and sp.hostname in HOSTS:
        return u
    did = doc.get("doc_id") or ""
    if _HASH_ID.match(did) or not _PATH_ID.match(did):
        return None
    return "https://daa.uit.edu.vn/" + did[4:] if did.startswith("daa/") else "https://ctsv.uit.edu.vn/" + did


def safe(text: str) -> str:
    return mask_mssv(scrub_student_rows(text or ""))


def _safe_words(text: str) -> list[str]:
    """Words of the lines that may be shown: MSSV lines and bare-name lines are dropped before splitting."""
    keep = [ln for ln in (text or "").splitlines() if not has_mssv(ln) and not looks_like_name_row(ln)]
    return " ".join(keep).split()


def _segments(doc: dict) -> list[tuple[str | None, str]]:
    """(source label, text); label None for the body, 'PDF'/'DOCX'/... per attachment, 'attachment' if type unknown."""
    segs = [(None, doc.get("body") or "")]
    atts = doc.get("attachments")
    if atts:
        for a in atts:
            ext = (a.get("ext") or "").lstrip(".").upper()
            segs.append((ext or "attachment", a.get("text") or ""))
    elif doc.get("attachment"):
        segs.append(("attachment", doc["attachment"]))
    return segs


def snippet(doc: dict, query: str, width: int = 240) -> tuple[str, str | None]:
    """Best 40-word window for the query inside one body or attachment text; second value is its source label."""
    q = set(tokens(query, stop=True))
    best, best_score, label = "", -1, None
    for lab, text in _segments(doc):
        words = _safe_words(text)
        for s in range(0, max(len(words), 1), 30):
            win = words[s:s + 40]
            score = len(q & set(tokens(" ".join(win))))
            if score > best_score:
                best, best_score, label = " ".join(win), score, lab
    return mask_mssv(best)[:width], label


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
        snip, source = snippet(d, query)
        rows.append({"rank": rank, "doc_id": doc_id, "url": url_of(d), "title": safe(d.get("title", "")),
                     "date": (d.get("date") or "")[:10], "snippet": snip, "source": source, "score": score})
    return rows


def _load():
    import streamlit as st
    from lumen.config import load_config
    from lumen.retrieve.systems import build, load_docs

    @st.cache_resource(show_spinner="Loading corpus and indexes")
    def get(system):
        cfg = load_config()
        cfg["paths"]["docs"] = os.environ.get("LUMEN_DOCS") or cfg["paths"]["docs"]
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
        st.info("Type a query. S0 mimics the site search (all words must match); S5 combines BM25F and dense ranking.")
        return
    for col, system in zip(st.columns(len(cols_pick)), cols_pick):
        with col:
            search, by_id = get(system)
            rows = results(search, by_id, query, k)
            st.subheader(SYSTEMS[system])
            if not rows:
                st.warning("No results.")
            for r in rows:
                badge = f" :red[from {r['source']}]" if r["source"] else ""
                head = f"[{r['title']}]({r['url']})" if r["url"] else r["title"]
                st.markdown(f"**{r['rank']}.** **{head}**{badge}  \n{r['date']}")
                st.markdown(f"<small>{highlight(r['snippet'], query)}</small>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
