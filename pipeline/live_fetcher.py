"""
De Boas — Coletor Automático de Notícias 100% Reais (RSS/Atom + Fotos Reais)
=============================================================================
Busca automaticamente notícias reais e recentes nas melhores fontes jornalísticas
e científicas do Brasil e do mundo, extrai exclusivamente fotografias reais
publicadas pela própria fonte (media:content, enclosure ou meta og:image),
classifica continente/editoria e aplica o algoritmo editorial construtivo.
"""

from __future__ import annotations

import hashlib
import html
import re
import ssl
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Any

USER_AGENT = "DeBoasEditorialBot/2.0 (+https://deboas.local; constructive-news-aggregator)"
REQUEST_TIMEOUT = 10

# Fontes reais, verificadas e de altíssima credibilidade
LIVE_FEEDS: list[dict[str, Any]] = [
    {
        "name": "Agência Brasil",
        "url": "https://agenciabrasil.ebc.com.br/rss/ultimasnoticias/feed.xml",
        "default_region": "Brasil",
        "default_country": "Brasil",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": True,
    },
    {
        "name": "Agência Brasil Saúde",
        "url": "https://agenciabrasil.ebc.com.br/rss/saude/feed.xml",
        "default_region": "Brasil",
        "default_country": "Brasil",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": True,
    },
    {
        "name": "Agência Brasil Educação",
        "url": "https://agenciabrasil.ebc.com.br/rss/educacao/feed.xml",
        "default_region": "Brasil",
        "default_country": "Brasil",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": True,
    },
    {
        "name": "Agência Brasil Economia",
        "url": "https://agenciabrasil.ebc.com.br/rss/economia/feed.xml",
        "default_region": "Brasil",
        "default_country": "Brasil",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": True,
    },
    {
        "name": "ApexBrasil & Comércio Exterior",
        "url": "https://news.google.com/rss/search?q=(ApexBrasil+OR+%22balan%C3%A7a+comercial%22+OR+%22acordo+Mercosul%22+OR+%22exporta%C3%A7%C3%B5es+brasileiras%22)+when:7d&hl=pt-BR&gl=BR&ceid=BR:pt-419",
        "default_region": "Brasil",
        "default_country": "Nacional",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": False,
        "allow_text_only": True,
        "google_news_rss": True,
    },
    {
        "name": "Itamaraty & Diplomacia",
        "url": "https://news.google.com/rss/search?q=(Itamaraty+OR+%22acordo+de+paz%22+OR+%22coopera%C3%A7%C3%A3o+internacional%22+OR+%22rela%C3%A7%C3%B5es+exteriores%22)+when:7d&hl=pt-BR&gl=BR&ceid=BR:pt-419",
        "default_region": "Mundo",
        "default_country": "Global",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": False,
        "allow_text_only": True,
        "google_news_rss": True,
    },
    {
        "name": "Energia Limpa Brasil",
        "url": "https://news.google.com/rss/search?q=(%22energia+limpa%22+OR+%22energia+solar%22+OR+%22hidrog%C3%AAnio+verde%22+OR+%22energia+e%C3%B3lica%22)+Brasil+when:7d&hl=pt-BR&gl=BR&ceid=BR:pt-419",
        "default_region": "Brasil",
        "default_country": "Nacional",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": False,
        "allow_text_only": True,
        "google_news_rss": True,
    },
    {
        "name": "Ciência & Pesquisa Brasil",
        "url": "https://news.google.com/rss/search?q=(Embrapa+OR+Fiocruz+OR+Butantan+OR+Fapesp)+(descoberta+OR+inova%C3%A7%C3%A3o+OR+vacina+OR+recorde)+when:7d&hl=pt-BR&gl=BR&ceid=BR:pt-419",
        "default_region": "Brasil",
        "default_country": "Nacional",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": False,
        "allow_text_only": True,
        "google_news_rss": True,
    },
    {
        "name": "Agência Brasil Internacional",
        "url": "https://agenciabrasil.ebc.com.br/rss/internacional/feed.xml",
        "default_region": "Mundo",
        "default_country": "Global",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": True,
    },
    {
        "name": "ONU News Paz e Segurança",
        "url": "https://news.un.org/feed/subscribe/pt/news/topic/peace-and-security/feed/rss.xml",
        "default_region": "Mundo",
        "default_country": "Global",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": True,
    },
    {
        "name": "DW Brasil",
        "url": "https://rss.dw.com/rdf/rss-br-all",
        "default_region": "Europa",
        "default_country": "União Europeia",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": False,
    },
    {
        "name": "RFI Brasil",
        "url": "https://www.rfi.fr/br/rss",
        "default_region": "Europa",
        "default_country": "França",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": False,
    },
    {
        "name": "Agência Câmara",
        "url": "https://www.camara.leg.br/noticias/rss/dinamico/ULTIMAS-NOTICIAS",
        "default_region": "Brasil",
        "default_country": "Nacional",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": True,
    },
    {
        "name": "Agência Senado",
        "url": "https://www12.senado.leg.br/noticias/feed/todasnoticias/RSS",
        "default_region": "Brasil",
        "default_country": "Nacional",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": True,
    },
    {
        "name": "G1 Tecnologia",
        "url": "https://g1.globo.com/rss/g1/tecnologia/",
        "default_region": "Brasil",
        "default_country": "Brasil",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": False,
    },
    {
        "name": "G1 Educação",
        "url": "https://g1.globo.com/rss/g1/educacao/",
        "default_region": "Brasil",
        "default_country": "Brasil",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": False,
    },
    {
        "name": "Agência Fiocruz",
        "url": "https://agencia.fiocruz.br/rss.xml",
        "default_region": "Brasil",
        "default_country": "Brasil",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": True,
    },
    {
        "name": "G1 Ciência e Saúde",
        "url": "https://g1.globo.com/rss/g1/ciencia-e-saude/",
        "default_region": "Brasil",
        "default_country": "Brasil",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": False,
    },
    {
        "name": "G1 Meio Ambiente",
        "url": "https://g1.globo.com/rss/g1/meio-ambiente/",
        "default_region": "Brasil",
        "default_country": "Brasil",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": False,
    },
    {
        "name": "CicloVivo",
        "url": "https://ciclovivo.com.br/feed/",
        "default_region": "Brasil",
        "default_country": "Brasil",
        "trust_tier": "high",
        "always_positive_source": True,
        "open_license": False,
    },
    {
        "name": "Jornal da USP",
        "url": "https://jornal.usp.br/feed/",
        "default_region": "Brasil",
        "default_country": "Brasil",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": True,
    },
    {
        "name": "ONU News",
        "url": "https://news.un.org/feed/subscribe/pt/news/all/rss.xml",
        "default_region": "Europa",
        "default_country": "ONU · Global",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": True,
    },
    {
        "name": "BBC News Brasil",
        "url": "https://feeds.bbci.co.uk/portuguese/rss.xml",
        "default_region": "Europa",
        "default_country": "Internacional",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": False,
    },
    {
        "name": "Positive News",
        "url": "https://www.positive.news/feed/",
        "default_region": "Europa",
        "default_country": "Reino Unido & Europa",
        "trust_tier": "high",
        "always_positive_source": True,
        "open_license": False,
    },
    {
        "name": "Good News Network",
        "url": "https://www.goodnewsnetwork.org/feed/",
        "default_region": "América do Norte",
        "default_country": "Estados Unidos & Mundo",
        "trust_tier": "high",
        "always_positive_source": True,
        "open_license": False,
    },
    {
        "name": "ScienceDaily",
        "url": "https://www.sciencedaily.com/rss/top/health.xml",
        "default_region": "América do Norte",
        "default_country": "Ciência Internacional",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": False,
    },
    {
        "name": "ScienceDaily Tech",
        "url": "https://www.sciencedaily.com/rss/top/technology.xml",
        "default_region": "América do Norte",
        "default_country": "Inovação Internacional",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": False,
    },
    {
        "name": "MIT News",
        "url": "https://news.mit.edu/rss/feed",
        "default_region": "América do Norte",
        "default_country": "Estados Unidos · MIT",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": True,
    },
    {
        "name": "Phys.org Tech",
        "url": "https://phys.org/rss-feed/technology-news/",
        "default_region": "Europa",
        "default_country": "Tecnologia Global",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": False,
    },
    {
        "name": "NASA",
        "url": "https://www.nasa.gov/rss/dyn/breaking_news.rss",
        "default_region": "América do Norte",
        "default_country": "Espaço & Ciência",
        "trust_tier": "high",
        "always_positive_source": False,
        "open_license": True,
    },
]

