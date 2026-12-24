"""
De Boas — Pipeline Dinâmico de Notícias 100% Reais (Live RSS + SQLite + DuckDB)
================================================================================
Sem notícias fixas ou fotos artificiais:
  1. Coleta notícias reais ao vivo das melhores fontes do Brasil e do mundo
     via RSS/Atom + OpenGraph (fotos 100% reais da própria fonte).
  2. Filtra com algoritmo editorial inteligente por contexto (PT + EN):
     - Rejeita violência, crime, tragédias e brigas partidárias.
     - Aprova ciência, saúde, natureza, energia limpa, políticas públicas
       apartidárias, diplomacia, acordos de paz e resgates heroicos.
  3. Persiste em SQLite (acumulando ao longo dos dias).
  4. Usa DuckDB lendo diretamente do SQLite para expirar notícias antigas
     (30 dias para altíssimo impacto, 14 dias para demais notícias),
     avaliar o volume de documentos, gerar data/news.json e sincronizar index.html.
"""

from __future__ import annotations

import json
import re
import sqlite3
from datetime import date, datetime
from pathlib import Path
from typing import Any

import duckdb

from live_fetcher import (
    _clean_sentence_trim,
    _fetch_open_license_paragraphs,
    _is_valid_photo_url,
    fetch_live_articles,
    infer_category,
    infer_region,
)
from translator import is_valid_bundle, translate_article_bundle, translate_articles_batch

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
SQLITE_PATH = DATA_DIR / "de_boas.sqlite"
JSON_OUTPUT_PATH = DATA_DIR / "news.json"
INDEX_HTML_PATH = BASE_DIR / "index.html"
SITEMAP_PATH = BASE_DIR / "sitemap.xml"
RSS_FEED_PATH = BASE_DIR / "feed.xml"
def _site_url_from_config() -> str:
    try:
        raw = (BASE_DIR / "config.js").read_text(encoding="utf-8")
        m = re.search(r'siteUrl\s*:\s*"([^"]+)"', raw)
        if m:
            return m.group(1).rstrip("/")
    except Exception:
        pass
    return "https://jornaldeboas.netlify.app"


SITE_URL = _site_url_from_config()

HIGH_IMPACT_RETENTION_DAYS = 10
STANDARD_RETENTION_DAYS = 5
MAX_REPEAT_DAYS = 5
MIN_DOCUMENTS_THRESHOLD = 4

# =============================================================================
# ALGORITMO EDITORIAL INTELIGENTE (PT + EN, CONTEXTUAL)
# =============================================================================
HARD_BLOCK_TERMS = {
    # PT — violência, crime, morte, tragédias, escândalos e disputas judiciais/partidárias
    "polícia matou", "bandido", "chacina", "tiroteio", "facção", "massacre",
    "homicídio", "latrocínio", "sequestro", "suicídio", "atentado", "assassinato",
    "assassinado", "morto a tiros", "morta por", "morto por", "novas mortes",
    "troca de ofensas", "barraco político", "escândalo", "feminicídio", "estupro",
    "atropelamento fatal", "preso por matar", "corpo encontrado", "baleado",
    "esfaqueado", "crime brutal", "violência", "tráfico de drogas", "força fuga",
    "manchas de óleo", "vazamento de óleo", "fúria", "epstein", "inquérito",
    "vaivém de decisões", "deslocados", "lança apelo", "maioridade penal",
    "ameaça paz", "corrói instituições", "surto e novas",
    "onda de ataques", "ataques com ia", "ataque hacker", "tragédia", "tragedia",
    "lama da tragédia", "roubo", "furto", "assalto", "golpe", "fraude",
    "espionagem", "restrições à exportação", "seca histórica", "brasil de extremos",
    "brasil dos extremos", "chuva recorde", "emissões ligadas", "produtoras de fósseis",
    "nav. ed.", "áudio:", "audio:", "virou ateu", "alunos 'colem'", "colem na era",
    "desabamento", "deslizamento", "alagamento", "hackers", "ransomware", "cyberattack",
    "foragido", "crime organizado", "narcotráfico", "preso em", "prisão de",
    # PT — fofoca, celebridades, novela, shows políticos/partidários, loterias
    "ator ", "atriz ", "atores", "atrizes", "novela", "novelas", "famoso ", "famosos",
    "celebridade", "celebridades", "bbb", "big brother", "reality show", "se declara ao marido",
    "se declara à esposa", "cantar na posse", "show na posse", "posse presidencial",
    "mega da virada", "mega-sena", "loteria", "sorteio da mega", "tapete vermelho",
    "estreia nos cinemas", "clássico com ", "turnê", "turne ", "palco do", "casamento de ",
    "namorado", "namorada", "ex-bbb", "influenciador", "influenciadora", "sabrina sato",
    "pabllo vittar", "ney matogrosso", "barbra streisand", "megashow", "xuxa",
    # EN — violence, crime, tragic health warnings, scandals, celebrity/showbiz
    "shooting", "murder", "killed in", "massacre", "homicide", "suicide",
    "terror attack", "deadly crash", "fatal crash", "stabbing", "gunman",
    "police shoot", "police kill", "kidnapping", "rape", "brutal crime",
    "deceased", "degenerative brain", "fuel inflammation", "epstein",
    "actor ", "actress ", "actors", "actresses", "soap opera", "celebrity", "celebrities",
    "red carpet", "hollywood", "reality tv", "lottery", "box office", "concert tour",
}

