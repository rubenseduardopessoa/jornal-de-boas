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
PROMOCOES_JSON = DATA_DIR / "promocoes.json"

PROMOCOES_FEEDS = [
    {"name": "Melhores Destinos", "url": "https://www.melhoresdestinos.com.br/feed", "default_cat": "Passagens Aéreas"},
    {"name": "Passageiro de Primeira", "url": "https://passageirodeprimeira.com/feed/", "default_cat": "Milhas & Pontos"},
    {"name": "Melhores Cartões", "url": "https://www.melhorescartoes.com.br/feed", "default_cat": "Descontos, Cashback & Vouchers"},
    {"name": "Império das Milhas", "url": "https://imperiodasmilhas.com/feed/", "default_cat": "Milhas & Pontos"},
    {"name": "Mestre das Milhas", "url": "https://mestredasmilhas.com/feed/", "default_cat": "Milhas & Pontos"},
]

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
    # 1. Siglas explícitas em órgãos (ex.: TJ-SP, TCDF, SEFAZ/MG, PM BA, PC-DF, PGDF)
    for uf, state_name in STATE_ACRONYMS.items():
        if re.search(rf"(?:[-/\s(]|(?:[Tt][Jj]|[Pp][Mm]|[Pp][Cc]|[Mm][Pp]|[Dd][Pp]|[Tt][Cc]|[Tt][Cc][Ee]|[Tt][Cc][Mm]|[Tt][Rr][Ff]|[Tt][Rr][Tt]|[Tt][Rr][Ee]|[Pp][Gg]|[Pp][Gg][Ee]|[Cc][Bb][Mm]|[Ss][Ee][Ff][Aa][Zz]|[Dd][Ee][Tt][Rr][Aa][Nn]|[Pp]refeitura|[Gg]overno|[Cc]amara|[Aa]ssembleia|[Uu][Ff]|[Ii][Ff])[-\s/]?){uf}(?![a-zA-ZÀ-ÿ])", text):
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


GENERIC_ROUNDUP_PATTERNS = (
    r"^\s*concursos\b",
    r"^\s*concurso p[uú]blico\s*:",
    r"\bmelhores concursos\b",
    r"\blista de concursos\b",
    r"\bpanorama\b",
    r"\bconfira os editais\b",
    r"\beditais abertos e previstos\b",
    r"\bvagas previstas no brasil\b",
    r"\boportunidades previstas\b",
    r"\bplano de estudos\b",
    r"\bo que priorizar\b",
    r"\blinha do tempo\b",
    r"\bpasso a passo\b",
    r"\baula ao vivo\b",
    r"\bsimulado\b",
    r"\bwebin[aá]rio\b",
    r"\bcomo estudar\b",
    r"\bassinatura ilimitada\b",
    r"\bgabaritos?\b",
    r"\bresultado (?:final|preliminar|definitivo)\b",
    r"\bhomologa[cç][aã]o\b",
    r"\bhomologad[oa]\b",
    r"\blocais? de prova\b",
    r"\bprova aplicada\b",
    r"\bcorre[cç][aã]o extraoficial\b",
    r"\brecursos contra\b",
    r"\bconvoca[cç][aã]o para\b",
)


def is_non_specific_exam_post(title: str) -> bool:
    """Bloqueia listas genéricas ('Concursos 2027', 'Concursos Jurídicos') e notas pós-prova (gabarito/resultado)."""
    low = (title or "").strip().lower()
    return any(re.search(pat, low) for pat in GENERIC_ROUNDUP_PATTERNS)


def detect_exam_status(title: str, subtitle: str = "") -> str:
    t_low = (title or "").lower()
    lead_low = f"{t_low} {(subtitle or '').lower()}"
    pub_keys = (
        "edital publicado", "inscrições abertas", "inscricoes abertas",
        "edital aberto", "edital lançado", "edital lancado", "edital saiu",
        "saiu o edital", "saiu!", "vagas abertas", "edital nº",
        "abertas as inscrições", "abre inscrições", "abre inscricoes",
        "inscrições em ", "inscricoes em ",
    )
    if any(k in t_low for k in pub_keys):
        return "Edital Publicado"
    if any(k in t_low for k in ("previsto", "previstos", "previstas", "em estudo")):
        return "Previsto"
    if any(k in t_low for k in ("autorizado", "autorização", "autorizacao", "comissão formada", "comissao formada", "banca definida", "banca escolhida", "banca contratada")):
        return "Autorizado"
    if any(k in lead_low for k in pub_keys):
        return "Edital Publicado"
    if any(k in lead_low for k in ("autorizado", "autorização", "autorizacao", "comissão formada", "comissao formada", "banca definida", "banca escolhida", "banca contratada")):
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