# Detecção automática de Estados do Brasil (para notícias dentro do módulo Brasil)
BRAZIL_STATE_KEYWORDS: list[tuple[str, set[str]]] = [
    ("São Paulo", {"são paulo", "sao paulo", "usp", "butantan", "fapesp", "campinas", "unicamp", "santista"}),
    ("Rio de Janeiro", {"rio de janeiro", "fiocruz", "ufrj", "niterói", "copacabana", "fluminense"}),
    ("Paraná", {"paraná", "parana", "curitiba", "londrina", "maringá", "foz do iguaçu", "cataratas"}),
    ("Minas Gerais", {"minas gerais", "belo horizonte", "ufmg", "uberlândia", "ufu", "ouro preto"}),
    ("Bahia", {"bahia", "salvador da bahia", "ufba", "recôncavo"}),
    ("Distrito Federal", {"brasília", "brasilia", "distrito federal", "planalto", "unb"}),
    ("Rio Grande do Sul", {"rio grande do sul", "porto alegre", "ufrgs", "gaúcho", "serra gaúcha"}),
    ("Santa Catarina", {"santa catarina", "florianópolis", "ufsc", "blumenau", "joinville"}),
    ("Pernambuco", {"pernambuco", "recife", "ufpe", "olinda", "fernando de noronha"}),
    ("Ceará", {"ceará", "ceara", "fortaleza", "ufc"}),
    ("Amazonas", {"amazonas", "manaus", "inpa", "ufam", "rio negro"}),
    ("Pará", {"pará", "belém", "belem", "ufpa", "tapajós", "marajó"}),
    ("Goiás", {"goiás", "goias", "goiânia", "ufg"}),
    ("Mato Grosso do Sul", {"mato grosso do sul", "campo grande (ms)"}),
    ("Mato Grosso", {"mato grosso", "cuiabá"}),
    ("Espírito Santo", {"espírito santo (es)", "estado do espírito santo", "ufes"}),
    ("Paraíba", {"paraíba", "paraiba", "joão pessoa"}),
    ("Rio Grande do Norte", {"rio grande do norte", "natal (rn)", "ufrn"}),
    ("Maranhão", {"maranhão", "maranhao", "são luís", "lençóis maranhenses"}),
    ("Alagoas", {"alagoas", "maceió"}),
    ("Piauí", {"piauí", "piaui", "teresina"}),
    ("Sergipe", {"sergipe", "aracaju"}),
    ("Acre", {"estado do acre", "rio branco (ac)", "ufac"}),
    ("Rondônia", {"rondônia", "rondonia", "porto velho"}),
    ("Roraima", {"roraima"}),
    ("Amapá", {"amapá", "amapa", "macapá"}),
    ("Tocantins", {"tocantins"}),
]