SENSITIVE_CONTEXT_TERMS = {
    "guerra", "conflito", "crise", "incêndio", "enchente", "desastre",
    "política", "governo", "congresso", "parlamento", "sanções", "morte", "mortes",
    "war", "conflict", "crisis", "fire", "flood", "disaster", "politics",
    "government", "parliament", "sanctions", "death", "deaths", "justiça",
}

NEGATIVE_MODIFIERS = {
    "sem consenso", "sem acordo", "trava votações", "fracassa", "rompe diálogo",
    "escalada militar", "rejeita paz", "aumenta mortes", "piora crise",
    "ameaça", "preocupação", "desespero", "veto", "300 vezes maior",
    "no deal", "talks collapse", "escalates", "rejects peace", "death toll rises",
    "worsens", "condemns attack", "airstrikes kill", "bombardment", "threatens",
}

CONSTRUCTIVE_SIGNALS = {
    # PT — Paz, diplomacia, comércio exterior, economia positiva, obras e política pública
    "acordo de paz", "cessar-fogo", "fim da guerra", "negociação de paz",
    "tratado", "entra em vigor", "diplomacia", "cooperação", "consenso",
    "integração", "salvou", "resgatou", "resgate", "sobreviventes", "libertação",
    "solidariedade", "reconstrução", "lei aprovada", "sanciona lei", "beneficia",
    "gratuito", "gratuita", "amplia acesso", "parceria", "reaproveitamento",
    "melhoraram", "celebra", "papel vital", "acordo comercial", "mercosul",
    "balança comercial", "superávit", "exportações", "exportação", "apex",
    "recorde", "bate recorde", "crescimento", "alta do pib", "gera empregos",
    "novas vagas", "empregos", "investimento", "investimentos", "isenção",
    "inaugura", "entrega", "modernização", "bolsa de estudo", "bolsas",
    "novo hospital", "nova escola", "ferrovia", "metrô", "turismo cresce",
    "reduz imposto", "zera imposto", "tarifa zero", "energia mais barata",
    "aprovado", "aprovada", "sancionado", "sancionada",
    # PT — Saúde, ciência, tecnologia, meio ambiente, energia limpa
    "cura", "vacina", "vacinas", "tratamento", "terapia", "regenera", "regenerar",
    "descoberta", "avanço", "inovação", "energia limpa", "tecnologia",
    "inteligência artificial", "cientistas", "pesquisa", "universidade", "satélite",
    "renovável", "renováveis", "solar", "eólica", "superam", "queda histórica",
    "proteger", "proteção", "restaurar", "restauração", "reflorestamento",
    "biodiversidade", "sustentável", "reciclagem", "recorde positivo", "prêmio",
    "reconhecimento", "esperança", "superação", "conquista", "fibra ótica",
    # EN — Peace, diplomacy, rescue, science, clean energy, positive breakthroughs
    "peace deal", "peace agreement", "ceasefire", "end the war", "negotiation",
    "treaty", "enters into force", "diplomacy", "cooperation", "rescued", "saved",
    "survivors", "rebuilt", "breakthrough", "cure", "vaccine", "vaccines", "therapy",
    "treatment", "regenerat", "discovery", "clean energy", "prevent",
    "renewable", "solar", "wind power", "milestone", "restor", "reintroduction",
    "rewilding", "conservation", "thriving", "recovers", "recovery", "hope",
    "free tuition", "clean water", "biodiversity", "protected", "sanctuary",
    "donation", "donations", "fallen by", "miracle", "achilles", "celebrate",
    # EN — Positive tech innovation signals
    "faster", "efficient", "efficiency", "robot", "robots", "quantum", "battery",
    "batteries", "3d-printed", "sensor", "prosthetic", "bionic", "next-generation",
    "next-gen", "ultra-fast", "low-cost", "affordable", "biodegradable", "sustainable",
    "ai model", "ai tool", "ai system", "new material", "engineers", "invent",
    "developed a", "develops", "creates", "unlocks", "paves the way", "revolutioniz",
    "nasa", "telescope", "spacecraft", "clean tech", "smart grid", "desalination",
}