def detect_career_area(text: str) -> str:
    low = text.lower()
    if any(k in low for k in ("diplomata", "cacd", "itamaraty", "comércio exterior", "comercio exterior", "mdic", "ipea", "ibge", "inpe", "embrapa", "pesquisador", "cnpq", "capes", "bacen", "banco central", "cvm", "bndes", "relações internacionais")):
        return "Diplomacia, Comércio Ext. & Pesquisa"
    if any(k in low for k in ("juiz", "magistratura", "promotor", "ministério público", "mp-", "mp/", "defensor", "procurador", "agu", "pge", "pgm", "delegado", "oab", "cartório", "jurídic", "advogado público")):
        return "Carreiras Jurídicas"
    if any(k in low for k in ("receita federal", "sefaz", "auditor fiscal", "auditor-fiscal", "fiscal", "tcu", "tce", "cgu", "iss ", "tributári", "controle externo", "fazenda")):
        return "Carreira Fiscal & Controle"
    if any(k in low for k in ("polícia", "policia", "pm-", "pm/", "pc-", "pc/", "pf ", "prf", "bombeiro", "policial", "penal", "guarda municipal", "perito criminal", "escrivão", "agente de polícia", "abin")):
        return "Carreira Policial"
    if any(k in low for k in ("médico", "medico", "enferm", "saúde", "saude", "ebserh", "fiocruz", "professor", "docente", "educação", "educacao", "universidade", "instituto federal", "hospital")):
        return "Saúde & Educação"
    if any(k in low for k in ("tecnologia", "ti ", "dados", "desenvolvedor", "engenheiro", "engenharia", "petrobras", "anpd", "serpro", "dataprev", "sistemas")):
        return "Tecnologia & Engenharia"
    return "Administrativa & Tribunais"


def detect_education_levels(text: str) -> str:
    low = text.lower()
    tags: list[str] = []
    if any(k in low for k in ("nível médio", "nivel medio", "ensino médio", "ensino medio", "técnico judiciário", "técnico administrativo", "assistente administrativo", "níveis médio")):
        tags.append("Nível Médio")
    if any(k in low for k in ("nível superior", "nivel superior", "ensino superior", "graduação", "analista", "auditor", "delegado", "juiz", "promotor", "procurador", "médico", "engenheiro", "professor")):
        tags.append("Nível Superior")
    if any(k in low for k in ("qualquer área", "qualquer area", "qualquer formação", "qualquer formacao", "todas as áreas", "todas as formações", "formação em qualquer", "receita federal", "polícia federal", "prf", "cnu", "inss", "banco do brasil", "caixa")):
        tags.append("Todas as Formações")
    if not tags:
        tags.append("Nível Superior")
    return ",".join(tags)


def detect_promo_category(text: str, default_cat: str) -> str:
    low = text.lower()
    if any(k in low for k in ("milhas", "pontos", "livelo", "esfera", "smiles", "latam pass", "azul fidelidade", "tudoazul", "transferência bonificada", "bônus de até", "bonus de ate", "clube ")):
        return "Milhas & Pontos"
    if any(k in low for k in ("passagem", "passagens", "voo", "voos", "aérea", "aerea", "voando", "ida e volta", "bilhete", "companhia aérea")):
        return "Passagens Aéreas"
    if any(k in low for k in ("pacote", "pacotes", "hotel", "hotéis", "hoteis", "resort", "diária", "diarias", "hospedagem", "all inclusive", "cruzeiro")):
        return "Pacotes & Hotéis"
    if any(k in low for k in ("cashback", "cupom", "voucher", "desconto", "off", "cartão", "cartao", "anuidade grátis", "anuidade gratis", "oferta", "promoção", "promocao")):
        return "Descontos, Cashback & Vouchers"
    return default_cat