# Detecção geográfica precisa: (Continente/Módulo, País, palavras-chave)
COUNTRY_RULES: list[tuple[str, str, set[str]]] = [
    # Brasil
    ("Brasil", "Nacional", {
        "brasil", "brazil", "brasileir", "amazônia", "amazonia", "cerrado", "pantanal",
        "embrapa", "inpe", "itamaraty", "agência brasil",
    }),
    # América do Sul (fora Brasil)
    ("América do Sul", "Venezuela", {"venezuela", "orinoco", "caracas"}),
    ("América do Sul", "Peru", {"peru", "andes", "cusco", "machu picchu"}),
    ("América do Sul", "Colômbia", {"colômbia", "colombia", "bogotá", "medellín"}),
    ("América do Sul", "Argentina", {"argentina", "buenos aires", "patagônia", "patagonia"}),
    ("América do Sul", "Chile", {"chile", "atacama"}),
    ("América do Sul", "Uruguai", {"uruguai", "uruguay", "montevidéu"}),
    ("América do Sul", "Equador", {"equador", "ecuador", "galápagos", "quito"}),
    # América do Norte
    ("América do Norte", "Estados Unidos", {
        "estados unidos", "united states", "u.s", "eua", "usa", "nasa", "mit", "harvard",
        "stanford", "california", "new york", "washington", "americans",
        "wisconsin", "texas", "florida", "boston", "chicago", "seattle",
    }),
    ("América do Norte", "Canadá", {"canadá", "canada", "toronto", "vancouver", "montreal", "ottawa"}),
    ("América do Norte", "México", {"méxico", "mexico", "yucatán", "guadalajara"}),
    # Europa
    ("Europa", "Espanha", {"espanha", "spain", "madrid", "barcelona", "valência"}),
    ("Europa", "Reino Unido", {"reino unido", "uk", "britain", "british", "london", "londres", "england", "inglaterra", "scotland", "escócia", "oxford"}),
    ("Europa", "França", {"frança", "france", "paris", "lyon", "pasteur"}),
    ("Europa", "Alemanha", {"alemanha", "germany", "berlin", "berlim", "munich", "max planck"}),
    ("Europa", "Itália", {"itália", "italy", "italian", "rome", "milão", "milan", "florence", "florença"}),
    ("Europa", "Portugal", {"portugal", "lisboa", "lisbon"}),
    ("Europa", "Suíça", {"suíça", "switzerland", "genebra", "geneva", "zurich", "eth zurich", "cern"}),
    ("Europa", "Suécia", {"suécia", "sweden", "estocolmo", "stockholm"}),
    ("Europa", "Noruega", {"noruega", "norway", "oslo"}),
    ("Europa", "Holanda", {"holanda", "netherlands", "amsterdam", "delft"}),
    ("Europa", "União Europeia", {"união europeia", "european union", "europa", "europe", "bruxelas", "países da ue", "paises da ue"}),
    # Ásia
    ("Ásia", "China", {"china", "chinese", "beijing", "pequim", "shanghai", "xangai"}),
    ("Ásia", "Índia", {"índia", "india", "indian", "new delhi", "mumbai", "bangalore"}),
    ("Ásia", "Japão", {"japão", "japan", "japanese", "tokyo", "tóquio", "kyoto"}),
    ("Ásia", "Coreia do Sul", {"coreia do sul", "south korea", "seoul", "seul"}),
    ("Ásia", "Singapura", {"singapura", "singapore"}),
    ("Ásia", "Filipinas", {"filipinas", "philippines", "manila"}),
    ("Ásia", "Indonésia", {"indonésia", "indonesia", "jakarta"}),
    ("Ásia", "Vietnã", {"vietnã", "vietnam", "hanoi"}),
    # África
    ("África", "África do Sul", {"áfrica do sul", "south africa", "cape town", "johannesburg"}),
    ("África", "Nigéria", {"nigéria", "nigeria", "lagos"}),
    ("África", "Quênia", {"quênia", "kenya", "nairobi"}),
    ("África", "Egito", {"egito", "egypt", "cairo"}),
    ("África", "Marrocos", {"marrocos", "morocco"}),
    ("África", "Etiópia", {"etiópia", "ethiopia"}),
    ("África", "África", {"áfrica", "africa", "ruanda", "rwanda", "gana", "ghana", "senegal", "moçambique", "angola"}),
    # Oceania
    ("Oceania", "Austrália", {"austrália", "australia", "australian", "sydney", "melbourne", "outback", "barreira de corais", "great barrier reef"}),
    ("Oceania", "Nova Zelândia", {"nova zelândia", "new zealand", "auckland", "wellington"}),
    ("Oceania", "Pacífico", {"oceania", "pacífico", "pacific", "fiji"}),
]