def evaluate_editorial_fit(
    title: str,
    subtitle: str = "",
    summary: str = "",
    trusted_positive_source: bool = False,
) -> dict[str, Any]:
    """
    Avalia se uma matéria real merece entrar no De Boas:
      - Bloqueia violência gratuita, crime, mortes, tragédias e brigas partidárias.
      - Bloqueia impasses/escaladas ('sem acordo', 'ameaça', 'escalada militar').
      - Para fontes generalistas, exige sinal construtivo claro JÁ NO TÍTULO.
      - Aprova temas sensíveis (guerra, política, desastre) APENAS quando há
        claro vetor de resolução positiva (acordo de paz, cessar-fogo, resgate,
        cooperação ou benefício público).
    """
    title_low = title.lower()
    text = f"{title} {subtitle} {summary}".lower()

    for blocked in HARD_BLOCK_TERMS:
        if blocked in text:
            return {"approved": False, "reason": f"hard_block:{blocked}", "score": -10}

    for neg in NEGATIVE_MODIFIERS:
        if neg in text:
            return {"approved": False, "reason": f"negative_context:{neg}", "score": -5}

    title_positive_hits = [s for s in CONSTRUCTIVE_SIGNALS if s in title_low]
    positive_hits = [s for s in CONSTRUCTIVE_SIGNALS if s in text]
    sensitive_hits = [s for s in SENSITIVE_CONTEXT_TERMS if s in text]

    if sensitive_hits and len(title_positive_hits) == 0:
        return {
            "approved": False,
            "reason": f"sensitive_without_title_resolution:{','.join(sensitive_hits)}",
            "score": 0,
        }

    # Fontes dedicadas a boas notícias ainda exigem ao menos 1 sinal real de
    # ciência, tecnologia, saúde, meio ambiente, educação, solidariedade ou paz
    if trusted_positive_source and not sensitive_hits and len(positive_hits) > 0:
        return {
            "approved": True,
            "reason": "trusted_constructive_source",
            "score": max(len(positive_hits) * 2, 2),
        }

    # Para fontes generalistas (BBC, Agência Brasil, ONU, ScienceDaily), exige sinal positivo no título
    if len(title_positive_hits) == 0:
        return {"approved": False, "reason": "no_title_constructive_signal", "score": 0}

    score = len(title_positive_hits) * 3 + len(positive_hits) - (1 if sensitive_hits else 0)
    return {
        "approved": True,
        "reason": "constructive_resolution" if sensitive_hits else "positive_breakthrough",
        "score": max(score, 1),
    }


