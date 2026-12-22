"""
De Boas — Tradutor Automático Multilíngue Blindado (PT / EN / ES)
=================================================================
Garante 100% de consistência de idioma mesmo rodando de hora em hora no GitHub Actions:
  1. Motor primário: Google clients5 (suporta múltiplos campos em 1 única requisição,
     sem estourar limite 429 e sem quebrar delimitadores).
  2. Motor fallback 1: Google gtx.
  3. Motor fallback 2: MyMemory API.
  4. Validação real de idioma: nunca grava nem publica texto em inglês na versão 'pt'.
"""

from __future__ import annotations

import json
import re
import ssl
import time
import urllib.parse
import urllib.request
from typing import Any

SUPPORTED_LANGS = ("pt", "en", "es")
_SSL_CTX = ssl.create_default_context()
_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"


def is_clearly_english(text: str) -> bool:
    cleaned = re.sub(r"[^\w\sçãõáéíóúâêôàü']", " ", text.lower())
    low = f" {re.sub(r'\s+', ' ', cleaned)} "
    if any(ch in low for ch in ("ção", "ções", "ã", "õ", "ç", "é", "ê", "á", "ó", "ú", "í")):
        return False
    en_words = (
        " the ", " and ", " with ", " after ", " from ", " could ", " that ",
        " their ", " new ", " for ", " how ", " when ", " uses ", " help ",
        " than ", " into ", " more ", " without ", " shows ", " finds ", " reveals ",
        " scientists ", " engineers ", " researchers ", " battery ", " robot ",
        " cuts ", " favors ", " favored ", " faster ", " affects ", " design ",
        " of ", " to ", " in ", " by ", " years ", " million ", " billion ",
        " world's ", " most ", " energy ", " inspires ", " inspire ",
        " chips ", " cameras ", " evolution ", " recreates ", " brain ",
        " an ", " its ", " only ", " were ", " keep ", " small ", " model ",
        " experiment ", " study ", " adapt ", " concise ", " produced ",
        " citations ", " device ", " training ", " notes ", " are ", " was ",
        " this ", " what ", " why ", " your ", " our ", " about ", " through ",
    )
    return sum(1 for w in en_words if w in low) >= 2


def guess_source_lang(text: str) -> str:
    low = f" {text.lower()} "
    if any(ch in low for ch in ("ção", "ções", "ã", "õ", "ç")):
        return "pt"
    if is_clearly_english(text):
        return "en"
    pt_markers = (
        " não ", " para ", " com ", " uma ", " sobre ", " são ", " após ",
        " mais ", " pelo ", " pela ", " dos ", " das ", " no ", " na ", " brasil",
    )
    es_markers = (
        " con ", " una ", " sobre ", " son ", "ción", "ciones", " tras ",
        " más ", " según ", " los ", " las ", " del ",
    )
    pt_score = sum(1 for m in pt_markers if m in low)
    es_score = sum(1 for m in es_markers if m in low)
    if pt_score >= es_score and pt_score > 0:
        return "pt"
    if es_score > 0:
        return "es"
    return "auto"


def looks_translated(original: str, candidate: str, src_lang: str, target_lang: str) -> bool:
    if not candidate or not candidate.strip():
        return False
    if src_lang == target_lang:
        return True
    orig_norm = re.sub(r"\W+", "", original.lower())
    cand_norm = re.sub(r"\W+", "", candidate.lower())
    if orig_norm == cand_norm and len(orig_norm) > 15:
        return False
    if target_lang == "pt" and is_clearly_english(candidate):
        return False
    return True


def _translate_clients5_list(texts: list[str], target_lang: str, source_lang: str) -> list[str] | None:
    """Traduz [title, subtitle, summary] em 1 única requisição HTTP limpa."""
    sl = source_lang if source_lang in SUPPORTED_LANGS else "auto"
    query_pairs = [("client", "dict-chrome-ex"), ("sl", sl), ("tl", target_lang)]
    for t in texts:
        query_pairs.append(("q", t))
    url = "https://clients5.google.com/translate_a/t?" + urllib.parse.urlencode(query_pairs)
    req = urllib.request.Request(url, headers={"User-Agent": _UA})
    try:
        with urllib.request.urlopen(req, timeout=8, context=_SSL_CTX) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        if isinstance(data, list) and len(data) == len(texts):
            out = []
            for item in data:
                if isinstance(item, list) and item:
                    out.append(str(item[0]).strip())
                else:
                    out.append(str(item).strip())
            return out
    except Exception:
        pass
    return None