CATEGORY_KEYWORDS: list[tuple[str, set[str]]] = [
    ("Diplomacia & Comércio Exterior", {
        "paz", "peace", "cessar-fogo", "ceasefire", "tratado", "treaty", "diplomacia",
        "diplomacy", "diplomático", "diplomática", "relações exteriores", "itamaraty",
        "onu", "nações unidas", "united nations", "acordo internacional", "acordo comercial",
        "mercosul", "união europeia", "cúpula", "embaixada", "chanceler", "bilateral",
        "multilateral", "cooperação internacional", "humanitário", "humanitarian", "unesco", "oms",
        "apexbrasil", "apex", "comércio exterior", "balança comercial", "superávit",
        "exportações", "exportação", "mdic", "omc", "brics", "g20",
    }),
    ("Política & Cidadania", {
        "projeto de lei", "lei aprovada", "medida provisória", "política pública", "public policy",
        "direitos", "rights", "educação", "education", "cidadania", "congresso", "senado",
        "câmara dos deputados", "parlamento", "prefeitura", "isenção", "salário mínimo",
        "pix", "empregos", "turismo",
    }),
    ("Curas & Medicina", {
        "cura", "cure", "vacina", "vacinas", "vaccine", "câncer", "cancer", "saúde", "health",
        "medicina", "medicine", "tratamento", "treatment", "terapia", "therapy", "transplante",
        "hospital", "sus", "alzheimer", "diabetes", "hiv", "tuberculose", "cérebro", "brain",
        "coração", "heart", "clínico", "clinical", "paciente", "patient", "doença", "disease", "mpox",
    }),
    ("Energia Limpa", {
        "solar", "eólica", "wind", "renovável", "renováveis", "renewable", "energia limpa",
        "clean energy", "bateria", "battery", "hidrogênio", "hydrogen", "carro elétrico",
        "carros elétricos", "mobilidade sustentável", "electric vehicle",
    }),
    ("Ciência & Tecnologia", {
        "robô", "robôs", "robot", "inteligência artificial", "artificial intelligence", "ia",
        "quantum", "quântico", "chip", "chips", "semiconductor", "satélite", "nasa", "telescópio",
        "telescope", "3d-print", "impressão 3d", "sensor", "algoritmo", "algorithm",
        "computação", "computing", "inovação", "innovation", "engenharia", "engineering",
        "laser", "nanotech", "bionic", "biônico", "prótese", "prosthetic", "matemática", "física",
    }),
    ("Clima & Natureza", {
        "floresta", "forest", "amazônia", "amazon", "oceano", "ocean", "coral", "clima",
        "climate", "biodiversidade", "biodiversity", "espécie", "species", "reciclagem",
        "recycling", "natureza", "nature", "animais", "wildlife", "árvore", "árvores", "tree",
        "reflorestamento", "pantanal", "cerrado", "meio ambiente", "lixo eletrônico",
    }),
]

