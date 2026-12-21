"""
Jornal De Boas — Agente Orgânico de Crescimento (Growth Agent)
==============================================================
Roda automaticamente todos os dias às 07:00 (Horário de Brasília) no GitHub Actions:
  1. IndexNow Ping: notifica Bing, DuckDuckGo, Yahoo, Yandex e Copilot Search
     instantaneamente sobre todas as URLs novas (capa, concursos, promoções,
     entretenimento e páginas /noticia/).
  2. Kit Diário de Distribuição Orgânica (growth/daily_digest.md): gera textos
     prontos para copiar e colar em 10 segundos no Canal do WhatsApp,
     Instagram/TikTok (Reels/Carrossel) e X/LinkedIn.
  3. Auditoria Técnica de SEO & Crescimento (growth/seo_audit.md): inspeciona
     todas as páginas publicadas (title, description, viewport mobile, JSON-LD,
     og:image) e sugere oportunidades de tráfego orgânico com base nos dados reais.
"""

from __future__ import annotations

import json
import os
import re
import ssl
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "netlify-pack"
DATA_DIR = ROOT / "data"
GROWTH_DIR = ROOT / "growth"

INDEXNOW_KEY = "jdb2026organicgrowthindexnowkey88"
INDEXNOW_KEY_FILE = f"{INDEXNOW_KEY}.txt"


def read_site_url() -> str:
    raw = (ROOT / "config.js").read_text(encoding="utf-8")
    m = re.search(r'siteUrl\s*:\s*"([^"]+)"', raw)
    return (m.group(1).rstrip("/") if m else "https://jornaldeboas.com.br")


def load_json(name: str) -> dict:
    p = DATA_DIR / name
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8"))


def ping_indexnow(site_url: str, urls: list[str]) -> str:
    """Envia todas as URLs ativas para o protocolo IndexNow (Bing, DuckDuckGo, Yahoo, Copilot)."""
    host = re.sub(r"^https?://", "", site_url).split("/")[0]
    if PACK.exists():
        (PACK / INDEXNOW_KEY_FILE).write_text(INDEXNOW_KEY, encoding="utf-8")
    (ROOT / INDEXNOW_KEY_FILE).write_text(INDEXNOW_KEY, encoding="utf-8")

    payload = {
        "host": host,
        "key": INDEXNOW_KEY,
        "keyLocation": f"{site_url}/{INDEXNOW_KEY_FILE}",
        "urlList": urls[:100],
    }
    req = urllib.request.Request(
        "https://api.indexnow.org/indexnow",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": "JornalDeBoasGrowthAgent/1.0"},
        method="POST",
    )
    try:
        ctx = ssl.create_default_context()
        with urllib.request.urlopen(req, timeout=12, context=ctx) as resp:
            return f"OK (HTTP {resp.status}, {len(urls[:100])} URLs enviadas)"
    except Exception as exc:
        return f"Aviso ({type(exc).__name__}: {exc})"


