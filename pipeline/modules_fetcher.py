"""
Jornal De Boas — Coletor Automático de Entretenimento & Concursos Públicos
==========================================================================
Usa SQLite para armazenamento estruturado e DuckDB (ATTACH TYPE SQLITE)
para leitura rápida, filtragem por validade e exportação de:
  - data/entertainment.json  (Shows, Orquestras, Teatro, Cultura por Estado)
  - data/concursos.json      (Concursos Públicos por Estado/Nacional, Faixa
                              Salarial, Status do Edital e Banca Definida)
"""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import xml.etree.ElementTree as ET
from datetime import date, datetime
from pathlib import Path
from typing import Any

import duckdb

from live_fetcher import (
    BRAZIL_STATE_KEYWORDS,
    _extract_image_from_xml,
    _http_get,
    _is_valid_photo_url,
    _parse_date,
    _strip_html,
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
SQLITE_PATH = DATA_DIR / "de_boas.sqlite"
ENTERTAINMENT_JSON = DATA_DIR / "entertainment.json"
CONCURSOS_JSON = DATA_DIR / "concursos.json"

ENTERTAINMENT_FEEDS = [
    {"name": "Revista Concerto", "url": "https://www.concerto.com.br/rss.xml", "default_cat": "Orquestra & Clássica"},
    {"name": "Agência Brasil Cultura", "url": "https://agenciabrasil.ebc.com.br/rss/cultura/feed.xml", "default_cat": "Cultura & Festivais"},
    {"name": "Catraca Livre", "url": "https://catracalivre.com.br/feed/", "default_cat": "Teatro & Cultura"},
    {"name": "G1 Música", "url": "https://g1.globo.com/rss/g1/musica/", "default_cat": "Shows & Música"},
    {"name": "Rolling Stone Brasil", "url": "https://rollingstone.com.br/feed/", "default_cat": "Shows & Música"},
]

CONCURSOS_FEEDS = [
    {"name": "Gran Cursos", "url": "https://blog.grancursosonline.com.br/feed/"},
    {"name": "Estratégia Concursos", "url": "https://www.estrategiaconcursos.com.br/blog/feed/"},
    {"name": "Concursos no Brasil", "url": "https://concursosnobrasil.com/feed/"},
]

# Siglas oficiais de estados para detecção precisa em nomes de órgãos (ex.: TJ-SP, SEFAZ-BA, PC-DF)
STATE_ACRONYMS: dict[str, str] = {
    "SP": "São Paulo", "RJ": "Rio de Janeiro", "MG": "Minas Gerais", "BA": "Bahia",
    "PR": "Paraná", "RS": "Rio Grande do Sul", "SC": "Santa Catarina", "PE": "Pernambuco",
    "CE": "Ceará", "DF": "Distrito Federal", "GO": "Goiás", "AM": "Amazonas",
    "PA": "Pará", "MT": "Mato Grosso", "MS": "Mato Grosso do Sul", "ES": "Espírito Santo",
    "PB": "Paraíba", "RN": "Rio Grande do Norte", "MA": "Maranhão", "AL": "Alagoas",
    "PI": "Piauí", "SE": "Sergipe", "AC": "Acre", "RO": "Rondônia",
    "RR": "Roraima", "AP": "Amapá", "TO": "Tocantins",
}

NATIONAL_ORGANS = (
    "federal", "nacional", "inss", "receita federal", "banco central", "bacen",
    "caixa econômica", "banco do brasil", "petrobras", "correios", "ibge", "anvisa",
    "anatel", "aneel", "anpd", "cgu", "tcu", "agu", "stf", "stj", "tse", "tst",
    "cnj", "cnu", "unificado", "ministério", "polícia federal", "prf", "abin",
    "bndes", "cvm", "ipea", "ibama", "icmbio", "embrapa", "fiocruz", "senado",
    "câmara dos deputados", "itamaraty", "exército", "marinha", "aeronáutica",
)

BANCAS_CONHECIDAS: list[tuple[str, tuple[str, ...]]] = [
    ("Cebraspe", ("cebraspe", "cespe")),
    ("FGV", ("fgv", "fundação getulio vargas", "fundação getúlio vargas")),
    ("FCC", ("fcc", "fundação carlos chagas")),
    ("Vunesp", ("vunesp",)),
    ("Cesgranrio", ("cesgranrio",)),
    ("IBFC", ("ibfc",)),
    ("Instituto AOCP", ("aocp",)),
    ("Idecan", ("idecan",)),
    ("Quadrix", ("quadrix",)),
    ("Iades", ("iades",)),
    ("Fundatec", ("fundatec",)),
    ("Fumarc", ("fumarc",)),
    ("Consulplan", ("consulplan", "instituto consulplan")),
    ("Selecon", ("selecon",)),
    ("IBAM", ("ibam",)),
    ("Fepese", ("fepese",)),
    ("Avança SP", ("avança sp",)),
    ("Nosso Rumo", ("nosso rumo",)),
]

ENT_BLOCKED = (
    "morre ", "morreu", "morte ", "assassin", "tiroteio", "preso ", "crime ",
    "polícia ", "estupro", "agressão", "briga ", "escândalo", "acidente fatal",
    "luto", "velório", "enterro", "condenado", "processo judicial",
)


def detect_brazil_state(text: str) -> str:
    low = text.lower()
    # 1. Siglas explícitas em órgãos (ex.: TJ-SP, SEFAZ/MG, PM BA, TCE-DF)
    for uf, state_name in STATE_ACRONYMS.items():
        if re.search(rf"(?:[-/\s(]|(?:tj|pm|pc|mp|dp|tc|tce|trf|trt|tre|sefaz|detran|prefeitura|governo|camara|assembleia|universidade|uf|if)[-\s/]?){uf}(?![a-zA-ZÀ-ÿ])", text):
            return state_name
    # 2. Nomes de estados e capitais
    for state_name, kws in BRAZIL_STATE_KEYWORDS:
        for kw in kws:
            if re.search(rf"(?<![\wÀ-ÿ]){re.escape(kw)}(?![\wÀ-ÿ])", low):
                return state_name
    if any(org in low for org in NATIONAL_ORGANS):
        return "Nacional"
    return "Nacional"


def detect_entertainment_category(text: str, default_cat: str) -> str:
    low = text.lower()
    if any(k in low for k in ("orquestra", "sinfônica", "sinfonica", "filarmônica", "filarmonica", "ópera", "opera", "concerto", "maestro", "violino", "piano", "câmara")):
        return "Orquestra & Clássica"
    if any(k in low for k in ("teatro", "peça", "espetáculo", "espetaculo", "musical", "dança", "balé", "ballet", "palco", "dramaturgia")):
        return "Teatro & Dança"
    if any(k in low for k in ("exposição", "exposicao", "museu", "galeria", "mostra", "bienal", "pinacoteca", "masp", "ccbb", "sesc")):
        return "Exposições & Museus"
    if any(k in low for k in ("show", "turnê", "turne", "festival", "lollapalooza", "rock in rio", "palco", "ingresso", "ingressos", "música", "musica", "cantor", "banda")):
        return "Shows & Música"
    return default_cat


def extract_max_salary(text: str) -> float:
    """Extrai o maior salário em R$ mencionado no texto (ex.: 'R$ 17,7 mil', 'R$ 22.500,00', '35 mil')."""
    values: list[float] = []
    # Padrão 1: "R$ 17,7 mil" ou "R$ 22 mil"
    for m in re.finditer(r"r\$\s*(\d+(?:[.,]\d+)?)\s*mil\b", text, re.I):
        num = float(m.group(1).replace(",", ".")) * 1000.0
        if 1000 <= num <= 100000:
            values.append(num)
    # Padrão 2: "R$ 12.500,00" ou "R$ 12.500" ou "R$ 4.850"
    for m in re.finditer(r"r\$\s*(\d{1,2}\.\d{3})(?:,\d{2})?", text, re.I):
        num = float(m.group(1).replace(".", ""))
        if 1000 <= num <= 100000:
            values.append(num)
    # Padrão 3: "salário de 15 mil" / "ganhos de 20 mil"
    for m in re.finditer(r"(?:sal[aá]rio|remunera[cç][aã]o|ganhos?|at[eé])\s+(?:de\s+)?(\d+(?:[.,]\d+)?)\s*mil\b", text, re.I):
        num = float(m.group(1).replace(",", ".")) * 1000.0
        if 1000 <= num <= 100000:
            values.append(num)
    return max(values) if values else 0.0


def classify_salary_band(salary: float) -> str:
    if salary <= 0:
        return "a_definir"
    if salary <= 10000:
        return "ate_10k"
    if salary <= 15000:
        return "10k_15k"
    if salary <= 20000:
        return "15k_20k"
    if salary <= 30000:
        return "acima_20k"
    return "acima_30k"


def detect_exam_status(text: str) -> str:
    low = text.lower()
    if any(k in low for k in ("edital publicado", "inscrições abertas", "inscricoes abertas", "edital aberto", "edital lançado", "edital sai", "saiu o edital", "vagas abertas", "edital nº", "abertas as inscrições")):
        return "Edital Publicado"
    if any(k in low for k in ("autorizado", "autorização", "autorizacao", "comissão formada", "comissao formada", "banca definida", "banca escolhida", "banca contratada")):
        return "Autorizado"
    return "Previsto"


def detect_banca(text: str) -> tuple[int, str]:
    low = text.lower()
    for banca_nome, aliases in BANCAS_CONHECIDAS:
        for alias in aliases:
            if re.search(rf"(?<![\wÀ-ÿ]){re.escape(alias)}(?![\wÀ-ÿ])", low):
                return 1, banca_nome
    if any(k in low for k in ("banca definida", "banca escolhida", "banca contratada", "banca organizadora definida")):
        return 1, "Definida"
    return 0, ""


def init_module_tables(sqlite_path: Path = SQLITE_PATH) -> None:
    sqlite_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(sqlite_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS entertainment_events (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                subtitle TEXT NOT NULL,
                state TEXT NOT NULL,
                category TEXT NOT NULL,
                source_name TEXT NOT NULL,
                source_url TEXT NOT NULL,
                image_url TEXT NOT NULL,
                published_at TEXT NOT NULL,
                ingested_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS public_exams (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                subtitle TEXT NOT NULL,
                state TEXT NOT NULL,
                salary_max REAL NOT NULL DEFAULT 0,
                salary_band TEXT NOT NULL,
                status TEXT NOT NULL,
                banca_definida INTEGER NOT NULL DEFAULT 0,
                banca_nome TEXT NOT NULL DEFAULT '',
                source_name TEXT NOT NULL,
                source_url TEXT NOT NULL,
                image_url TEXT NOT NULL,
                published_at TEXT NOT NULL,
                ingested_at TEXT NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def _parse_feed_items(url: str) -> list[ET.Element]:
    raw = _http_get(url, timeout=10)
    if not raw:
        return []
    try:
        root = ET.fromstring(raw)
    except ET.ParseError:
        return []
    items = root.findall(".//item")
    if not items:
        items = root.findall(".//{http://www.w3.org/2005/Atom}entry")
    return items


def collect_entertainment(conn: sqlite3.Connection) -> int:
    now_iso = datetime.now().isoformat(timespec="seconds")
    upserted = 0
    for feed in ENTERTAINMENT_FEEDS:
        items = _parse_feed_items(feed["url"])
        count = 0
        for item in items[:20]:
            title_el = item.find("title")
            link_el = item.find("link")
            desc_el = item.find("description")
            pub_el = item.find("pubDate")
            title = _strip_html(title_el.text if title_el is not None and title_el.text else "")
            link = (link_el.text or (link_el.attrib.get("href") if link_el is not None else "") or "").strip() if link_el is not None else ""
            if not title or len(title) < 18 or not link.startswith("http"):
                continue
            raw_desc = desc_el.text if desc_el is not None and desc_el.text else ""
            for ch in item:
                if ch.tag.lower().endswith("encoded") and ch.text:
                    raw_desc = ch.text + " " + raw_desc
                    break
            clean = _strip_html(raw_desc) or title
            low = f"{title} {clean}".lower()
            if any(bad in low for bad in ENT_BLOCKED):
                continue

            # Para G1 Música e Catraca Livre, prioriza agenda cultural, shows, orquestras, teatro e exposições
            if feed["name"] in ("G1 Música", "Catraca Livre", "Rolling Stone Brasil"):
                cultural_hits = (
                    "show", "shows", "orquestra", "teatro", "festival", "exposição", "exposicao",
                    "museu", "concerto", "turnê", "turne", "espetáculo", "espetaculo", "musical",
                    "grátis", "gratuito", "gratuita", "ingresso", "ingressos", "palco", "sinfônica",
                    "filarmônica", "ópera", "mostra", "dança", "cultura", "sesc", "ccbb",
                )
                if not any(k in low for k in cultural_hits):
                    continue

            subtitle = clean[:180].rsplit(" ", 1)[0] + ("…" if len(clean) > 180 else "")
            image_url = _extract_image_from_xml(item, raw_desc) or ""
            if not _is_valid_photo_url(image_url):
                image_url = ""
            published_at = _parse_date(pub_el.text if pub_el is not None else None)
            state = detect_brazil_state(f"{title} {subtitle}")
            category = detect_entertainment_category(f"{title} {subtitle}", feed["default_cat"])
            ev_id = "ent-" + hashlib.sha1(link.encode("utf-8")).hexdigest()[:12]

            cur = conn.execute(
                """
                INSERT OR REPLACE INTO entertainment_events (
                    id, title, subtitle, state, category, source_name, source_url,
                    image_url, published_at, ingested_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (ev_id, title, subtitle, state, category, feed["name"], link, image_url, published_at, now_iso),
            )
            upserted += cur.rowcount
            count += 1
            if count >= 10:
                break
        print(f"[Entretenimento] {feed['name']}: {count} eventos/pautas culturais")
    return upserted


def collect_concursos(conn: sqlite3.Connection) -> int:
    now_iso = datetime.now().isoformat(timespec="seconds")
    upserted = 0
    for feed in CONCURSOS_FEEDS:
        items = _parse_feed_items(feed["url"])
        count = 0
        for item in items[:25]:
            title_el = item.find("title")
            link_el = item.find("link")
            desc_el = item.find("description")
            pub_el = item.find("pubDate")
            title = _strip_html(title_el.text if title_el is not None and title_el.text else "")
            link = (link_el.text or (link_el.attrib.get("href") if link_el is not None else "") or "").strip() if link_el is not None else ""
            if not title or len(title) < 16 or not link.startswith("http"):
                continue
            raw_desc = desc_el.text if desc_el is not None and desc_el.text else ""
            for ch in item:
                if ch.tag.lower().endswith("encoded") and ch.text:
                    raw_desc = ch.text + " " + raw_desc
                    break
            clean = _strip_html(raw_desc) or title
            full_text = f"{title} {clean}"
            low = full_text.lower()

            # Filtra só pautas realmente de concurso público / processo seletivo / edital
            if not any(k in low for k in ("concurso", "edital", "vagas", "processo seletivo", "certame", "banca", "nomeação", "aprovados")):
                continue

            subtitle = clean[:200].rsplit(" ", 1)[0] + ("…" if len(clean) > 200 else "")
            image_url = _extract_image_from_xml(item, raw_desc) or ""
            if not _is_valid_photo_url(image_url):
                image_url = ""
            published_at = _parse_date(pub_el.text if pub_el is not None else None)
            state = detect_brazil_state(f"{title} {subtitle}")
            salary_max = extract_max_salary(full_text)
            salary_band = classify_salary_band(salary_max)
            status = detect_exam_status(full_text)
            banca_def, banca_nome = detect_banca(full_text)
            exam_id = "conc-" + hashlib.sha1(link.encode("utf-8")).hexdigest()[:12]

            cur = conn.execute(
                """
                INSERT OR REPLACE INTO public_exams (
                    id, title, subtitle, state, salary_max, salary_band, status,
                    banca_definida, banca_nome, source_name, source_url,
                    image_url, published_at, ingested_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    exam_id, title, subtitle, state, salary_max, salary_band, status,
                    banca_def, banca_nome, feed["name"], link, image_url, published_at, now_iso,
                ),
            )
            upserted += cur.rowcount
            count += 1
        print(f"[Concursos] {feed['name']}: {count} concursos coletados")
    return upserted


def export_modules_via_duckdb(sqlite_path: Path = SQLITE_PATH) -> tuple[dict[str, Any], dict[str, Any]]:
    """Usa DuckDB lendo SQLite para filtrar janelas de validade e gerar os JSONs leves."""
    today_str = date.today().isoformat()
    sqlite_posix = sqlite_path.resolve().as_posix()

    con = duckdb.connect(database=":memory:")
    try:
        con.execute("INSTALL sqlite;")
        con.execute("LOAD sqlite;")
        con.execute(f"ATTACH '{sqlite_posix}' AS mod_db (TYPE SQLITE, READ_ONLY);")

        ent_rows = con.execute(
            f"""
            SELECT id, title, subtitle, state, category, source_name, source_url,
                   image_url, published_at,
                   GREATEST(DATE_DIFF('day', CAST(published_at AS DATE), CAST('{today_str}' AS DATE)), 0) AS age_days
            FROM mod_db.entertainment_events
            WHERE DATE_DIFF('day', CAST(published_at AS DATE), CAST('{today_str}' AS DATE)) <= 14
            ORDER BY age_days ASC, ingested_at DESC
            LIMIT 60
            """
        ).fetchall()
        ent_cols = ["id", "title", "subtitle", "state", "category", "source_name", "source_url", "image_url", "published_at", "age_days"]
        ent_payload = {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "total": len(ent_rows),
            "items": [dict(zip(ent_cols, r)) for r in ent_rows],
        }

        conc_rows = con.execute(
            f"""
            SELECT id, title, subtitle, state, salary_max, salary_band, status,
                   banca_definida, banca_nome, source_name, source_url,
                   image_url, published_at,
                   GREATEST(DATE_DIFF('day', CAST(published_at AS DATE), CAST('{today_str}' AS DATE)), 0) AS age_days
            FROM mod_db.public_exams
            WHERE DATE_DIFF('day', CAST(published_at AS DATE), CAST('{today_str}' AS DATE)) <= 30
            ORDER BY
                CASE status WHEN 'Edital Publicado' THEN 0 WHEN 'Autorizado' THEN 1 ELSE 2 END,
                salary_max DESC,
                age_days ASC
            LIMIT 120
            """
        ).fetchall()
        conc_cols = [
            "id", "title", "subtitle", "state", "salary_max", "salary_band", "status",
            "banca_definida", "banca_nome", "source_name", "source_url",
            "image_url", "published_at", "age_days",
        ]
        conc_payload = {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "total": len(conc_rows),
            "items": [dict(zip(conc_cols, r)) for r in conc_rows],
        }

        ENTERTAINMENT_JSON.write_text(json.dumps(ent_payload, ensure_ascii=False, indent=2), encoding="utf-8")
        CONCURSOS_JSON.write_text(json.dumps(conc_payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return ent_payload, conc_payload
    finally:
        con.close()


def run_modules_pipeline() -> None:
    init_module_tables(SQLITE_PATH)
    conn = sqlite3.connect(SQLITE_PATH)
    try:
        ent_n = collect_entertainment(conn)
        conc_n = collect_concursos(conn)
        conn.commit()
    finally:
        conn.close()

    ent_payload, conc_payload = export_modules_via_duckdb(SQLITE_PATH)
    print(
        f"[Módulos | SQLite -> DuckDB] OK | Entretenimento: {ent_payload['total']} ativos "
        f"(+{ent_n}) | Concursos: {conc_payload['total']} ativos (+{conc_n})"
    )


if __name__ == "__main__":
    run_modules_pipeline()