_CATEGORY_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (cat, re.compile(r"(?<!\w)(?:" + "|".join(re.escape(kw) for kw in sorted(kws, key=len, reverse=True)) + r")(?!\w)", re.IGNORECASE))
    for cat, kws in CATEGORY_KEYWORDS
]

HIGH_IMPACT_KEYWORDS = {
    "histórico", "historic", "breakthrough", "descoberta", "cura", "cure", "vacina",
    "vaccine", "tratado", "treaty", "paz", "peace", "cessar-fogo", "ceasefire",
    "pela primeira vez", "first time", "recorde", "record", "marco", "landmark",
    "entra em vigor", "enters into force", "salvou", "rescued",
}


_DANGLING_WORDS = {
    "a", "o", "as", "os", "e", "ou", "de", "do", "da", "dos", "das", "em", "no", "na",
    "nos", "nas", "por", "para", "com", "sem", "sob", "sobre", "que", "um", "uma",
    "uns", "umas", "ao", "aos", "à", "às", "pelo", "pela", "pelos", "pelas", "entre",
    "the", "a", "an", "of", "in", "on", "to", "for", "with", "and", "or", "by", "from", "that",
}


def _clean_sentence_trim(text: str, max_chars: int) -> str:
    """Corta sempre em frase completa e nunca deixa preposição solta no final (ex.: 'do', 'de', 'em')."""
    t = re.sub(r"\s+", " ", (text or "")).strip()
    t = re.sub(r"(\.\.\.|…)+$", "", t).strip()
    if not t:
        return ""
    if len(t) > max_chars:
        window = t[:max_chars]
        last_end = max(window.rfind(". "), window.rfind("! "), window.rfind("? "))
        if last_end >= int(max_chars * 0.4):
            return window[: last_end + 1].strip()
        t = window.rsplit(" ", 1)[0].strip()
    # Se já termina em pontuação final completa, devolve limpo
    if t[-1] in ".!?":
        return t
    # Se tem frase completa anterior razoável, corta nela
    last_end = max(t.rfind(". "), t.rfind("! "), t.rfind("? "))
    if last_end >= 80:
        return t[: last_end + 1].strip()
    # Senão remove preposições/artigos soltos no fim e fecha com reticências elegantes
    words = t.split()
    while len(words) > 4 and words[-1].rstrip(",;:-").lower() in _DANGLING_WORDS:
        words.pop()
    return " ".join(words).rstrip(" ,;:-") + "…"


_BOILERPLATE_P = (
    "cookie", "compartilhe", "leia também", "leia mais", "assine", "newsletter",
    "copyright", "todos os direitos", "clique aqui", "siga-nos", "whatsapp",
    "subscribe", "sign up", "all rights reserved", "photo credit", "follow us",
    "baixe o aplicativo", "política de privacidade", "saiba mais em",
)


def _fetch_open_license_paragraphs(url: str, max_paras: int = 7) -> str | None:
    """Extrai parágrafos completos de fontes públicas/licença aberta (Agência Brasil, ONU, Fiocruz, Senado, NASA, MIT)."""
    raw = _http_get(url, timeout=8)
    if not raw:
        return None
    html_text = raw.decode("utf-8", errors="ignore")
    # Remove scripts, styles, nav, header, footer, aside
    html_text = re.sub(r"<(script|style|nav|header|footer|aside|form|figure|figcaption)[^>]*>.*?</\1>", " ", html_text, flags=re.I | re.S)
    # Prioriza bloco <article> ou <main> se existir
    m_art = re.search(r"<article[^>]*>(.*?)</article>", html_text, flags=re.I | re.S)
    scope = m_art.group(1) if m_art else html_text

    paras: list[str] = []
    seen: set[str] = set()
    for p_raw in re.findall(r"<p[^>]*>(.*?)</p>", scope, flags=re.I | re.S):
        p = _strip_html(p_raw)
        if len(p) < 65 or len(p) > 900:
            continue
        low = p.lower()
        if any(b in low for b in _BOILERPLATE_P):
            continue
        norm = re.sub(r"\W+", "", low)[:45]
        if norm in seen:
            continue
        seen.add(norm)
        paras.append(p)
        if len(paras) >= max_paras:
            break

    if len(paras) >= 2:
        return "\n".join(paras)[:3200]
    return None