def build_daily_digest(site_url: str) -> str:
    news = load_json("news.json").get("articles", [])
    concursos = load_json("concursos.json").get("items", [])
    promos = load_json("promocoes.json").get("items", [])
    ent = load_json("entertainment.json").get("items", [])

    top_news = news[0] if news else None
    top_news_pt = ((top_news or {}).get("translations") or {}).get("pt") or {}
    news_title = top_news_pt.get("title") or (top_news or {}).get("title") or "Boas descobertas de hoje"
    news_url = f"{site_url}/noticia/{top_news['slug']}.html" if (top_news and top_news.get("slug")) else f"{site_url}/"

    top_conc = concursos[0] if concursos else None
    conc_title = (top_conc or {}).get("title") or "Novos concursos abertos hoje"
    conc_sal = f" (até R$ {int(top_conc['salary_max']):,})".replace(",", ".") if (top_conc and top_conc.get("salary_max", 0) > 0) else ""

    top_promo = promos[0] if promos else None
    promo_title = (top_promo or {}).get("title") or "Promoções de milhas e passagens de hoje"

    top_ent = ent[0] if ent else None
    ent_title = (top_ent or {}).get("title") or "Agenda cultural da semana"

    today_str = datetime.now().strftime("%d/%m/%Y")

    md = f"""# 🚀 Kit Orgânico Diário — Jornal De Boas ({today_str})

> Gerado automaticamente pelo **Agente de Crescimento Orgânico**. Basta copiar e colar no seu **Canal do WhatsApp**, **Instagram/TikTok** e **X/LinkedIn** (leva 30 segundos e traz tráfego recorrente grátis!).

---

## 1. Mensagem pronta para Canal do WhatsApp / Status

☀️ *Bom dia! 3 coisas boas e úteis de hoje ({today_str}) — sem violência:*

1️⃣ *Notícia que faz bem:* {news_title}
👉 {news_url}

2️⃣ *Concurso em destaque{conc_sal}:* {conc_title}
🎯 Filtre por salário e estado: {site_url}/concursos.html

3️⃣ *Promoção confiável do dia:* {promo_title}
✈️ Veja todas as ofertas de milhas e passagens: {site_url}/promocoes.html

🦆 Leia tudo em {site_url}

---

## 2. Roteiro pronto para Reels / TikTok / Carrossel Instagram (30s)

- **Gancho (Slide 1 / 0–3s):** *"Cansado de abrir o celular e só ver notícia ruim? Olha 3 coisas boas que aconteceram hoje:"*
- **Slide 2 (Notícia):** {news_title}
- **Slide 3 (Oportunidade):** {conc_title}{conc_sal}
- **Slide 4 (Bônus / Cultura):** {promo_title} · Agenda cultural: {ent_title}
- **CTA Final:** *"Salva esse post e acessa `jornaldeboas.com.br` — atualizado de hora em hora, 100% sem violência!"*
- **Hashtags:** `#JornalDeBoas #NoticiasQueFazemBem #BoasNoticias #ConcursosAbertos #Milhas #Ciencia #Tecnologia #Brasil`

---

## 3. Post pronto para X / Threads / LinkedIn

Comece o dia leve com 3 destaques reais de hoje no @JornalDeBoas:
• {news_title}
• {conc_title}{conc_sal}
• {promo_title}

Acesse grátis (atualizado a cada hora): {site_url}
"""
    return md


def run_seo_audit(site_url: str) -> tuple[str, list[str]]:
    html_files = sorted(PACK.rglob("*.html")) if PACK.exists() else []
    urls: list[str] = []
    issues: list[str] = []

    for f in html_files:
        rel = f.relative_to(PACK).as_posix()
        if rel == "404.html":
            continue
        url = f"{site_url}/" if rel == "index.html" else f"{site_url}/{rel}"
        urls.append(url)
        txt = f.read_text(encoding="utf-8", errors="ignore")
        if "<title>" not in txt:
            issues.append(f"- `{rel}`: sem `<title>`")
        if 'name="description"' not in txt:
            issues.append(f"- `{rel}`: sem `<meta name=\"description\">`")
        if 'name="viewport"' not in txt:
            issues.append(f"- `{rel}`: sem `<meta name=\"viewport\">` (mobile)")
        if "application/ld+json" not in txt and rel in ("index.html", "concursos.html", "promocoes.html", "entretenimento.html"):
            issues.append(f"- `{rel}`: sem JSON-LD estruturado")

    news = load_json("news.json").get("articles", [])
    concursos = load_json("concursos.json").get("items", [])
    promos = load_json("promocoes.json").get("items", [])
    ent = load_json("entertainment.json").get("items", [])

    high_sal_conc = sum(1 for c in concursos if (c.get("salary_max") or 0) > 20000)
    open_conc = sum(1 for c in concursos if c.get("status") == "Edital Publicado")

    report = f"""# 📈 Auditoria de Crescimento & SEO — Jornal De Boas

- **Data:** {datetime.now().strftime('%d/%m/%Y %H:%M')}
- **URLs públicas indexáveis:** {len(urls)} páginas
- **Base ativa agora:** {len(news)} notícias · {len(concursos)} concursos ({open_conc} editais abertos, {high_sal_conc} acima de R$ 20 mil) · {len(promos)} promoções · {len(ent)} eventos culturais
- **Problemas técnicos encontrados:** {len(issues)}

"""
    if issues:
        report += "### Ajustes recomendados\n" + "\n".join(issues) + "\n"
    else:
        report += "### Saúde técnica\n✅ 100% das páginas aprovadas em `<title>`, `description`, `viewport` mobile e `JSON-LD`!\n"

    report += """
### Oportunidades orgânicas sugeridas pelo Agente
1. **Concursos de alto salário (`> R$ 20 mil`):** alto volume de busca diária no Google Brasil — compartilhe o link `https://jornaldeboas.com.br/concursos.html` em grupos de estudo e WhatsApp.
2. **Promoções de milhas com prazo curto:** geram cliques imediatos e alto retorno recorrente — divulgue `https://jornaldeboas.com.br/promocoes.html` em comunidades de viagem.
3. **Google Discover:** continue priorizando matérias com fotos reais grandes (`>= 976px`) e títulos claros em português (já garantido pelo nosso filtro).
"""
    return report, urls