def detect_promo_deadline(text: str) -> int:
    low = text.lower()
    return 1 if any(k in low for k in ("só hoje", "so hoje", "último dia", "ultimo dia", "últimos dias", "ultimos dias", "até hoje", "ate hoje", "até o dia", "ate o dia", "tempo limitado", "corre", "expira", "bônus", "cupom", "voucher")) else 0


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
                career_area TEXT NOT NULL DEFAULT 'Administrativa & Tribunais',
                education_level TEXT NOT NULL DEFAULT 'Nível Superior',
                source_name TEXT NOT NULL,
                source_url TEXT NOT NULL,
                image_url TEXT NOT NULL,
                published_at TEXT NOT NULL,
                ingested_at TEXT NOT NULL
            )
            """
        )
        # Migração segura de colunas novas em public_exams
        exam_cols = {r[1] for r in conn.execute("PRAGMA table_info(public_exams)").fetchall()}
        if "career_area" not in exam_cols:
            conn.execute("ALTER TABLE public_exams ADD COLUMN career_area TEXT NOT NULL DEFAULT 'Administrativa & Tribunais'")
        if "education_level" not in exam_cols:
            conn.execute("ALTER TABLE public_exams ADD COLUMN education_level TEXT NOT NULL DEFAULT 'Nível Superior'")

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS promotions (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                subtitle TEXT NOT NULL,
                category TEXT NOT NULL,
                has_deadline INTEGER NOT NULL DEFAULT 0,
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

            # Filtra só pautas realmente de concurso público específico (bloqueia listas genéricas e gabaritos)
            if is_non_specific_exam_post(title):
                continue
            if not any(k in low for k in ("concurso", "edital", "vagas", "processo seletivo", "certame", "banca")):
                continue

            subtitle = clean[:200].rsplit(" ", 1)[0] + ("…" if len(clean) > 200 else "")
            image_url = _extract_image_from_xml(item, raw_desc) or ""
            if not _is_valid_photo_url(image_url):
                image_url = ""
            published_at = _parse_date(pub_el.text if pub_el is not None else None)
            state = detect_brazil_state(f"{title} {subtitle}")
            salary_max = extract_max_salary(full_text)
            salary_band = classify_salary_band(salary_max)
            status = detect_exam_status(title, subtitle)
            banca_def, banca_nome = detect_banca(full_text)
            career_area = detect_career_area(full_text)
            education_level = detect_education_levels(full_text)
            exam_id = "conc-" + hashlib.sha1(link.encode("utf-8")).hexdigest()[:12]

            cur = conn.execute(
                """
                INSERT OR REPLACE INTO public_exams (
                    id, title, subtitle, state, salary_max, salary_band, status,
                    banca_definida, banca_nome, career_area, education_level,
                    source_name, source_url, image_url, published_at, ingested_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    exam_id, title, subtitle, state, salary_max, salary_band, status,
                    banca_def, banca_nome, career_area, education_level,
                    feed["name"], link, image_url, published_at, now_iso,
                ),
            )
            upserted += cur.rowcount
            count += 1
        print(f"[Concursos] {feed['name']}: {count} concursos coletados")

    # Higienização e reclassificação de todos os registros existentes (remove listas genéricas e gabaritos)
    for row_id, r_title, r_sub in conn.execute("SELECT id, title, subtitle FROM public_exams").fetchall():
        if is_non_specific_exam_post(r_title):
            conn.execute("DELETE FROM public_exams WHERE id = ?", (row_id,))
        else:
            new_state = detect_brazil_state(f"{r_title} {r_sub}")
            new_status = detect_exam_status(r_title, r_sub)
            conn.execute(
                "UPDATE public_exams SET state = ?, status = ? WHERE id = ?",
                (new_state, new_status, row_id),
            )
    return upserted