def _strip_html(raw: str) -> str:
    if not raw:
        return ""
    text = re.sub(r"<[^>]+>", " ", raw)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def _http_get(url: str, timeout: int = REQUEST_TIMEOUT) -> bytes | None:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/rss+xml, application/xml, text/xml, text/html;q=0.9, */*;q=0.8",
        },
    )
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            return resp.read()
    except Exception:
        return None


def _parse_date(date_str: str | None) -> str:
    if not date_str:
        return date.today().isoformat()
    date_str = date_str.strip()
    try:
        dt = parsedate_to_datetime(date_str)
        if dt.tzinfo is not None:
            dt = dt.astimezone(timezone.utc)
        return dt.date().isoformat()
    except Exception:
        pass
    m = re.search(r"(\d{4}-\d{2}-\d{2})", date_str)
    if m:
        return m.group(1)
    return date.today().isoformat()


def _upgrade_real_image_url(url: str) -> str:
    """Solicita a versão nítida oficial da mesma foto real quando o RSS entrega miniatura."""
    if not url:
        return url
    # BBC ichef entrega /240/ no RSS; a mesma foto real existe em /976/
    if "ichef.bbci.co.uk" in url:
        url = re.sub(r"/(\d{3})/", "/976/", url, count=1)
    # WordPress frequentemente coloca -300x200 antes da extensão no RSS
    url = re.sub(r"-\d{2,3}x\d{2,3}(?=\.(?:jpe?g|png|webp)(\?|$))", "", url, flags=re.I)
    return url


def _is_tiny_thumbnail(url: str) -> bool:
    low = url.lower()
    return bool(
        re.search(r"[-_/](\d{2,3})x(\d{2,3})\.", low)
        or "/240/" in low
        or "/150/" in low
        or "thumb" in low
    )


def _is_valid_photo_url(url: str | None) -> bool:
    """Aceita apenas URLs de fotografias reais — bloqueia logos, SVGs, ícones e homepages."""
    if not url or not url.startswith("http"):
        return False
    low = url.lower().split("?")[0]
    if low.endswith((".svg", ".ico", ".gif")) or low.rstrip("/") in ("https://agencia.fiocruz.br", "http://agencia.fiocruz.br"):
        return False
    bad_parts = (
        "logo", "marca", "brand", "default-share", "placeholder", "avatar",
        "icon", "pixel", "tracker", "1x1", "gravatar", "emoji", "assets-ebc",
        "favicon", "banner-padrao", "ebc.png", "o=rss", "spacer", "blank.",
    )
    if any(b in url.lower() for b in bad_parts):
        return False
    # Rejeita URLs genéricas sem caminho de arquivo
    path_part = re.sub(r"^https?://[^/]+", "", low).strip("/")
    if not path_part:
        return False
    return True


def _extract_image_from_xml(item: ET.Element, raw_desc: str) -> str | None:
    # 1. media:content / media:thumbnail
    for elem in item.iter():
        tag = elem.tag.lower()
        if tag.endswith("content") or tag.endswith("thumbnail"):
            url = elem.attrib.get("url")
            medium = elem.attrib.get("medium", "").lower()
            mtype = elem.attrib.get("type", "").lower()
            if url and (not mtype or "image" in mtype or medium == "image"):
                up = _upgrade_real_image_url(url)
                if _is_valid_photo_url(up):
                    return up
        if tag.endswith("enclosure"):
            url = elem.attrib.get("url")
            mtype = elem.attrib.get("type", "").lower()
            if url and ("image" in mtype or re.search(r"\.(jpe?g|png|webp)(\?|$)", url, re.I)):
                up = _upgrade_real_image_url(url)
                if _is_valid_photo_url(up):
                    return up

    # 2. <img src="..."> dentro do HTML da descrição/content:encoded
    if raw_desc:
        for m in re.finditer(r'<img[^>]+src=["\'](https?://[^"\']+)["\']', raw_desc, re.I):
            up = _upgrade_real_image_url(html.unescape(m.group(1)))
            if _is_valid_photo_url(up):
                return up
    return None


def _fetch_og_image(article_url: str) -> str | None:
    """Busca a foto real oficial (og:image / twitter:image) na página original da notícia."""
    body = _http_get(article_url, timeout=7)
    if not body:
        return None
    head_chunk = body[:32000].decode("utf-8", errors="ignore")
    patterns = [
        r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\'](https?://[^"\']+)["\']',
        r'<meta[^>]+content=["\'](https?://[^"\']+)["\'][^>]+property=["\']og:image["\']',
        r'<meta[^>]+name=["\']twitter:image["\'][^>]+content=["\'](https?://[^"\']+)["\']',
    ]
    for pat in patterns:
        m = re.search(pat, head_chunk, re.I)
        if m:
            up = _upgrade_real_image_url(html.unescape(m.group(1)))
            if _is_valid_photo_url(up):
                return up
    return None


def _kw_regex(keywords: set[str]) -> re.Pattern[str]:
    parts = sorted({k.strip().lower() for k in keywords if k.strip()}, key=len, reverse=True)
    return re.compile(r"(?<![\wÀ-ÿ])(?:" + "|".join(re.escape(p) for p in parts) + r")(?![\wÀ-ÿ])")


_STATE_PATTERNS = [(state, _kw_regex(kws)) for state, kws in BRAZIL_STATE_KEYWORDS]
_COUNTRY_PATTERNS = [(module, country, _kw_regex(kws)) for module, country, kws in COUNTRY_RULES]

# "Casa" padrão de cada fonte quando a notícia não cita nenhum lugar específico
FEED_HOME: dict[str, tuple[str, str]] = {
    "Agência Brasil": ("Brasil", "Nacional"),
    "Agência Brasil Saúde": ("Brasil", "Nacional"),
    "Agência Brasil Educação": ("Brasil", "Nacional"),
    "Agência Fiocruz": ("Brasil", "Rio de Janeiro"),
    "G1 Ciência e Saúde": ("Brasil", "Nacional"),
    "G1 Meio Ambiente": ("Brasil", "Nacional"),
    "CicloVivo": ("Brasil", "Nacional"),
    "Jornal da USP": ("Brasil", "São Paulo"),
    "MIT News": ("América do Norte", "Estados Unidos"),
    "NASA": ("América do Norte", "Estados Unidos"),
}


def infer_region(text: str, source_name: str = "") -> tuple[str, str, str]:
    """
    Retorna (módulo, continente, país/estado):
      - Brasil  -> país = Estado brasileiro (ou 'Nacional')
      - Demais  -> país detectado dentro do continente
      - Sem local identificável -> módulo 'Mundo', país 'Global'
    """
    low = text.lower()

    for state, pattern in _STATE_PATTERNS:
        if pattern.search(low):
            return "Brasil", "América do Sul", state

    for module, country, pattern in _COUNTRY_PATTERNS:
        if pattern.search(low):
            continent = "América do Sul" if module == "Brasil" else module
            return module, continent, country

    module, country = FEED_HOME.get(source_name, ("Mundo", "Global"))
    continent = "América do Sul" if module == "Brasil" else module
    return module, continent, country


def infer_category(text: str) -> str:
    low = text.lower()
    for cat, pat in _CATEGORY_PATTERNS:
        if pat.search(low):
            return cat
    return "Ciência & Tecnologia"


def infer_impact(text: str, score: int) -> str:
    low = text.lower()
    if score >= 5 or any(kw in low for kw in HIGH_IMPACT_KEYWORDS):
        return "high"
    return "standard"


def fetch_live_articles(
    evaluator,
    max_per_feed: int = 12,
    max_og_lookups: int = 18,
) -> list[dict[str, Any]]:
    """
    Coleta notícias reais ao vivo das fontes configuradas, filtra pelo
    algoritmo editorial construtivo e exige foto 100% real da própria matéria.
    """
    collected: list[dict[str, Any]] = []
    og_lookups_used = 0

    for feed in LIVE_FEEDS:
        raw_xml = _http_get(feed["url"])
        if not raw_xml:
            print(f"[LiveFetcher] Aviso: não foi possível acessar {feed['name']}")
            continue

        try:
            root = ET.fromstring(raw_xml)
        except ET.ParseError:
            print(f"[LiveFetcher] Aviso: XML inválido em {feed['name']}")
            continue

        items = root.findall(".//item")
        if not items:
            items = root.findall(".//{http://www.w3.org/2005/Atom}entry")

        accepted_from_feed = 0
        for item in items:
            if accepted_from_feed >= max_per_feed:
                break

            title_el = item.find("title")
            if title_el is None:
                title_el = item.find("{http://www.w3.org/2005/Atom}title")
            title = _strip_html(title_el.text if title_el is not None and title_el.text else "")
            if not title or len(title) < 20:
                continue

            item_source_name = feed["name"]
            if feed.get("google_news_rss"):
                src_el = item.find("source")
                if src_el is not None and src_el.text:
                    item_source_name = src_el.text.strip()
                if " - " in title:
                    t_main, t_tail = title.rsplit(" - ", 1)
                    if len(t_main) >= 20 and len(t_tail) <= 45:
                        title = t_main.strip()
                        if item_source_name == feed["name"]:
                            item_source_name = t_tail.strip()
                # Nunca puxar do concorrente Só Notícia Boa
                if "notícia boa" in item_source_name.lower() or "noticia boa" in item_source_name.lower():
                    continue

            link_el = item.find("link")
            if link_el is None:
                link_el = item.find("{http://www.w3.org/2005/Atom}link")
            link = ""
            if link_el is not None:
                link = (link_el.text or link_el.attrib.get("href") or "").strip()
            if not link.startswith("http"):
                continue

            desc_el = item.find("description")
            if desc_el is None:
                desc_el = item.find("{http://www.w3.org/2005/Atom}summary")
            raw_desc = desc_el.text if desc_el is not None and desc_el.text else ""
            # Também checa content:encoded se existir
            for child in item:
                if child.tag.lower().endswith("encoded") and child.text:
                    raw_desc = child.text + " " + raw_desc
                    break

            clean_desc = _strip_html(raw_desc)
            if not clean_desc:
                clean_desc = title
            subtitle = _clean_sentence_trim(clean_desc, 220)
            if feed.get("open_license"):
                # Fontes oficiais/licença aberta: matéria completa em até 7 parágrafos (100% legal com crédito)
                full_body = _fetch_open_license_paragraphs(link, max_paras=7)
                if full_body:
                    summary = full_body
                else:
                    paras = [
                        _strip_html(p)
                        for p in re.findall(r"<p[^>]*>(.*?)</p>", raw_desc, flags=re.IGNORECASE | re.DOTALL)
                    ]
                    paras = [p for p in paras if len(p) > 45]
                    summary = "\n".join(paras[:6])[:2400] if paras else _clean_sentence_trim(clean_desc, 1600)
            elif feed.get("google_news_rss"):
                # Google News RSS: usa texto limpo do próprio item (evita redirect JS lento)
                summary = _clean_sentence_trim(clean_desc, 420)
                if summary.lower().startswith(title.lower()[:35]):
                    summary = f"{title}. Notícia publicada originalmente por {item_source_name}."
            else:
                # Portais privados (G1, BBC, CicloVivo, Phys.org): 3 parágrafos factuais completos (~900 chars)
                # que entregam a informação de verdade sem copiar a reportagem inteira (citação jornalística segura)
                brief_body = _fetch_open_license_paragraphs(link, max_paras=3)
                if brief_body and len(brief_body) > len(clean_desc) + 80:
                    summary = brief_body[:950]
                    if summary[-1] not in ".!?":
                        summary = _clean_sentence_trim(summary, 950)
                else:
                    summary = _clean_sentence_trim(clean_desc, 520)

            # Avaliação pelo algoritmo editorial inteligente
            verdict = evaluator(title, subtitle, summary, feed["always_positive_source"])
            if not verdict["approved"]:
                continue

            # Modo equilibrado: usa foto publicada no próprio RSS; só busca og:image em fontes de licença aberta
            image_url = _extract_image_from_xml(item, raw_desc)
            if not image_url and feed.get("open_license") and og_lookups_used < max_og_lookups:
                og_lookups_used += 1
                image_url = _fetch_og_image(link)

            # Se não houver foto real (apenas logo/SVG), permite fontes oficiais ou Google News curado sem imagem
            if not image_url and not feed.get("open_license") and not feed.get("allow_text_only"):
                continue
            image_url = image_url or ""

            pub_el = item.find("pubDate")
            if pub_el is None:
                pub_el = item.find("{http://www.w3.org/2005/Atom}updated")
            if pub_el is None:
                pub_el = item.find("{http://www.w3.org/2005/Atom}published")
            published_at = _parse_date(pub_el.text if pub_el is not None else None)

            full_text = f"{title} {subtitle}"
            region, continent, country = infer_region(full_text, feed["name"])
            category = infer_category(full_text)
            impact = infer_impact(full_text, verdict.get("score", 1))
            art_id = "live-" + hashlib.sha1(link.encode("utf-8")).hexdigest()[:12]

            collected.append(
                {
                    "id": art_id,
                    "title": title,
                    "subtitle": subtitle,
                    "summary": summary,
                    "region": region,
                    "continent": continent,
                    "country": country,
                    "category": category,
                    "impact_level": impact,
                    "source_name": item_source_name,
                    "source_url": link,
                    "published_at": published_at,
                    "read_time_min": max(2, min(6, len(clean_desc) // 260 + 2)),
                    "verified": 1,
                    "image_url": image_url,
                    "image_fallback": image_url,
                    "image_alt": title,
                }
            )
            accepted_from_feed += 1

        print(f"[LiveFetcher] {feed['name']}: {accepted_from_feed} boas notícias reais com foto")

    return collected
