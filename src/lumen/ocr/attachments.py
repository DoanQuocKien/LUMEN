"""Text from non-PDF attachments: images (Tesseract, cached like PDF pages), .docx and .xlsx. [W2-A finish]

Images use the same cache layout as ocr_pdf: <cache>/<sha1[:16] of the file>/p0001.<engine>.<lang>.json, and an
existing record is never overwritten. Old binary .doc is not supported (no converter on this machine): status
"unsupported". Output of every function: {"status": ok|failed|missing|unsupported, "text", "conf", "engine"}.
"""
from __future__ import annotations

import io
import json
from pathlib import Path

from PIL import Image

from lumen.ocr.engines import pdf_key, recognize_with_fallback

IMAGE_EXT = {"png", "jpg", "jpeg"}
OFFICE_EXT = {"docx", "xlsx"}
LEGACY_EXT = {"doc"}  # binary Word: reported as unsupported
Image.MAX_IMAGE_PIXELS = 200_000_000


def ocr_image(path: str | Path, engine, cache_dir: str | Path, lang: str = "vie", low_conf: float = 60.0,
              max_side: int = 4000) -> dict:
    """OCR one image. `engine` may be a name (read-only cache access) or an engine object."""
    ename = engine if isinstance(engine, str) else engine.name
    f = Path(cache_dir) / pdf_key(path) / f"p0001.{ename}.{lang}.json"
    if f.exists():
        try:
            rec = json.loads(f.read_text(encoding="utf-8"))
            return {"status": rec["status"], "text": rec.get("text", ""), "conf": rec.get("conf"), "engine": ename}
        except ValueError:
            pass  # truncated by an interrupted run: redo
    if isinstance(engine, str):
        return {"status": "missing", "text": "", "conf": None, "engine": ename}
    try:
        img = Image.open(path)
        img = img.convert("RGB")
        if max(img.size) > max_side:  # phone photos: Tesseract gains nothing above ~4k px
            s = max_side / max(img.size)
            img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
        r = recognize_with_fallback(engine, img, low_conf)
        rec = {"page": 0, "source": "ocr", "status": "ok", "engine": ename, **r}
    except Exception as e:  # noqa: BLE001 - corrupt/unsupported image: record and move on
        rec = {"page": 0, "source": "ocr", "status": "failed", "text": "", "conf": None, "engine": ename,
               "seconds": 0.0, "error": f"{type(e).__name__}: {e}"}
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(rec, ensure_ascii=False), encoding="utf-8")
    return {"status": rec["status"], "text": rec["text"], "conf": rec.get("conf"), "engine": ename}


def docx_text(path: str | Path) -> str:
    import docx

    d = docx.Document(str(path))
    parts = [p.text for p in d.paragraphs if p.text.strip()]
    for t in d.tables:
        for row in t.rows:
            cells, seen = [], set()
            for c in row.cells:  # merged cells repeat the same object
                if id(c._tc) not in seen:
                    seen.add(id(c._tc))
                    cells.append(c.text.strip().replace("\n", " "))
            if any(cells):
                parts.append(" | ".join(cells))
    return "\n".join(parts)


def xlsx_text(path: str | Path, max_rows: int = 2000) -> str:
    import openpyxl

    with open(path, "rb") as fh:  # cache files are *.body: openpyxl would reject the extension
        wb = openpyxl.load_workbook(io.BytesIO(fh.read()), read_only=True, data_only=True)
    parts = []
    for ws in wb.worksheets:
        parts.append(f"[{ws.title}]")
        for i, row in enumerate(ws.iter_rows(values_only=True)):
            if i >= max_rows:
                break
            cells = ["" if v is None else str(v).strip() for v in row]
            if any(cells):
                parts.append(" | ".join(cells).rstrip(" |"))
    wb.close()
    return "\n".join(parts)


def attachment_text(path: str | Path | None, ext: str, engine, cache_dir: str | Path, lang: str = "vie",
                    min_conf: float = 40.0) -> dict:
    """Dispatch on extension. `path` None means the file was never downloaded. OCR text of an image whose mean
    confidence is below `min_conf` (photos, decorative posters) is junk that would pollute retrieval: dropped,
    status "low_conf"."""
    ext = ext.lower()
    if path is None:
        return {"status": "not_downloaded", "text": "", "conf": None, "engine": None}
    if ext in IMAGE_EXT:
        r = ocr_image(path, engine, cache_dir, lang)
        if r["status"] == "ok" and (r["conf"] is None or r["conf"] < min_conf):
            return {**r, "status": "low_conf", "text": ""}
        return r
    if ext in OFFICE_EXT:
        try:
            text = docx_text(path) if ext == "docx" else xlsx_text(path)
            return {"status": "ok", "text": text, "conf": None, "engine": None}
        except Exception as e:  # noqa: BLE001
            return {"status": "failed", "text": "", "conf": None, "engine": None, "error": f"{type(e).__name__}: {e}"}
    return {"status": "unsupported", "text": "", "conf": None, "engine": None}