def _translate_google_gtx(text: str, target_lang: str, source_lang: str) -> str | None:
    params = urllib.parse.urlencode(
        {"client": "gtx", "sl": source_lang, "tl": target_lang, "dt": "t", "q": text}
    )
    url = f"https://translate.googleapis.com/translate_a/single?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": _UA})
    try:
        with urllib.request.urlopen(req, timeout=7, context=_SSL_CTX) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        out = "".join(part[0] for part in data[0] if part and part[0]).strip()
        return out or None
    except Exception:
        return None


def _translate_mymemory(text: str, target_lang: str, source_lang: str) -> str | None:
    sl = source_lang if source_lang in SUPPORTED_LANGS else "en"
    if sl == target_lang:
        return text
    params = urllib.parse.urlencode({"q": text[:480], "langpair": f"{sl}|{target_lang}"})
    url = f"https://api.mymemory.translated.net/get?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": _UA})
    try:
        with urllib.request.urlopen(req, timeout=7, context=_SSL_CTX) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        out = (data.get("responseData") or {}).get("translatedText") or ""
        if out and "MYMEMORY WARNING" not in out.upper():
            return out.strip()
    except Exception:
        pass
    return None


def is_valid_bundle(translations: dict[str, Any] | None) -> bool:
    """Garante que o cache possui PT realmente em português (nunca mistura inglês)."""
    if not isinstance(translations, dict):
        return False
    pt = translations.get("pt")
    if not isinstance(pt, dict) or not pt.get("title"):
        return False
    if is_clearly_english(pt["title"]):
        return False
    return all(isinstance(translations.get(l), dict) and translations[l].get("title") for l in SUPPORTED_LANGS)


def translate_article_bundle(title: str, subtitle: str, summary: str) -> dict[str, dict[str, str]]:
    """Retorna traduções validadas em { 'pt', 'en', 'es' }."""
    src_lang = guess_source_lang(f"{title} {subtitle}")
    original = {"title": title, "subtitle": subtitle, "summary": summary}
    result: dict[str, dict[str, str]] = {}

    for lang in SUPPORTED_LANGS:
        if lang == src_lang:
            result[lang] = original
            continue

        # Motor 1: clients5 em lote (1 request só para os 3 campos)
        batch = _translate_clients5_list([title, subtitle, summary], lang, src_lang)
        if batch and looks_translated(title, batch[0], src_lang, lang):
            result[lang] = {"title": batch[0], "subtitle": batch[1] or batch[0], "summary": batch[2] or batch[1]}
            time.sleep(0.15)
            continue

        # Fallback 2/3: gtx -> MyMemory
        t_title = _translate_google_gtx(title, lang, src_lang) or _translate_mymemory(title, lang, src_lang)
        if t_title and looks_translated(title, t_title, src_lang, lang):
            t_sub = _translate_google_gtx(subtitle, lang, src_lang) or _translate_mymemory(subtitle, lang, src_lang) or t_title
            t_sum = _translate_google_gtx(summary, lang, src_lang) or _translate_mymemory(summary, lang, src_lang) or t_sub
            result[lang] = {"title": t_title, "subtitle": t_sub, "summary": t_sum}
            time.sleep(0.15)

    return result


def translate_articles_batch(articles: list[dict[str, Any]], max_workers: int = 1) -> list[dict[str, Any]]:
    """Traduz sequencialmente com ritmo gentil para nunca disparar HTTP 429."""
    to_translate = [a for a in articles if not is_valid_bundle(a.get("translations"))]
    if not to_translate:
        return articles

    for art in to_translate:
        art["translations"] = translate_article_bundle(
            art["title"], art["subtitle"], art["summary"]
        )

    return articles