def init_schema(sqlite_path: Path = SQLITE_PATH) -> None:
    sqlite_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(sqlite_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS articles (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                subtitle TEXT NOT NULL,
                summary TEXT NOT NULL,
                region TEXT NOT NULL,
                continent TEXT NOT NULL,
                country TEXT NOT NULL,
                category TEXT NOT NULL,
                impact_level TEXT NOT NULL CHECK(impact_level IN ('high', 'standard')),
                source_name TEXT NOT NULL,
                source_url TEXT NOT NULL,
                published_at TEXT NOT NULL,
                read_time_min INTEGER NOT NULL DEFAULT 3,
                verified INTEGER NOT NULL DEFAULT 1,
                image_url TEXT NOT NULL,
                image_fallback TEXT NOT NULL,
                image_alt TEXT NOT NULL,
                translations_json TEXT NOT NULL DEFAULT '{}',
                first_seen_at TEXT NOT NULL DEFAULT '',
                ingested_at TEXT NOT NULL
            )
            """
        )
        cols = {row[1] for row in conn.execute("PRAGMA table_info(articles)").fetchall()}
        if "translations_json" not in cols:
            conn.execute("ALTER TABLE articles ADD COLUMN translations_json TEXT NOT NULL DEFAULT '{}'")
        if "first_seen_at" not in cols:
            conn.execute("ALTER TABLE articles ADD COLUMN first_seen_at TEXT NOT NULL DEFAULT ''")
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS refresh_log (
                run_id INTEGER PRIMARY KEY AUTOINCREMENT,
                ran_at TEXT NOT NULL,
                active_documents INTEGER NOT NULL,
                high_impact_count INTEGER NOT NULL,
                standard_count INTEGER NOT NULL,
                status TEXT NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def ingest_live_articles(sqlite_path: Path = SQLITE_PATH, purge_seed: bool = True) -> int:
    """Coleta notícias 100% reais ao vivo e grava no SQLite (sem apagar histórico válido)."""
    init_schema(sqlite_path)
    live_items = fetch_live_articles(evaluator=evaluate_editorial_fit)

    conn = sqlite3.connect(sqlite_path)
    try:
        if purge_seed:
            conn.execute("DELETE FROM articles WHERE id NOT LIKE 'live-%'")
            conn.execute("DELETE FROM articles WHERE source_name = 'Só Notícia Boa'")

        existing_meta = {
            row[0]: (row[1], row[2])
            for row in conn.execute(
                "SELECT id, translations_json, first_seen_at FROM articles"
            ).fetchall()
        }
        for art in live_items:
            if art["id"] in existing_meta and existing_meta[art["id"]][0] not in (None, "", "{}"):
                try:
                    cached = json.loads(existing_meta[art["id"]][0])
                    if is_valid_bundle(cached):
                        art["translations"] = cached
                except Exception:
                    art["translations"] = None

        translate_articles_batch(live_items)

        today_iso = date.today().isoformat()
        now_iso = datetime.now().isoformat(timespec="seconds")
        upserted = 0
        for art in live_items:
            translations = art.get("translations") or {}
            # Só salva/publica se tiver tradução PT validada (nunca mistura inglês na capa em português!)
            if not is_valid_bundle(translations):
                continue
            pt_ver = translations["pt"]
            prev_first_seen = existing_meta.get(art["id"], (None, ""))[1]
            first_seen = prev_first_seen if prev_first_seen else today_iso
            cur = conn.execute(
                """
                INSERT OR REPLACE INTO articles (
                    id, title, subtitle, summary, region, continent, country,
                    category, impact_level, source_name, source_url,
                    published_at, read_time_min, verified,
                    image_url, image_fallback, image_alt, translations_json,
                    first_seen_at, ingested_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    art["id"],
                    pt_ver.get("title") or art["title"],
                    pt_ver.get("subtitle") or art["subtitle"],
                    pt_ver.get("summary") or art["summary"],
                    art["region"], art["continent"], art["country"],
                    art["category"], art["impact_level"], art["source_name"],
                    art["source_url"], art["published_at"], art["read_time_min"],
                    art["verified"], art["image_url"], art["image_fallback"],
                    pt_ver.get("title") or art["image_alt"],
                    json.dumps(translations, ensure_ascii=False),
                    first_seen,
                    now_iso,
                ),
            )
            upserted += cur.rowcount

        # Revalida traduções já salvas no SQLite: retraduz qualquer item cujo PT ainda esteja em inglês
        for row_id, r_title, r_sub, r_sum, r_tjson in conn.execute(
            "SELECT id, title, subtitle, summary, translations_json FROM articles"
        ).fetchall():
            try:
                tr = json.loads(r_tjson or "{}")
            except Exception:
                tr = {}
            if not is_valid_bundle(tr):
                en = tr.get("en") or {}
                src_t = en.get("title") or r_title
                src_sub = en.get("subtitle") or r_sub
                src_sum = en.get("summary") or r_sum
                fixed = translate_article_bundle(src_t, src_sub, src_sum)
                if is_valid_bundle(fixed):
                    pt_v = fixed["pt"]
                    conn.execute(
                        "UPDATE articles SET title = ?, subtitle = ?, summary = ?, image_alt = ?, translations_json = ? WHERE id = ?",
                        (pt_v["title"], pt_v["subtitle"], pt_v["summary"], pt_v["title"], json.dumps(fixed, ensure_ascii=False), row_id),
                    )
                else:
                    # Nunca deixa notícia sem tradução PT misturada na capa
                    conn.execute("DELETE FROM articles WHERE id = ?", (row_id,))

        # Reavalia também notícias já salvas no SQLite caso a política editorial fique mais rígida
        for row_id, r_title, r_sub, r_sum, r_src in conn.execute(
            "SELECT id, title, subtitle, summary, source_name FROM articles"
        ).fetchall():
            trusted = r_src in {"Positive News", "Good News Network", "CicloVivo", "Só Notícia Boa"}
            if not evaluate_editorial_fit(r_title, r_sub, r_sum, trusted)["approved"]:
                conn.execute("DELETE FROM articles WHERE id = ?", (row_id,))

        # Remove URLs de logos/SVGs/inválidas de registros já salvos (deixa sem foto em vez de logo cortado)
        for row_id, img_u in conn.execute("SELECT id, image_url FROM articles WHERE image_url != ''").fetchall():
            if not _is_valid_photo_url(img_u):
                conn.execute("UPDATE articles SET image_url = '', image_fallback = '' WHERE id = ?", (row_id,))

        # Reclassifica TODAS as notícias (novas e antigas) por continente > país / Brasil > estado,
        # usando o texto em PT e EN para máxima precisão
        for row_id, src, t_json, t_title, t_sub in conn.execute(
            "SELECT id, source_name, translations_json, title, subtitle FROM articles"
        ).fetchall():
            try:
                tr = json.loads(t_json or "{}")
            except Exception:
                tr = {}
            en = tr.get("en") or {}
            geo_text = f"{en.get('title', '')} {en.get('subtitle', '')} {t_title} {t_sub}"
            region, continent, country = infer_region(geo_text, src)
            category = infer_category(geo_text)
            conn.execute(
                "UPDATE articles SET region = ?, continent = ?, country = ?, category = ? WHERE id = ?",
                (region, continent, country, category, row_id),
            )

        # Enriquece matérias que ainda estejam curtas (< 450 chars):
        # - Fontes abertas: até 7 parágrafos completos (~3200 chars)
        # - Fontes privadas (G1, BBC, CicloVivo, Phys.org): até 3 parágrafos factuais (~950 chars, sem cópia integral)
        OPEN_SOURCES = {
            "Agência Brasil", "Agência Brasil Saúde", "Agência Brasil Educação",
            "Agência Brasil Economia", "Agência Brasil Internacional",
            "Agência Brasil Pesquisa & Inovação", "Agência Brasil Geral", "Agência Brasil Política",
            "Agência Fiocruz", "Agência Câmara", "Agência Senado",
            "ONU News", "ONU News Paz e Segurança", "ONU News Saúde", "NASA", "MIT News",
        }
        EN_SOURCES = {"NASA", "MIT News", "Phys.org Tech", "Positive News", "Good News Network", "ScienceDaily", "ScienceDaily Tech"}
        enriched_count = 0
        for row_id, r_src, r_url, r_title, r_sub, r_sum, r_tjson in conn.execute(
            "SELECT id, source_name, source_url, title, subtitle, summary, translations_json FROM articles"
        ).fetchall():
            is_open = r_src in OPEN_SOURCES
            if len(r_sum or "") < 450 and enriched_count < 45:
                max_p = 7 if is_open else 3
                max_c = 3200 if is_open else 950
                full_p = _fetch_open_license_paragraphs(r_url, max_paras=max_p)
                if full_p:
                    full_p = full_p[:max_c]
                    if full_p and full_p[-1] not in ".!?":
                        full_p = _clean_sentence_trim(full_p, max_c)
                if full_p and len(full_p) > len(r_sum or "") + 80:
                    enriched_count += 1
                    try:
                        tr = json.loads(r_tjson or "{}")
                    except Exception:
                        tr = {}
                    if r_src in EN_SOURCES:
                        fixed = translate_article_bundle(r_title, r_sub, full_p)
                        if is_valid_bundle(fixed):
                            pt_v = fixed["pt"]
                            conn.execute(
                                "UPDATE articles SET summary = ?, translations_json = ? WHERE id = ?",
                                (pt_v["summary"], json.dumps(fixed, ensure_ascii=False), row_id),
                            )
                    else:
                        if "pt" in tr and isinstance(tr["pt"], dict):
                            tr["pt"]["summary"] = full_p
                        conn.execute(
                            "UPDATE articles SET summary = ?, translations_json = ? WHERE id = ?",
                            (full_p, json.dumps(tr, ensure_ascii=False), row_id),
                        )
            elif r_sum and r_sum.endswith("…"):
                clean_s = _clean_sentence_trim(r_sum.rstrip("…"), len(r_sum))
                conn.execute("UPDATE articles SET summary = ? WHERE id = ?", (clean_s, row_id))

        # Regra rígida anti-nota-rasa: remove qualquer redirect do Google News ou matéria com < 260 caracteres
        conn.execute(
            """
            DELETE FROM articles
            WHERE lower(source_url) LIKE '%news.google.com%'
               OR summary LIKE '%Notícia publicada originalmente por%'
               OR length(trim(summary)) < 260
               OR lower(title) LIKE '%avançam sobre a vegetação%'
               OR lower(title) LIKE '%onda de calor%'
               OR lower(title) LIKE '%srag por covid%'
               OR lower(title) LIKE '%viram rejeito%'
            """
        )

        # Deduplicação por título normalizado (nunca repete a mesma matéria com URLs diferentes)
        seen_titles: set[str] = set()
        for row_id, r_title in conn.execute(
            "SELECT id, title FROM articles ORDER BY published_at DESC, ingested_at DESC"
        ).fetchall():
            norm_t = re.sub(r"\W+", "", (r_title or "").lower())[:52]
            if norm_t and norm_t in seen_titles:
                conn.execute("DELETE FROM articles WHERE id = ?", (row_id,))
            else:
                seen_titles.add(norm_t)

        conn.commit()
        return upserted
    finally:
        conn.close()


