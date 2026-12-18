"""Vietnamese text normalization. [W1-C1]

normalize() keeps diacritics; fold() also removes them so that 'hoc bong' matches 'học bổng'.
Index both versions of each field. tokens() is the shared tokenizer for all indexes.
"""
import re
import unicodedata
from functools import lru_cache

_WS = re.compile(r"\s+")
_THOUSANDS = re.compile(r"(?<=\d)[.,](?=\d{3}(?!\d))")
_DATE = re.compile(r"\b(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})\b")
_WORD = re.compile(r"\w+")

# Common Vietnamese function words (with diacritics). Used only when stop=True (S0s, ablations).
STOPWORDS = frozenset("""
là của và các những một này đó khi nào thế sao gì ai đâu bao nhiêu có không cần phải được bị
để cho với từ trong ngoài về theo tại sau trước đã đang sẽ rồi chưa vẫn cũng còn nên nhưng
hay hoặc nếu thì mà ra vào lên xuống em anh chị tôi mình ạ nhé ơi xin vui lòng
hỏi e ac ak ạ okla k ko th đcko mk nhỉ vậy
""".split())


def normalize(text: str) -> str:
    """Unicode NFC, lowercase, collapse whitespace."""
    text = unicodedata.normalize("NFC", text).lower()
    return _WS.sub(" ", text).strip()


def fold(text: str) -> str:
    """normalize() and remove diacritics, mapping đ to d."""
    text = normalize(text).replace("đ", "d")
    decomposed = unicodedata.normalize("NFD", text)
    stripped = "".join(c for c in decomposed if unicodedata.category(c) != "Mn")
    return unicodedata.normalize("NFC", stripped)


def normalize_numbers(text: str) -> str:
    """'1.487.000' -> '1487000'; '1/9/2026' -> '2026-09-01' (day-first, as written in Vietnam)."""
    text = _DATE.sub(lambda m: f"{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}", text)
    return _THOUSANDS.sub("", text)


_FOLDED_STOP = frozenset(fold(w) for w in STOPWORDS)


def tokens(text: str, folded: bool = True, stop: bool = False) -> list[str]:
    """Syllable tokens. folded=True removes diacritics; stop=True drops stopwords."""
    text = normalize_numbers(text)
    text = fold(text) if folded else normalize(text)
    toks = _WORD.findall(text)
    if stop:
        sw = _FOLDED_STOP if folded else STOPWORDS
        toks = [t for t in toks if t not in sw]
    return toks


def segment(text: str) -> list[str]:
    """Word-segmented tokens (compound words joined with '_') via pyvi if installed.

    Falls back to syllables so the pipeline still runs without the optional dependency."""
    try:
        from pyvi import ViTokenizer
    except ImportError:
        return _WORD.findall(normalize(normalize_numbers(text)))
    return ViTokenizer.tokenize(normalize(normalize_numbers(text))).split()


@lru_cache(maxsize=None)
def _pyvi_words(text: str) -> tuple[str, ...]:
    """pyvi segmentation is slow (CRF); cache it since word and word_fold share it."""
    try:
        from pyvi import ViTokenizer
    except ImportError as e:
        raise RuntimeError("term mode 'word' needs pyvi (pip install pyvi)") from e
    seg = ViTokenizer.tokenize(normalize(normalize_numbers(text))).split()
    return tuple(w for t in seg for w in _WORD.findall(t))


TERM_MODES = ("fold", "accent", "word", "word_fold")


def terms(text: str, mode: str = "fold", stop: bool = False) -> list[str]:
    """Index/query terms for the term-selection ablation (W4-A2). mode:
      fold       syllables, diacritics removed (the default; same as tokens(folded=True))
      accent     syllables, diacritics kept   (same as tokens(folded=False))
      word       pyvi compound words ('hoc_bong' style, diacritics kept); needs pyvi
      word_fold  pyvi compound words, then diacritics removed
    stop=True drops single-syllable stopwords (compounds are never dropped)."""
    if mode == "fold":
        return tokens(text, folded=True, stop=stop)
    if mode == "accent":
        return tokens(text, folded=False, stop=stop)
    if mode not in ("word", "word_fold"):
        raise ValueError(f"unknown term mode {mode!r}; use one of {TERM_MODES}")
    toks = list(_pyvi_words(text))
    if mode == "word_fold":
        toks = [fold(t) for t in toks]
    if stop:
        sw = _FOLDED_STOP if mode == "word_fold" else STOPWORDS
        toks = [t for t in toks if t not in sw]
    return toks