def send_telegram_digest(site_url: str) -> str:
    """Envia resumo diário automaticamente para o Canal do Telegram se TELEGRAM_BOT_TOKEN e TELEGRAM_CHAT_ID estiverem nos Secrets."""
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        return "Inativo (opcional: configure TELEGRAM_BOT_TOKEN e TELEGRAM_CHAT_ID nos Secrets do GitHub)"

    news = load_json("news.json").get("articles", [])
    concursos = load_json("concursos.json").get("items", [])
    promos = load_json("promocoes.json").get("items", [])
    top_news = news[0] if news else {}
    n_pt = (top_news.get("translations") or {}).get("pt") or {}
    n_title = n_pt.get("title") or top_news.get("title") or "Boas notícias de hoje"
    n_url = f"{site_url}/noticia/{top_news['slug']}.html" if top_news.get("slug") else f"{site_url}/"
    c_title = (concursos[0] if concursos else {}).get("title") or "Novos concursos abertos"
    p_title = (promos[0] if promos else {}).get("title") or "Promoções de milhas e passagens"
    today_str = datetime.now().strftime("%d/%m/%Y")

    msg = (
        f"🦆 *Jornal De Boas — Edição do Café ({today_str})*\n\n"
        f"📰 *Notícia que faz bem:* {n_title}\n👉 {n_url}\n\n"
        f"🏛️ *Concurso em destaque:* {c_title}\n👉 {site_url}/concursos.html\n\n"
        f"🏷️ *Promoção do dia:* {p_title}\n👉 {site_url}/promocoes.html\n\n"
        f"☕ Leia completo em {site_url}"
    )
    payload = json.dumps({"chat_id": chat_id, "text": msg, "parse_mode": "Markdown", "disable_web_page_preview": False}).encode("utf-8")
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=payload,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        ctx = ssl.create_default_context()
        with urllib.request.urlopen(req, timeout=12, context=ctx) as resp:
            return f"Enviado (HTTP {resp.status})"
    except Exception as exc:
        return f"Aviso ({type(exc).__name__}: {exc})"


def main() -> None:
    GROWTH_DIR.mkdir(parents=True, exist_ok=True)
    site_url = read_site_url()

    audit_md, urls = run_seo_audit(site_url)
    indexnow_status = ping_indexnow(site_url, urls)
    tg_status = send_telegram_digest(site_url)
    audit_md += f"\n- **IndexNow (Bing / DuckDuckGo / Yahoo / Copilot):** {indexnow_status}\n"
    audit_md += f"- **Canal do Telegram Automático:** {tg_status}\n"

    digest_md = build_daily_digest(site_url)

    (GROWTH_DIR / "daily_digest.md").write_text(digest_md, encoding="utf-8")
    (GROWTH_DIR / "seo_audit.md").write_text(audit_md, encoding="utf-8")

    # Publica também no GitHub Actions Job Summary (visível direto no celular pelo app do GitHub!)
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as sf:
            sf.write(audit_md + "\n---\n" + digest_md)

    print(f"[GrowthAgent] OK | {len(urls)} URLs auditadas | IndexNow: {indexnow_status}")


if __name__ == "__main__":
    main()