def query_with_duckdb(sqlite_path: Path = SQLITE_PATH) -> dict[str, Any]:
    """Lê o SQLite via DuckDB aplicando as janelas de validade (30d / 14d)."""
    today_str = date.today().isoformat()
    sqlite_posix = sqlite_path.resolve().as_posix()

    con = duckdb.connect(database=":memory:")
    try:
        con.execute("INSTALL sqlite;")
        con.execute("LOAD sqlite;")
        con.execute(f"ATTACH '{sqlite_posix}' AS news_db (TYPE SQLITE, READ_ONLY);")

        rows = con.execute(
            f"""
            WITH enriched AS (
                SELECT
                    id, title, subtitle, summary, region, continent, country,
                    category, impact_level, source_name, source_url,
                    published_at, read_time_min, verified,
                    image_url, image_fallback, image_alt, translations_json, ingested_at,
                    CASE WHEN impact_level = 'high' THEN {HIGH_IMPACT_RETENTION_DAYS}
                         ELSE {STANDARD_RETENTION_DAYS} END AS retention_days,
                    DATE_DIFF('day', CAST(published_at AS DATE), CAST('{today_str}' AS DATE)) AS age_days,
                    DATE_DIFF(
                        'day',
                        CAST(COALESCE(NULLIF(first_seen_at, ''), '{today_str}') AS DATE),
                        CAST('{today_str}' AS DATE)
                    ) AS days_shown
                FROM news_db.articles
                WHERE verified = 1
            )
            SELECT
                id, title, subtitle, summary, region, continent, country,
                category, impact_level, source_name, source_url,
                published_at, read_time_min, verified,
                image_url, image_fallback, image_alt, translations_json,
                retention_days,
                GREATEST(age_days, 0) AS age_days
            FROM enriched
            WHERE age_days <= retention_days
              AND days_shown < {MAX_REPEAT_DAYS}
            ORDER BY
                age_days ASC,
                ingested_at DESC,
                CASE WHEN impact_level = 'high' THEN 0 ELSE 1 END
            """
        ).fetchall()

        columns = [
            "id", "title", "subtitle", "summary", "region", "continent",
            "country", "category", "impact_level", "source_name", "source_url",
            "published_at", "read_time_min", "verified",
            "image_url", "image_fallback", "image_alt", "translations_json",
            "retention_days", "age_days",
        ]
        articles = []
        for row in rows:
            item = dict(zip(columns, row))
            raw_t = item.pop("translations_json", "{}")
            try:
                item["translations"] = json.loads(raw_t) if raw_t else {}
            except Exception:
                item["translations"] = {}
            articles.append(item)

        high_count = sum(1 for a in articles if a["impact_level"] == "high")
        std_count = len(articles) - high_count
        update_mode = (
            "full_refresh" if len(articles) >= MIN_DOCUMENTS_THRESHOLD else "preserve_curated_cache"
        )

        return {
            "meta": {
                "generated_at": datetime.now().isoformat(timespec="seconds"),
                "active_documents": len(articles),
                "high_impact_count": high_count,
                "standard_count": std_count,
                "update_mode": update_mode,
            },
            "articles": articles,
        }
    finally:
        con.close()


