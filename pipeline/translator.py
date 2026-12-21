"""
De Boas — Tradutor Automático Multilíngue (PT / EN / ES)
========================================================
Traduz automaticamente título, subtítulo e resumo das notícias coletadas ao vivo
para Português (pt), Inglês (en) e Espanhol (es), preservando o idioma original
sem chamadas redundantes e permitindo cache permanente no SQLite.
"""

from __future__ import annotations

import json
import ssl
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from typing import Any

SUPPORTED_LANGS = ("pt", "en", "es")
DELIMITER = "\n[[[DEBOAS_SEP]]]\n"


def guess_source_lang(text: str) -> str:
    low = f" {text.lower()} "
    pt_markers = (" não ", " para ", " com ", " uma ", " sobre ", " são ", "ção ", "ções ", " após ", " mais ", " Brasil ")
    es_markers = (" para ", " con ", " una ", " sobre ", " son ", "ción ", "ciones ", " tras ", " más ", " según ")
    en_markers = (" the ", " and ", " with ", " after ", " from ", " could ", " that ", " their ", " new ", " for ")

    pt_score = sum(1 for m in pt_markers if m.lower() in low)
    es_score = sum(1 for m in es_markers if m.lower() in low)
    en_score = sum(1 for m in en_markers if m.lower() in low)

    if en_score >= pt_score and en_score >= es_score and en_score > 0:
        return "en"
    if pt_score >= es_score and pt_score > 0:
        return "pt"
    if es_score > 0:
        return "es"
    return "auto"


def _translate_text(text: str, target_lang: str, source_lang: str = "auto") -> str:
    if not text.strip():
        return text
    if source_lang == target_lang:
        return text

    params = urllib.parse.urlencode(
        {
            "client": "gtx",
            "sl": source_lang,
            "tl": target_lang,
            "dt": "t",
            "q": text,
        }
    )
    url = f"https://translate.googleapis.com/translate_a/single?{params}"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
    )
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=10, context=ctx) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        translated = "".join(part[0] for part in data[0] if part and part[0])
        return translated.strip() or text
    except Exception:
        return text


def translate_article_bundle(title: str, subtitle: str, summary: str) -> dict[str, dict[str, str]]:
    """Retorna { 'pt': {title, subtitle, summary}, 'en': {...}, 'es': {...} }."""
    src_lang = guess_source_lang(f"{title} {subtitle}")
    original = {"title": title, "subtitle": subtitle, "summary": summary}
    result: dict[str, dict[str, str]] = {}

    combined = f"{title}{DELIMITER}{subtitle}{DELIMITER}{summary}"

    for lang in SUPPORTED_LANGS:
        if lang == src_lang:
            result[lang] = original
            continue

        translated_combined = _translate_text(combined, target_lang=lang, source_lang=src_lang)
        parts = [p.strip() for p in translated_combined.split("[[[DEBOAS_SEP]]]")]

        if len(parts) == 3 and all(parts):
            result[lang] = {
                "title": parts[0],
                "subtitle": parts[1],
                "summary": parts[2],
            }
        else:
            # Fallback individual caso o delimitador seja alterado
            result[lang] = {
                "title": _translate_text(title, target_lang=lang, source_lang=src_lang),
                "subtitle": _translate_text(subtitle, target_lang=lang, source_lang=src_lang),
                "summary": _translate_text(summary, target_lang=lang, source_lang=src_lang),
            }

    return result


def translate_articles_batch(articles: list[dict[str, Any]], max_workers: int = 6) -> list[dict[str, Any]]:
    """Traduz em paralelo apenas artigos que ainda não possuem cache de tradução."""
    to_translate = [a for a in articles if not a.get("translations")]
    if not to_translate:
        return articles

    def _work(art: dict[str, Any]) -> None:
        art["translations"] = translate_article_bundle(
            art["title"], art["subtitle"], art["summary"]
        )

    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        list(pool.map(_work, to_translate))

    return articles