def collect_promotions(conn: sqlite3.Connection) -> int:
    now_iso = datetime.now().isoformat(timespec="seconds")
    upserted = 0
    for feed in PROMOCOES_FEEDS:
        items = _parse_feed_items(feed["url"])
        count = 0
        for item in items[:15]:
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
            low = f"{title} {clean}".lower()
            if any(bad in low for bad in ENT_BLOCKED):
                continue

            # Exige sinal real de promoção, desconto, milhas, passagem, pacote, bônus ou voucher
            promo_hits = (
                "promoção", "promocao", "desconto", "off", "milhas", "pontos", "bônus", "bonus",
                "passagem", "passagens", "voo", "voos", "pacote", "hotel", "hotéis", "resort",
                "cashback", "cupom", "voucher", "grátis", "gratis", "barato", "baratas",
                "livelo", "esfera", "smiles", "latam", "azul", "cartão", "cartao", "oferta",
                "a partir de r$", "por r$",
            )
            if not any(k in low for k in promo_hits):
                continue

            subtitle = clean[:190].rsplit(" ", 1)[0] + ("…" if len(clean) > 190 else "")
            image_url = _extract_image_from_xml(item, raw_desc) or ""
            if not _is_valid_photo_url(image_url):
                image_url = ""
            published_at = _parse_date(pub_el.text if pub_el is not None else None)
            category = detect_promo_category(f"{title} {subtitle}", feed["default_cat"])
            has_deadline = detect_promo_deadline(f"{title} {subtitle}")
            promo_id = "promo-" + hashlib.sha1(link.encode("utf-8")).hexdigest()[:12]

            cur = conn.execute(
                """
                INSERT OR REPLACE INTO promotions (
                    id, title, subtitle, category, has_deadline, source_name,
                    source_url, image_url, published_at, ingested_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (promo_id, title, subtitle, category, has_deadline, feed["name"], link, image_url, published_at, now_iso),
            )
            upserted += cur.rowcount
            count += 1
        print(f"[Promoções] {feed['name']}: {count} promoções confiáveis")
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
                   banca_definida, banca_nome, career_area, education_level,
                   source_name, source_url, image_url, published_at,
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
            "banca_definida", "banca_nome", "career_area", "education_level",
            "source_name", "source_url", "image_url", "published_at", "age_days",
        ]
        conc_payload = {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "total": len(conc_rows),
            "items": [dict(zip(conc_cols, r)) for r in conc_rows],
        }

        promo_rows = con.execute(
            f"""
            SELECT id, title, subtitle, category, has_deadline, source_name,
                   source_url, image_url, published_at,
                   GREATEST(DATE_DIFF('day', CAST(published_at AS DATE), CAST('{today_str}' AS DATE)), 0) AS age_days
            FROM mod_db.promotions
            WHERE DATE_DIFF('day', CAST(published_at AS DATE), CAST('{today_str}' AS DATE)) <= 7
            ORDER BY age_days ASC, has_deadline DESC, ingested_at DESC
            LIMIT 80
            """
        ).fetchall()
        promo_cols = [
            "id", "title", "subtitle", "category", "has_deadline", "source_name",
            "source_url", "image_url", "published_at", "age_days",
        ]
        promo_payload = {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "total": len(promo_rows),
            "items": [dict(zip(promo_cols, r)) for r in promo_rows],
        }

        ENTERTAINMENT_JSON.write_text(json.dumps(ent_payload, ensure_ascii=False, indent=2), encoding="utf-8")
        CONCURSOS_JSON.write_text(json.dumps(conc_payload, ensure_ascii=False, indent=2), encoding="utf-8")
        PROMOCOES_JSON.write_text(json.dumps(promo_payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return ent_payload, conc_payload, promo_payload
    finally:
        con.close()


def run_modules_pipeline() -> None:
    init_module_tables(SQLITE_PATH)
    conn = sqlite3.connect(SQLITE_PATH)
    try:
        ent_n = collect_entertainment(conn)
        conc_n = collect_concursos(conn)
        promo_n = collect_promotions(conn)
        conn.commit()
    finally:
        conn.close()

    ent_payload, conc_payload, promo_payload = export_modules_via_duckdb(SQLITE_PATH)
    print(
        f"[Módulos | SQLite -> DuckDB] OK | Entretenimento: {ent_payload['total']} (+{ent_n}) | "
        f"Concursos: {conc_payload['total']} (+{conc_n}) | Promoções: {promo_payload['total']} (+{promo_n})"
    )


if __name__ == "__main__":
    run_modules_pipeline()