def log_refresh(payload: dict[str, Any], sqlite_path: Path = SQLITE_PATH) -> None:
    meta = payload["meta"]
    conn = sqlite3.connect(sqlite_path)
    try:
        conn.execute(
            """
            INSERT INTO refresh_log (ran_at, active_documents, high_impact_count, standard_count, status)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                meta["generated_at"],
                meta["active_documents"],
                meta["high_impact_count"],
                meta["standard_count"],
                meta["update_mode"],
            ),
        )
        conn.commit()
    finally:
        conn.close()


def sync_embedded_html(payload: dict[str, Any], html_path: Path = INDEX_HTML_PATH) -> bool:
    if not html_path.exists():
        return False
    content = html_path.read_text(encoding="utf-8")
    pattern = re.compile(
        r"(<!-- DE_BOAS_DATA_START -->\s*<script id=\"de-boas-seed\" type=\"application/json\">)(.*?)(</script>\s*<!-- DE_BOAS_DATA_END -->)",
        re.DOTALL,
    )
    if not pattern.search(content):
        return False
    compact_json = json.dumps(payload, ensure_ascii=False, indent=2)
    updated = pattern.sub(rf"\1\n{compact_json}\n\3", content, count=1)
    html_path.write_text(updated, encoding="utf-8")
    return True


def generate_seo_files(payload: dict[str, Any], site_url: str = SITE_URL) -> None:
    """Gera sitemap.xml e feed.xml (RSS próprio) para Google Search e Google News."""
    today_iso = date.today().isoformat()
    base = site_url.rstrip("/")

    sitemap_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>{base}/</loc>
    <lastmod>{today_iso}</lastmod>
    <changefreq>daily</changefreq>
    <priority>1.0</priority>
  </url>
  <url>
    <loc>{base}/sobre.html</loc>
    <lastmod>{today_iso}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.6</priority>
  </url>
</urlset>
"""
    SITEMAP_PATH.write_text(sitemap_xml, encoding="utf-8")

    from xml.sax.saxutils import escape

    items_xml = []
    for art in payload.get("articles", [])[:30]:
        pt = (art.get("translations") or {}).get("pt") or {}
        title = escape(pt.get("title") or art["title"])
        desc = escape(pt.get("subtitle") or art["subtitle"])
        link = escape(art["source_url"])
        items_xml.append(
            f"""    <item>
      <title>{title}</title>
      <link>{link}</link>
      <description>{desc}</description>
      <category>{escape(art['category'])}</category>
      <guid isPermaLink="false">{escape(art['id'])}</guid>
    </item>"""
        )

    rss_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Jornal De Boas</title>
    <link>{base}/</link>
    <description>Boas notícias reais e verificadas sobre curas, inovação tecnológica, ciência, paz e natureza.</description>
    <language>pt-BR</language>
    <lastBuildDate>{datetime.now().strftime('%a, %d %b %Y %H:%M:%S +0000')}</lastBuildDate>
{chr(10).join(items_xml)}
  </channel>
</rss>
"""
    RSS_FEED_PATH.write_text(rss_xml, encoding="utf-8")


def run_pipeline() -> dict[str, Any]:
    upserted = ingest_live_articles(SQLITE_PATH)
    payload = query_with_duckdb(SQLITE_PATH)

    if payload["meta"]["update_mode"] == "full_refresh":
        JSON_OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        JSON_OUTPUT_PATH.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        sync_embedded_html(payload, INDEX_HTML_PATH)
        generate_seo_files(payload)

    log_refresh(payload, SQLITE_PATH)
    print(
        f"[De Boas | Live RSS -> SQLite -> DuckDB] OK | Coletadas agora: {upserted} | "
        f"Ativas no ar: {payload['meta']['active_documents']} "
        f"(Altíssimo impacto <=30d: {payload['meta']['high_impact_count']}, "
        f"Demais <=14d: {payload['meta']['standard_count']})"
    )
    return payload


if __name__ == "__main__":
    run_pipeline()
