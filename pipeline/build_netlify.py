"""
Jornal De Boas — Construtor do pacote Netlify
=============================================
Gera o site completo pronto para produção, Google Search/Discover e AdSense:
  - Emblema jornalístico robusto (monograma editorial DB em SVG e PNG/4K)
  - Páginas individuais por notícia (/noticia/<slug>.html) com NewsArticle JSON-LD,
    og:image própria para WhatsApp, A-/A+, Ouvir notícia e compartilhar em 1 clique
  - Páginas institucionais: sobre, privacidade (LGPD + AdSense), termos, contato, 404
  - manifest.webmanifest, robots.txt, sitemap.xml (com todas as matérias), feed.xml, ads.txt
  - Empacota em jornal-de-boas-netlify.zip (padrão POSIX aceito pelo Netlify)

Uso:  python pipeline/build_netlify.py
"""

from __future__ import annotations

import html as html_lib
import json
import re
import shutil
import unicodedata
import zipfile
from datetime import date, datetime
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "netlify-pack"
ZIP_PATH = ROOT / "jornal-de-boas-netlify.zip"


# ----------------------------------------------------------------------------- helpers
def read_config() -> dict:
    raw = (ROOT / "config.js").read_text(encoding="utf-8")

    def grab(key: str, default: str = "") -> str:
        m = re.search(rf'{key}\s*:\s*"([^"]*)"', raw)
        return m.group(1).strip() if m else default

    return {
        "siteUrl": grab("siteUrl", "https://jornaldeboas.netlify.app").rstrip("/"),
        "contactEmail": grab("contactEmail", "contato@jornaldeboas.com.br"),
        "adsenseClient": grab("adsenseClient"),
        "whatsappChannelUrl": grab("whatsappChannelUrl"),
        "granAffiliateUrl": grab(
            "granAffiliateUrl",
            "https://afiliado.grancursosonline.com.br/?utm_source=mais&utm_medium=jornaldeboas&m_token=e2a7b22bc35dd665b7c370cab77acf4f",
        ),
    }


def slugify(text: str, suffix: str = "") -> str:
    norm = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    norm = re.sub(r"[^a-zA-Z0-9]+", "-", norm.lower()).strip("-")
    norm = re.sub(r"-{2,}", "-", norm)[:68].strip("-")
    short_id = re.sub(r"[^a-z0-9]", "", suffix.lower())[-6:]
    return f"{norm}-{short_id}" if short_id else (norm or "noticia")


def esc(text: str) -> str:
    return html_lib.escape(str(text or ""), quote=True)


# ----------------------------------------------------------------------------- pages
PAGE_CSS = """
:root{--bg:#f7faf9;--surface:#ffffff;--border:rgba(15,23,42,.09);--ink:#0f172a;--ink-2:#334155;--ink-3:#64748b;--accent:#059669;--accent-2:#0284c7;
--font-masthead:"Playfair Display",Georgia,serif;--font-serif:"Newsreader",Georgia,serif;--font-sans:"Plus Jakarta Sans",-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
[data-theme="dark"]{--bg:#0c1211;--surface:#131d1b;--border:rgba(232,224,206,.12);--ink:#f3efe4;--ink-2:#c2bcb0;--ink-3:#8c867b;--accent:#34d399;--accent-2:#38bdf8}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:var(--font-sans);background-color:var(--bg);color:var(--ink);line-height:1.72;text-rendering:optimizeLegibility;-webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale;transition:background .3s ease,color .3s ease}
.read-progress{position:fixed;top:0;left:0;height:3px;width:0;z-index:99;background:linear-gradient(90deg,var(--accent),var(--accent-2));transition:width .08s linear}
header{background:var(--surface);backdrop-filter:blur(18px);border-top:2px solid var(--ink);border-bottom:3px double var(--border);position:sticky;top:0;z-index:20}
.nav{max-width:1040px;margin:0 auto;padding:12px 24px;display:flex;align-items:center;justify-content:space-between;gap:12px}
.brand{display:inline-flex;align-items:center;gap:11px;font-family:var(--font-masthead);font-size:1.55rem;font-weight:900;letter-spacing:-.02em;color:var(--ink);text-decoration:none}
.brand img{width:36px;height:36px;border-radius:9px;display:block}
.back{font-size:.86rem;font-weight:600;color:var(--accent);text-decoration:none}
.back:hover{text-decoration:underline}
.theme-btn{width:34px;height:34px;border-radius:999px;border:1px solid var(--border);background:var(--bg);color:var(--ink);cursor:pointer;display:grid;place-items:center;font-size:.9rem}
.lang-pill{display:inline-flex;gap:2px;padding:3px;border-radius:999px;border:1px solid var(--border);background:var(--bg)}
.lang-btn{border:0;background:transparent;color:var(--ink-3);font:700 .72rem var(--font-sans);padding:4px 9px;border-radius:999px;cursor:pointer}
.lang-btn.active{background:var(--ink);color:var(--bg)}
main{max-width:960px;margin:36px auto 56px;padding:0 24px}
.card{background:var(--surface);border:1px solid var(--border);border-radius:22px;padding:clamp(24px,4vw,48px);box-shadow:0 12px 36px -18px rgba(14,31,27,.12)}
h1{font-family:var(--font-masthead);font-size:clamp(1.85rem,3.1vw,2.65rem);font-weight:800;line-height:1.15;letter-spacing:-.02em;margin-bottom:12px}
.updated{color:var(--ink-3);font-size:.85rem;margin-bottom:24px}
.lead{color:var(--ink-2);font-size:1.08rem;margin-bottom:24px;line-height:1.6}
h2{font-family:var(--font-masthead);font-size:1.45rem;font-weight:800;margin:28px 0 10px}
p,li{color:var(--ink-2);font-size:.98rem}
p{margin-bottom:14px}
ul{margin:6px 0 18px 22px}
li{margin-bottom:6px}
a{color:var(--accent)}
.box{margin-top:22px;padding:18px 22px;border-radius:14px;background:rgba(5,150,105,.07);border:1px solid rgba(5,150,105,.22)}
.btn{display:inline-flex;align-items:center;gap:8px;padding:12px 22px;border-radius:999px;background:linear-gradient(135deg,#059669,#0284c7);color:#fff;font-weight:700;font-size:.9rem;text-decoration:none;border:0;cursor:pointer}
.btn:hover{opacity:.94}
.kicker{font-size:.76rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--accent);margin-bottom:10px}
.article-hero{margin:20px 0 8px;border-radius:16px;overflow:hidden;background:#0d1c1d;max-height:520px;display:flex;justify-content:center}
.article-hero img{width:100%;height:auto;max-height:520px;object-fit:cover;display:block}
.photo-credit{font-size:.76rem;color:var(--ink-3);text-align:right;margin-bottom:22px}
.tools-bar{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;padding:12px 16px;margin:18px 0 24px;border-radius:14px;background:var(--bg);border:1px solid var(--border)}
.tool-group{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.tool-btn{display:inline-flex;align-items:center;gap:6px;padding:7px 13px;border-radius:999px;border:1px solid var(--border);background:var(--surface);color:var(--ink);font:600 .8rem var(--font-sans);cursor:pointer;text-decoration:none}
.tool-btn:hover{border-color:var(--accent);color:var(--accent)}
.tool-btn.wa{background:#16a34a;color:#fff;border-color:transparent}
.tool-btn.wa:hover{opacity:.92;color:#fff}
.article-body{font-family:var(--font-serif);font-size:var(--art-size,1.12rem);color:var(--ink);line-height:1.85;margin-bottom:26px}
.article-body p:first-of-type::first-letter{font-family:var(--font-masthead);font-size:3.2rem;font-weight:900;float:left;line-height:.85;padding-right:10px;padding-top:4px;color:var(--accent)}
.related{margin-top:42px}
.related h2{margin:0 0 18px}
.rel-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:18px}
.rel-card{position:relative;display:flex;flex-direction:column;border-radius:16px;overflow:hidden;background:var(--surface);border:1px solid var(--border);text-decoration:none;color:var(--ink);transition:transform .24s ease,border-color .24s ease,box-shadow .24s ease}
.rel-card::after{content:"";position:absolute;inset:0;background:linear-gradient(115deg,transparent 30%,rgba(255,255,255,.32) 50%,transparent 70%);transform:translateX(-125%);transition:transform .7s cubic-bezier(.22,1,.36,1);pointer-events:none}
.rel-card:hover{transform:translateY(-3px);border-color:var(--accent);box-shadow:0 16px 32px -18px rgba(5,150,105,.22)}
.rel-card:hover::after{transform:translateX(125%)}
.rel-card img{width:100%;aspect-ratio:16/10;object-fit:cover;display:block}
.rel-card div{padding:14px 16px}
.rel-card span{display:block;font-size:.72rem;font-weight:700;text-transform:uppercase;color:var(--accent);margin-bottom:6px}
.rel-card strong{font-family:var(--font-serif);font-size:1.05rem;line-height:1.25;display:block}
.contact-form{display:grid;gap:16px;margin-top:22px}
.field{display:flex;flex-direction:column;gap:6px}
.field label{font-size:.86rem;font-weight:700;color:var(--ink)}
.field input,.field select,.field textarea{width:100%;padding:12px 15px;border-radius:12px;border:1px solid var(--border);background:var(--bg);color:var(--ink);font:500 .95rem var(--font-sans);outline:none;transition:border-color .2s ease}
.field input:focus,.field select:focus,.field textarea:focus{border-color:var(--accent);background:#fff}
.field textarea{min-height:130px;resize:vertical}
.form-status{display:none;padding:14px 18px;border-radius:12px;font-size:.92rem;font-weight:600}
.form-status.ok{display:block;background:rgba(5,150,105,.12);color:#065f46;border:1px solid rgba(5,150,105,.3)}
.form-status.err{display:block;background:rgba(220,38,38,.1);color:#991b1b;border:1px solid rgba(220,38,38,.25)}
footer{max-width:960px;margin:0 auto;padding:0 24px 40px;color:var(--ink-3);font-size:.82rem;display:flex;flex-wrap:wrap;gap:8px 18px;justify-content:center}
footer a,footer button{color:var(--ink-3);font:inherit;background:none;border:0;cursor:pointer;text-decoration:underline}
@media(max-width:680px){
  html,body{overflow-x:clip;max-width:100%}
  .nav{padding:12px 14px;flex-wrap:wrap;gap:10px}
  .brand{font-size:1.25rem}
  main{margin:20px auto 40px;padding:0 14px}
  .card{padding:20px 18px;border-radius:16px}
  .tools-bar{padding:10px 12px}
  .conc-filters,.mod-filters{grid-template-columns:1fr!important;padding:14px}
  .conc-grid,.mod-grid,.promo-grid,.rel-grid{grid-template-columns:1fr!important}
  .nl-box{padding:20px 16px;border-radius:16px}
}
"""


def page(title: str, description: str, body: str, robots: str = "index, follow, max-image-preview:large, max-snippet:-1", extra_head: str = "") -> str:
    year = date.today().year
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(title)} — Jornal De Boas</title>
  <meta name="description" content="{esc(description)}" />
  <meta name="robots" content="{robots}" />
  <meta name="theme-color" content="#0d2822" />
  <link rel="icon" href="/favicon.svg" type="image/svg+xml" />
  <link rel="apple-touch-icon" href="/apple-touch-icon.png" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,500;6..72,600;6..72,700&family=Playfair+Display:wght@700;800;900&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
  {extra_head}
  <style>{PAGE_CSS}</style>
  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8710315114355854" crossorigin="anonymous"></script>
  <script src="/config.js"></script>
  <script src="/site.js" defer></script>
</head>
<body>
  <div class="read-progress" id="readProgress" aria-hidden="true"></div>
  <header><div class="nav"><a class="brand" href="/"><img src="/favicon.svg" alt="" />Jornal De Boas</a><div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap"><a class="back" href="/">Início</a><a class="back" href="/guias.html">Guias</a><a class="back" href="/concursos.html">Concursos</a><a class="back" href="/entretenimento.html">Entretenimento</a><a class="back" href="/promocoes.html">Promoções</a><a class="back" href="/ferramentas.html">Cálculos</a><button type="button" class="theme-btn" id="pageThemeBtn" aria-label="Alternar modo claro e noturno" title="Alternar tema">🌙</button></div></div></header>
  <main>
{body}
  </main>
  <script>
    (function(){{
      var tb = document.getElementById("pageThemeBtn");
      function applyT(t){{ document.documentElement.setAttribute("data-theme", t); localStorage.setItem("de-boas-theme-v2", t); if(tb) tb.textContent = t === "dark" ? "☀️" : "🌙"; }}
      applyT(localStorage.getItem("de-boas-theme-v2") || "light");
      if(tb) tb.onclick = function(){{ applyT(document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark"); }};
      var bar = document.getElementById("readProgress");
      if(bar) window.addEventListener("scroll", function(){{
        var h = document.documentElement.scrollHeight - window.innerHeight;
        bar.style.width = (h > 0 ? Math.min(100, (window.scrollY / h) * 100) : 0) + "%";
      }}, {{ passive: true }});
    }})();
  </script>
  <footer>
    <span>© {year} Jornal De Boas</span>
    <a href="/">Notícias que fazem bem</a>
    <a href="/guias.html">Guias Originais</a>
    <a href="/ferramentas.html">Central de Cálculos</a>
    <a href="/concursos.html">Radar de Concursos</a>
    <a href="/promocoes.html">Promoções &amp; Milhas</a>
    <a href="/entretenimento.html">Entretenimento</a>
    <a href="/sobre.html">Sobre</a>
    <a href="/privacidade.html">Privacidade</a>
    <a href="/termos.html">Termos de Uso</a>
    <a href="/contato.html">Contato</a>
    <button type="button" data-cookie-prefs>Preferências de cookies</button>
  </footer>
</body>
</html>
"""


def build_pages(cfg: dict) -> dict[str, str]:
    email = cfg["contactEmail"]
    today = date.today().strftime("%d/%m/%Y")
    mail = f'<a data-contact-email href="mailto:{email}">{email}</a>'

    sobre = page(
        "Sobre & Política Editorial",
        "Linha editorial independente, produção autoral, ferramentas financeiras, créditos e direitos autorais do Jornal De Boas.",
        f"""<article class="card">
    <h1>Sobre o Jornal De Boas</h1>
    <p class="lead">Um portal brasileiro independente dedicado a <strong>jornalismo construtivo</strong>, <strong>guias educativos 100% originais</strong> e <strong>ferramentas gratuitas de finanças e cidadania</strong> — com leitura leve, visual limpo e zero violência gratuita.</p>

    <h2>1. Produção editorial autoral e utilidade pública</h2>
    <p>Além da curadoria de avanços reais no Brasil e no mundo, a equipe do Jornal De Boas produz <a href="/guias.html">Guias Completos 100% originais</a> sobre finanças pessoais, financiamentos (SAC e Price), correção monetária, direitos trabalhistas (CLT), previdência (INSS/MEI), concursos públicos e milhas, integrados à nossa <a href="/ferramentas.html">Central de Cálculos &amp; Finanças</a> gratuita.</p>

    <h2>2. Linha editorial de notícias que fazem bem</h2>
    <p>Reconhecemos e valorizamos o papel indispensável do jornalismo investigativo tradicional. O Jornal De Boas atua como espaço <strong>complementar e apartidário</strong>: selecionamos avanços reais e verificáveis em ciência, medicina, inovação tecnológica, energia limpa, diplomacia, meio ambiente e políticas públicas com resultados concretos, sem sensacionalismo nem polarização partidária.</p>
    <ul>
      <li>Atualização contínua em canais públicos (RSS) de instituições científicas e agências reconhecidas (Agência Brasil/EBC, Fiocruz, Câmara, Senado, ONU News, NASA, MIT News, BBC News Brasil, entre outras).</li>
      <li>Janela de atualidade rigorosa: notícias regulares ficam em destaque por até 5 dias e grandes avanços de alto impacto por até 10 dias, sempre com as novidades de hoje no topo.</li>
      <li>Leitura acessível em português, inglês e espanhol — o texto original da fonte permanece sempre linkado.</li>
    </ul>

    <h2>3. Créditos e respeito integral aos direitos autorais (Lei nº 9.610/1998)</h2>
    <ul>
      <li><strong>Fontes públicas de licença aberta</strong> (como Agência Brasil/EBC, Fiocruz, Câmara, Senado, ONU News e NASA): reproduzidas com crédito explícito e link direto à publicação oficial, conforme suas licenças de acesso público.</li>
      <li><strong>Veículos privados:</strong> exibimos exclusivamente breve síntese factual informativa (Art. 46 da Lei nº 9.610/1998), sempre com identificação clara do veículo e botão direto para a reportagem completa no site original.</li>
      <li><strong>Guias e calculadoras:</strong> textos em <code>/guias/</code> e ferramentas em <code>/ferramentas.html</code>, <code>/emprestimos.html</code>, <code>/correcao-monetaria.html</code> e demais módulos são de autoria própria do Jornal De Boas.</li>
    </ul>

    <div class="box"><strong>Canal direto e remoção rápida:</strong> se você representa um veículo, fotógrafo, autor ou instituição e deseja ajustar um crédito ou solicitar a remoção de qualquer chamada ou imagem, escreva para {mail}. Atendemos em até 24 horas úteis.</div>
</article>""",
    )

    privacidade = page(
        "Política de Privacidade e Cookies",
        "Como o Jornal De Boas trata dados pessoais, cookies, Google Analytics, Google AdSense e APIs públicas, conforme a LGPD.",
        f"""<article class="card">
    <h1>Política de Privacidade e Cookies</h1>
    <p class="updated">Última atualização: {today}</p>
    <p>Esta política explica de forma clara como o <strong>Jornal De Boas</strong> (<code>jornaldeboas.com.br</code>) trata informações dos visitantes, em estrita conformidade com a Lei Geral de Proteção de Dados (Lei nº 13.709/2018 — LGPD).</p>

    <h2>1. Dados coletados e princípio da minimização</h2>
    <ul>
      <li><strong>Sem cadastro obrigatório:</strong> você lê notícias, consulta guias e usa todas as calculadoras gratuitamente sem informar nome, CPF, senha ou telefone.</li>
      <li><strong>Cálculos locais no navegador:</strong> valores digitados em nossas calculadoras (salário, empréstimos, rescisão, IMC, etc.) são processados localmente no seu próprio dispositivo e <strong>não</strong> são salvos em nenhum banco de dados nosso.</li>
      <li><strong>Preferências locais:</strong> idioma (PT/EN/ES), tema claro/noturno e sua escolha de cookies ficam salvos apenas no armazenamento local do seu navegador.</li>
      <li><strong>Hospedagem e registros técnicos:</strong> o portal é hospedado no <strong>GitHub Pages</strong>, que pode processar logs técnicos mínimos (como IP e agente de navegador) para segurança, proteção contra ataques e entrega HTTPS.</li>
      <li><strong>Formulários voluntários:</strong> caso você envie voluntariamente uma mensagem pela página de Contato ou assine um alerta por e-mail, os dados são encaminhados via <strong>FormSubmit</strong> exclusivamente para responder ou enviar o alerta solicitado.</li>
    </ul>

    <h2>2. Cookies e gerenciamento de consentimento</h2>
    <p>Ao acessar o portal, você escolhe livremente entre <strong>“Aceitar todos”</strong> ou <strong>“Apenas essenciais”</strong>, podendo alterar ou revogar sua escolha a qualquer momento pelo botão “Preferências de cookies” no rodapé.</p>
    <ul>
      <li><strong>Essenciais:</strong> mantêm suas preferências de tema, idioma e consentimento.</li>
      <li><strong>Estatísticas (Google Analytics 4 — Consent Mode v2):</strong> métricas agregadas de audiência para melhorar a experiência editorial, ativadas somente mediante seu consentimento.</li>
      <li><strong>Publicidade (Google AdSense):</strong> viabiliza a manutenção 100% gratuita do jornal. Sem consentimento para personalização, o Google pode exibir apenas anúncios não personalizados.</li>
    </ul>

    <h2>3. Publicidade de terceiros (Google AdSense)</h2>
    <p>O Jornal De Boas utiliza o Google AdSense. O Google e fornecedores parceiros podem usar cookies para exibir anúncios relevantes com base em visitas anteriores a este e a outros sites. Você pode gerenciar ou desativar anúncios personalizados em <a href="https://adssettings.google.com" target="_blank" rel="noopener">Configurações de anúncios do Google</a> e saber como o Google trata dados em <a href="https://policies.google.com/technologies/partner-sites" target="_blank" rel="noopener">policies.google.com/technologies/partner-sites</a>.</p>

    <h2>4. Consultas a APIs públicas e links externos</h2>
    <p>Para entregar dados ao vivo sem exigir cadastro, módulos específicos consultam diretamente APIs públicas oficiais e abertas pelo seu navegador: <strong>Banco Central do Brasil (SGS)</strong> para Selic/IPCA/IGP-M/CDI, <strong>AwesomeAPI</strong> para câmbio e <strong>Open-Meteo</strong> para previsão do tempo. Links externos (fontes de notícias, editais, parceiros e afiliados) levam a sites de terceiros com políticas próprias.</p>

    <h2>5. Seus direitos como titular (LGPD)</h2>
    <p>Você pode solicitar confirmação de tratamento, acesso, correção, eliminação ou revogação de consentimento a qualquer momento pelo e-mail {mail}.</p>
</article>""",
    )

    termos = page(
        "Termos de Uso e Isenção de Responsabilidade",
        "Condições de uso, direitos autorais, isenção de responsabilidade para calculadoras e transparência de afiliados do Jornal De Boas.",
        f"""<article class="card">
    <h1>Termos de Uso e Isenção de Responsabilidade</h1>
    <p class="updated">Última atualização: {today}</p>

    <h2>1. Sobre o portal</h2>
    <p>O <strong>Jornal De Boas</strong> é um portal digital gratuito e independente que reúne guias autorais, calculadoras interativas de utilidade pública e curadoria de notícias positivas verificadas.</p>

    <h2>2. Propriedade intelectual e conteúdo de terceiros</h2>
    <p>Os guias originais em <code>/guias/</code>, o design, o código das calculadoras e a identidade visual (incluindo o mascote Patinho De Boas) pertencem ao Jornal De Boas. Títulos, sínteses e imagens de notícias curadas pertencem aos seus respectivos veículos e instituições de origem, sempre devidamente creditados com link para a fonte original.</p>

    <h2>3. Calculadoras financeiras, trabalhistas, previdenciárias e de saúde</h2>
    <p>Todas as ferramentas da Central de Cálculos &amp; Finanças (empréstimos SAC e Price, cálculo de taxa de juros, atualização de valores/correção monetária, salário líquido, rescisão CLT/FGTS, INSS/MEI, milhas, combustível e IMC/hidratação) têm <strong>caráter estritamente educativo, simulatório e informativo</strong>:</p>
    <ul>
      <li>Os resultados são estimativas matemáticas e <strong>não substituem</strong> orientação individualizada de contador, advogado, consultor financeiro, instituição bancária ou médico/nutricionista.</li>
      <li>O Jornal De Boas <strong>não</strong> realiza oferta de crédito, empréstimos, investimentos nem intermediação financeira.</li>
      <li>Antes de assinar contratos, tomar decisões jurídicas, fiscais ou médicas, confirme sempre os valores oficiais junto ao órgão competente (Banco Central, Receita Federal, Meu INSS, banco ou profissional habilitado).</li>
    </ul>

    <h2>4. Concursos Públicos, Eventos, Promoções e Traduções</h2>
    <p>Prazos de inscrição, salários, bancas, datas de eventos, preços de passagens, regras de milhas, cupons e descontos podem ser alterados a qualquer momento pelas organizadoras ou anunciantes sem aviso prévio. Confirme sempre as regras diretamente no edital oficial ou no site do anunciante antes de qualquer pagamento. Traduções automáticas (EN/ES) são oferecidas como conveniência, prevalecendo sempre o texto original da fonte.</p>

    <h2>5. Publicidade, Links de Afiliado e Foro</h2>
    <p>Espaços publicitários são exibidos via Google AdSense. Em conformidade com o Código de Defesa do Consumidor (Art. 36), informamos com transparência que alguns links externos de parceiros (incluindo <strong>Gran Cursos Online, Amazon Associados e Mercado Livre</strong>) são links de afiliado e podem gerar comissão ao portal caso você realize uma compra qualificada, <strong>sem nenhum custo adicional para você</strong>.</p>
    <p>Dúvidas, sugestões ou solicitações de remoção: {mail}. Estes termos são regidos pelas leis da República Federativa do Brasil.</p>
</article>""",
    )

    contato = page(
        "Contato",
        "Fale com o Jornal De Boas: envie sugestões de notícias, parcerias, publicidade ou pedidos de remoção.",
        f"""<article class="card">
    <h1>Fale com a gente</h1>
    <p class="lead">Envie sua mensagem pelo formulário abaixo — respondemos em até 24 horas úteis.</p>

    <form class="contact-form" id="contatoForm" method="POST">
      <input type="hidden" name="_subject" value="Contato Jornal De Boas" />
      <input type="hidden" name="_template" value="table" />
      <input type="text" name="_honey" style="display:none" />

      <div class="field">
        <label for="c-name">Seu nome</label>
        <input id="c-name" name="name" type="text" required placeholder="Como podemos te chamar?" />
      </div>

      <div class="field">
        <label for="c-email">Seu e-mail</label>
        <input id="c-email" name="email" type="email" required placeholder="voce@exemplo.com" />
      </div>

      <div class="field">
        <label for="c-topic">Assunto</label>
        <select id="c-topic" name="assunto" required>
          <option value="Sugestão de notícia">Sugestão de notícia que faz bem</option>
          <option value="Parceria ou Publicidade">Parceria ou Publicidade</option>
          <option value="Direitos autorais / Remoção">Direitos autorais / Ajuste de crédito</option>
          <option value="Privacidade (LGPD)">Privacidade (LGPD)</option>
          <option value="Outro">Outro assunto</option>
        </select>
      </div>

      <div class="field">
        <label for="c-msg">Mensagem</label>
        <textarea id="c-msg" name="message" required placeholder="Escreva sua mensagem (se for sugestão de notícia, inclua o link da fonte)..."></textarea>
      </div>

      <div>
        <button class="btn" type="submit" id="c-submit">Enviar mensagem</button>
      </div>
      <div class="form-status" id="formStatus" role="status" aria-live="polite"></div>
    </form>

    <p style="margin-top:24px;font-size:.86rem;color:var(--ink-3)">Se preferir, também pode escrever diretamente para {mail}.</p>
</article>
<script>
  (function(){{
    var form = document.getElementById("contatoForm");
    var status = document.getElementById("formStatus");
    var btn = document.getElementById("c-submit");
    form.addEventListener("submit", function(e){{
      e.preventDefault();
      btn.disabled = true;
      btn.textContent = "Enviando...";
      var fd = new FormData(form);
      fetch("https://formsubmit.co/ajax/{email}", {{
        method: "POST",
        headers: {{ "Accept": "application/json" }},
        body: fd
      }}).then(function(res){{
        if (!res.ok) throw new Error("HTTP " + res.status);
        status.className = "form-status ok";
        status.textContent = "✓ Mensagem enviada com sucesso! Obrigado por falar com o Jornal De Boas.";
        form.reset();
      }}).catch(function(){{
        status.className = "form-status err";
        status.innerHTML = 'Não foi possível enviar pelo formulário agora. Por favor, escreva diretamente para <a href="mailto:{email}">{email}</a>.';
      }}).finally(function(){{
        btn.disabled = false;
        btn.textContent = "Enviar mensagem";
      }});
    }});
  }})();
</script>""",
    )

    erro = page(
        "Página não encontrada",
        "A página que você procurou não existe no Jornal De Boas.",
        """<article class="card">
    <h1>Essa página tirou o dia de folga</h1>
    <p class="lead">O endereço que você acessou não existe ou foi alterado. Mas tem muita notícia que faz bem esperando por você na capa.</p>
    <a class="btn" href="/">Ir para a capa</a>
</article>""",
        robots="noindex, follow",
    )

    return {
        "sobre.html": sobre,
        "privacidade.html": privacidade,
        "termos.html": termos,
        "contato.html": contato,
        "404.html": erro,
    }


def build_entertainment_page(cfg: dict, ent_data: dict) -> str:
    """Página /entretenimento.html — Shows, Orquestras, Teatro, Cultura por Estado + Newsletter."""
    base = cfg["siteUrl"]
    email = cfg["contactEmail"]
    seed_json = json.dumps(ent_data, ensure_ascii=False)
    schema = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Entretenimento, Shows, Orquestras e Teatro pelo Brasil — Jornal De Boas",
        "url": f"{base}/entretenimento.html",
        "description": "Agenda atualizada a cada hora com shows, orquestras, teatro, exposições e cultura em todo o Brasil, filtrável por estado.",
    }
    extra_head = f"""
  <meta name="keywords" content="entretenimento Brasil, shows hoje, shows perto de mim, orquestras Brasil, musica classica, música clássica, teatro, espetaculos, espetáculos, exposições, exposicoes, programacao cultural, programação cultural, agenda cultural por estado, eventos culturais, Jornal De Boas" />
  <meta property="og:title" content="Entretenimento & Agenda Cultural por Estado — Jornal De Boas" />
  <meta property="og:description" content="Shows, orquestras, teatro, exposições e cultura pelo Brasil inteiro, filtrados por estado." />
  <meta property="og:image" content="{base}/og-image.jpg" />
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
  <style>
    main{{max-width:1320px!important}}
    .mod-hero{{margin-bottom:24px}}
    .mod-filters{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;padding:18px;border-radius:18px;background:var(--surface);border:1px solid var(--border);margin-bottom:24px}}
    .mod-filters select,.mod-filters input{{width:100%;padding:10px 14px;border-radius:12px;border:1px solid var(--border);background:var(--bg);color:var(--ink);font:600 .88rem var(--font-sans);outline:none}}
    .mod-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,320px),1fr));gap:20px}}
    .m-card{{display:flex;flex-direction:column;border-radius:18px;overflow:hidden;background:var(--surface);border:1px solid var(--border);text-decoration:none;color:var(--ink);box-shadow:0 8px 24px -14px rgba(14,31,27,.12);transition:transform .22s ease,border-color .22s ease}}
    .m-card:hover{{transform:translateY(-4px);border-color:var(--accent)}}
    .m-card img{{width:100%;aspect-ratio:16/10;max-height:195px;object-fit:cover;display:block;background:#0d1c1d}}
    .m-body{{padding:18px 20px;display:flex;flex-direction:column;flex:1;gap:8px}}
    .m-badges{{display:flex;flex-wrap:wrap;gap:6px}}
    .m-tag{{font-size:.7rem;font-weight:700;padding:3px 9px;border-radius:999px;background:rgba(5,150,105,.1);color:var(--accent);text-transform:uppercase;letter-spacing:.04em}}
    .m-tag.st{{background:rgba(2,132,199,.1);color:#0284c7}}
    .m-title{{font-family:var(--font-serif);font-size:1.18rem;font-weight:600;line-height:1.25}}
    .m-sub{{font-size:.88rem;color:var(--ink-2);line-height:1.5}}
    .m-foot{{margin-top:auto;padding-top:10px;border-top:1px solid var(--border);display:flex;justify-content:space-between;font-size:.76rem;color:var(--ink-3)}}
    .nl-box{{margin-top:42px;padding:28px;border-radius:22px;background:linear-gradient(125deg,rgba(5,150,105,.09),rgba(2,132,199,.08));border:1px solid rgba(5,150,105,.25)}}
    .nl-row{{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}}
    .nl-row input{{flex:1 1 240px;padding:12px 16px;border-radius:999px;border:1px solid var(--border);background:#fff;font:500 .92rem var(--font-sans)}}
  </style>"""

    body = f"""
  <section class="card mod-hero">
    <div class="kicker">● Agenda Cultural Atualizada a Cada Hora</div>
    <h1>Entretenimento pelo Brasil</h1>
    <p class="lead">Shows, orquestras, teatro, exposições, museus e festivais culturais em todo o país — filtre pelo seu estado e descubra o que há de bom para curtir.</p>
  </section>

  <section class="mod-filters" aria-label="Filtros de entretenimento">
    <select id="entState" aria-label="Filtrar por estado"><option value="ALL">Todos os estados</option></select>
    <select id="entCat" aria-label="Filtrar por tipo">
      <option value="ALL">Todas as categorias</option>
      <option value="Shows & Música">Shows &amp; Música</option>
      <option value="Orquestra & Clássica">Orquestra &amp; Clássica</option>
      <option value="Teatro & Dança">Teatro &amp; Dança</option>
      <option value="Exposições & Museus">Exposições &amp; Museus</option>
      <option value="Cultura & Festivais">Cultura &amp; Festivais</option>
    </select>
    <input id="entSearch" type="search" placeholder="Buscar show, orquestra, teatro, museu..." aria-label="Buscar entretenimento" />
  </section>

  <div id="entCount" style="font-size:.86rem;color:var(--ink-3);margin-bottom:16px;font-weight:600"></div>
  <section class="mod-grid" id="entGrid"></section>

  <div class="ad-slot" data-slot="middle" aria-hidden="true"></div>

  <section class="nl-box" aria-label="Newsletter cultural personalizada">
    <h2 style="margin-top:0">Receba alertas culturais do seu estado</h2>
    <p style="margin-bottom:6px">Cadastre seu e-mail para receber uma newsletter automática com os filtros que você selecionou acima (estado e categoria).</p>
    <div id="entFilterPreview" style="font-size:.82rem;font-weight:700;color:var(--accent)"></div>
    <form class="nl-row" id="entNlForm">
      <input type="email" name="email" required placeholder="seuemail@exemplo.com" aria-label="Seu e-mail" />
      <button class="btn" type="submit" id="entNlBtn">Quero receber alertas</button>
    </form>
    <div class="form-status" id="entNlStatus" style="margin-top:12px"></div>
  </section>

  <script id="ent-seed" type="application/json">{seed_json}</script>
  <script>
    (function(){{
      var items = [];
      var stSel = document.getElementById("entState");
      var catSel = document.getElementById("entCat");
      var qInp = document.getElementById("entSearch");
      var grid = document.getElementById("entGrid");
      var countEl = document.getElementById("entCount");
      var preview = document.getElementById("entFilterPreview");

      function load(data){{
        items = (data && data.items) || [];
        var states = Array.from(new Set(items.map(function(i){{ return i.state || "Nacional"; }}))).sort();
        stSel.innerHTML = '<option value="ALL">Todos os estados (' + items.length + ')</option>' +
          states.map(function(s){{ return '<option value="' + s + '">' + s + '</option>'; }}).join("");
        render();
      }}

      function render(){{
        var st = stSel.value, cat = catSel.value, q = qInp.value.trim().toLowerCase();
        var list = items.filter(function(i){{
          if (st !== "ALL" && i.state !== st) return false;
          if (cat !== "ALL" && i.category !== cat) return false;
          if (q && (i.title + " " + i.subtitle + " " + i.state + " " + i.category).toLowerCase().indexOf(q) === -1) return false;
          return true;
        }});
        countEl.textContent = list.length + (list.length === 1 ? " evento / pauta cultural encontrada" : " eventos / pautas culturais encontradas");
        preview.textContent = "Filtro salvo na newsletter: Estado = " + (st === "ALL" ? "Todos" : st) + " · Categoria = " + (cat === "ALL" ? "Todas" : cat);
        if (!list.length) {{
          grid.innerHTML = '<div class="card" style="grid-column:1/-1;text-align:center">Nenhum evento encontrado para este filtro agora.</div>';
          return;
        }}
        grid.innerHTML = list.map(function(i){{
          var img = i.image_url ? '<img src="' + i.image_url + '" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()" />' : '';
          return '<a class="m-card" href="' + i.source_url + '" target="_blank" rel="noopener noreferrer">' + img +
            '<div class="m-body"><div class="m-badges"><span class="m-tag">' + i.category + '</span><span class="m-tag st">' + i.state + '</span></div>' +
            '<div class="m-title">' + i.title + '</div><div class="m-sub">' + i.subtitle + '</div>' +
            '<div class="m-foot"><strong>' + i.source_name + '</strong><span>Ver detalhes ↗</span></div></div></a>';
        }}).join("");
      }}

      stSel.onchange = render; catSel.onchange = render; qInp.oninput = render;

      fetch("./data/entertainment.json", {{ cache: "no-store" }}).then(function(r){{ return r.ok ? r.json() : null; }}).then(function(d){{
        if (d && d.items && d.items.length) load(d);
        else load(JSON.parse(document.getElementById("ent-seed").textContent));
      }}).catch(function(){{
        load(JSON.parse(document.getElementById("ent-seed").textContent));
      }});

      document.getElementById("entNlForm").addEventListener("submit", function(e){{
        e.preventDefault();
        var btn = document.getElementById("entNlBtn"), stEl = document.getElementById("entNlStatus");
        btn.disabled = true; btn.textContent = "Cadastrando...";
        var fd = new FormData(e.target);
        fd.append("_subject", "Newsletter Entretenimento — Jornal De Boas");
        fd.append("modulo", "Entretenimento");
        fd.append("filtro_estado", stSel.value);
        fd.append("filtro_categoria", catSel.value);
        fetch("https://formsubmit.co/ajax/{email}", {{ method: "POST", headers: {{ "Accept": "application/json" }}, body: fd }})
          .then(function(r){{ if(!r.ok) throw new Error(); stEl.className="form-status ok"; stEl.textContent="✓ Cadastro recebido! Você receberá alertas de entretenimento com o seu filtro."; e.target.reset(); }})
          .catch(function(){{ stEl.className="form-status err"; stEl.textContent="Não foi possível cadastrar agora. Tente novamente em instantes."; }})
          .finally(function(){{ btn.disabled=false; btn.textContent="Quero receber alertas"; }});
      }});
    }})();
  </script>"""

    return page(
        "Entretenimento, Shows, Orquestras e Teatro",
        "Agenda cultural atualizada a cada hora com shows, orquestras, teatro e exposições em todo o Brasil, filtrável por estado.",
        body,
        extra_head=extra_head,
    )


def build_concursos_page(cfg: dict, conc_data: dict) -> str:
    """Página /concursos.html — Radar de Concursos Abertos, Autorizados e Previstos com filtros avançados + SEO."""
    base = cfg["siteUrl"]
    email = cfg["contactEmail"]
    seed_json = json.dumps(conc_data, ensure_ascii=False)
    schema = [
        {
            "@context": "https://schema.org",
            "@type": "CollectionPage",
            "name": "Concursos Abertos, Autorizados e Próximos Concursos — Jornal De Boas",
            "url": f"{base}/concursos.html",
            "description": "Radar de concursos públicos atualizado a cada hora: filtre por salário (até 10 mil, 10 a 15 mil, 15 a 20 mil, acima de 20 mil e acima de 30 mil), estado ou nacional, edital publicado, autorizado e banca definida.",
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": "Onde ver concursos abertos e autorizados com filtro por salário?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "No Radar de Concursos do Jornal De Boas você filtra concursos abertos, autorizados e previstos por faixa salarial (até R$ 10 mil, R$ 10 a 15 mil, R$ 15 a 20 mil, acima de R$ 20 mil e acima de R$ 30 mil), estado ou abrangência nacional e banca definida."
                    },
                },
                {
                    "@type": "Question",
                    "name": "Com que frequência os concursos públicos são atualizados?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Nossa base em SQLite + DuckDB busca automaticamente novos editais publicados, concursos autorizados e bancas definidas a cada hora."
                    },
                },
            ],
        },
    ]
    extra_head = f"""
  <meta name="keywords" content="radar de concursos, concursos abertos, concursos abertos hoje, concursos abertos 2026, concursos previstos 2027, concursos 2027, concursos autorizados, próximos concursos, proximos concursos, editais abertos, edital publicado, concursos federais, concursos estaduais, concursos nivel medio, concursos nível médio, concursos nivel superior, concursos nível superior, banca Cebraspe, banca FGV, banca FCC, banca Vunesp, concursos Gran Cursos, concursos Estratégia Concursos, concursos salario acima de 10 mil, concursos salario acima de 20 mil, concursos salario acima de 30 mil, carreiras juridicas, carreira fiscal, carreira policial, diplomacia comercio exterior CACD MDIC IPEA, Jornal De Boas" />
  <meta property="og:title" content="Concursos Abertos, Autorizados e Próximos Concursos — Jornal De Boas" />
  <meta property="og:description" content="Filtre concursos públicos por salário (até 10k, 10–15k, 15–20k, +20k, +30k), estado/nacional, edital publicado, autorizado e banca definida." />
  <meta property="og:image" content="{base}/og-image.jpg" />
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
  <style>
    main{{max-width:1380px!important}}
    .mod-hero{{margin-bottom:22px;padding:clamp(22px,3vw,32px)!important}}
    .hero-top{{display:flex;align-items:flex-end;justify-content:space-between;gap:20px;flex-wrap:wrap}}
    .hero-stats{{display:flex;gap:10px;flex-wrap:wrap}}
    .h-stat{{padding:10px 16px;border-radius:14px;background:var(--bg);border:1px solid var(--border);min-width:118px}}
    .h-stat strong{{display:block;font-family:var(--font-masthead);font-size:1.35rem;line-height:1.1;color:var(--ink)}}
    .h-stat span{{font-size:.72rem;font-weight:700;text-transform:uppercase;letter-spacing:.05em;color:var(--ink-3)}}
    .gran-strip{{margin-top:18px;padding:12px 16px;border-radius:14px;background:linear-gradient(120deg,rgba(5,150,105,.07),rgba(2,132,199,.06));border:1px solid rgba(5,150,105,.22);display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}}
    .conc-layout{{display:grid;grid-template-columns:292px minmax(0,1fr);gap:24px;align-items:start}}
    .filter-sidebar{{position:sticky;top:76px;max-height:calc(100vh - 94px);overflow-y:auto;overscroll-behavior:contain;scrollbar-width:thin;scrollbar-color:rgba(5,150,105,.5) transparent;background:var(--surface);border:1px solid var(--border);border-radius:18px;padding:0 16px 18px;box-shadow:0 10px 28px -18px rgba(14,31,27,.12)}}
    .filter-sidebar::-webkit-scrollbar{{width:7px}}
    .filter-sidebar::-webkit-scrollbar-track{{background:transparent;margin:10px 0}}
    .filter-sidebar::-webkit-scrollbar-thumb{{background:rgba(5,150,105,.42);border-radius:999px}}
    .filter-sidebar::-webkit-scrollbar-thumb:hover{{background:rgba(5,150,105,.72)}}
    .fs-head{{position:sticky;top:0;z-index:3;background:var(--surface);display:flex;align-items:center;justify-content:space-between;gap:8px;padding:15px 0 11px;margin-bottom:12px;border-bottom:1px solid var(--border)}}
    .fs-head h2{{font-family:var(--font-sans);font-size:.92rem;font-weight:800;margin:0;letter-spacing:.01em;color:var(--ink);display:flex;align-items:center;gap:6px}}
    .fs-badge{{display:none;padding:2px 7px;border-radius:999px;background:var(--accent);color:#fff;font-size:.7rem;font-weight:800}}
    .fs-badge.show{{display:inline-flex}}
    .fs-clear{{border:0;background:transparent;color:var(--accent);font:700 .76rem var(--font-sans);cursor:pointer;padding:4px 8px;border-radius:8px;display:none}}
    .fs-clear.show{{display:inline-flex}}
    .fs-clear:hover{{background:rgba(5,150,105,.1)}}
    .fs-group{{padding:10px 0;border-bottom:1px solid var(--border)}}
    .fs-group:first-of-type{{padding-top:0}}
    .fs-group:last-of-type{{border-bottom:0;padding-bottom:0}}
    .fs-title{{display:block;font-size:.7rem;font-weight:800;text-transform:uppercase;letter-spacing:.07em;color:var(--ink-3);margin-bottom:7px}}
    .fs-input,.fs-select{{width:100%;padding:8px 11px;border-radius:10px;border:1px solid var(--border);background:var(--bg);color:var(--ink);font:600 .82rem var(--font-sans);outline:none;transition:border-color .18s ease}}
    .fs-input:focus,.fs-select:focus{{border-color:var(--accent)}}
    .fs-list{{display:flex;flex-direction:column;gap:3px}}
    .fs-check{{display:flex;align-items:center;gap:9px;padding:5px 8px;border-radius:9px;border:1px solid transparent;font:500 .82rem var(--font-sans);color:var(--ink-2);cursor:pointer;user-select:none;transition:all .15s ease}}
    .fs-check:hover{{background:var(--bg);color:var(--ink)}}
    .fs-check input{{width:16px;height:16px;margin:0;accent-color:var(--accent);flex-shrink:0;cursor:pointer}}
    .fs-check:has(input:checked){{background:rgba(5,150,105,.10);border-color:rgba(5,150,105,.32);color:var(--ink);font-weight:700}}
    .fs-check span{{flex:1;line-height:1.25}}
    .fs-mobile-apply{{display:none;position:sticky;bottom:0;margin-top:12px;padding:10px 0 2px;background:var(--surface);border-top:1px solid var(--border)}}
    .fs-mobile-apply button{{width:100%;justify-content:center}}
    .fs-mobile-toggle{{display:none;width:100%;margin-bottom:14px;padding:12px 16px;border-radius:14px;border:1px solid var(--border);background:var(--surface);color:var(--ink);font:700 .88rem var(--font-sans);align-items:center;justify-content:space-between;cursor:pointer}}
    .conc-main{{min-width:0}}
    .conc-toolbar{{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding:12px 16px;border-radius:14px;background:var(--surface);border:1px solid var(--border);margin-bottom:14px}}
    .conc-count{{font-size:.88rem;font-weight:700;color:var(--ink)}}
    .conc-sort{{display:flex;align-items:center;gap:8px;font-size:.8rem;color:var(--ink-3);font-weight:600}}
    .conc-sort select{{padding:6px 10px;border-radius:9px;border:1px solid var(--border);background:var(--bg);color:var(--ink);font:600 .8rem var(--font-sans);outline:none}}
    .active-chips{{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:14px}}
    .active-chips:empty{{display:none}}
    .a-chip{{display:inline-flex;align-items:center;gap:6px;padding:4px 10px;border-radius:999px;background:rgba(5,150,105,.12);border:1px solid rgba(5,150,105,.28);color:var(--ink);font:600 .76rem var(--font-sans)}}
    .a-chip button{{border:0;background:none;color:var(--ink-2);font-weight:800;cursor:pointer;line-height:1;padding:0 2px}}
    .conc-grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}}
    .c-card{{display:flex;flex-direction:column;gap:11px;padding:18px 20px;border-radius:16px;background:var(--surface);border:1px solid var(--border);text-decoration:none;color:var(--ink);box-shadow:0 6px 20px -14px rgba(14,31,27,.10);transition:transform .2s ease,border-color .2s ease,box-shadow .2s ease}}
    .c-card:hover{{transform:translateY(-3px);border-color:var(--accent);box-shadow:0 14px 28px -18px rgba(5,150,105,.25)}}
    .c-top{{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}}
    .c-status{{display:inline-flex;align-items:center;gap:6px;font-size:.71rem;font-weight:800;padding:4px 10px;border-radius:999px;text-transform:uppercase;letter-spacing:.04em}}
    .c-status.pub{{background:rgba(5,150,105,.13);color:#047857}}
    .c-status.aut{{background:rgba(217,119,6,.13);color:#b45309}}
    .c-status.prev{{background:rgba(100,116,139,.13);color:#475569}}
    .c-sal{{font-size:.82rem;font-weight:800;color:#047857;background:rgba(16,185,129,.10);border:1px solid rgba(16,185,129,.22);padding:4px 10px;border-radius:9px}}
    [data-theme="dark"] .c-status.pub,[data-theme="dark"] .c-sal{{color:#34d399}}
    [data-theme="dark"] .c-status.aut{{color:#fbbf24}}
    [data-theme="dark"] .c-status.prev{{color:#cbd5e1}}
    .c-title{{font-family:var(--font-serif);font-size:1.15rem;font-weight:600;line-height:1.28;color:var(--ink)}}
    .c-sub{{font-size:.85rem;color:var(--ink-2);line-height:1.5;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}}
    .c-meta{{display:flex;flex-wrap:wrap;gap:6px 12px;padding:9px 11px;border-radius:10px;background:var(--bg);font-size:.76rem;color:var(--ink-2);font-weight:600}}
    .c-meta span{{display:inline-flex;align-items:center;gap:4px}}
    .c-foot{{margin-top:auto;padding-top:10px;border-top:1px solid var(--border);display:flex;justify-content:space-between;align-items:center;font-size:.76rem;color:var(--ink-3)}}
    .c-foot .c-cta{{color:var(--accent);font-weight:700}}
    .load-more-wrap{{text-align:center;margin-top:20px}}
    .nl-box{{margin-top:36px;padding:26px;border-radius:20px;background:linear-gradient(125deg,rgba(5,150,105,.09),rgba(2,132,199,.08));border:1px solid rgba(5,150,105,.25)}}
    .nl-row{{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}}
    .nl-row input{{flex:1 1 240px;padding:12px 16px;border-radius:999px;border:1px solid var(--border);background:var(--surface);color:var(--ink);font:500 .92rem var(--font-sans)}}
    @media(max-width:980px){{
      .conc-layout{{grid-template-columns:1fr}}
      .fs-mobile-toggle{{display:flex}}
      .filter-sidebar{{position:static;max-height:70vh;display:none;margin-bottom:14px}}
      .filter-sidebar.open{{display:block}}
      .fs-mobile-apply{{display:block}}
    }}
    @media(max-width:720px){{
      .conc-grid{{grid-template-columns:1fr}}
    }}
  </style>"""

    gran_url = cfg["granAffiliateUrl"]
    body = f"""
  <section class="card mod-hero">
    <div class="hero-top">
      <div style="max-width:680px">
        <div class="kicker">● Radar de Concursos Atualizado a Cada Hora</div>
        <h1>Concursos Abertos, Autorizados e Previstos</h1>
        <p class="lead" style="margin-bottom:0">Use os filtros organizados ao lado para combinar <strong>salário</strong>, <strong>situação</strong>, <strong>carreira</strong>, <strong>escolaridade</strong>, <strong>estado</strong> e <strong>banca</strong>.</p>
      </div>
      <div class="hero-stats" aria-label="Resumo da base de concursos">
        <div class="h-stat"><strong id="statTotal">—</strong><span>No radar</span></div>
        <div class="h-stat"><strong id="statPub">—</strong><span>Editais abertos</span></div>
        <div class="h-stat"><strong id="statHigh">—</strong><span>Salário +20k</span></div>
      </div>
    </div>
    <div class="gran-strip">
      <div style="font-size:.88rem;color:var(--ink)"><strong>🎓 Preparação completa (PDF + Videoaulas):</strong> cursos atualizados para os editais abaixo na loja parceira <strong>Gran Cursos Online</strong>.</div>
      <a class="btn" style="padding:9px 18px;font-size:.84rem" href="{esc(gran_url)}" target="_blank" rel="noopener sponsored">Ver Cursos no Gran ↗</a>
    </div>
  </section>

  <button type="button" class="fs-mobile-toggle" id="fsMobileToggle" aria-expanded="false">
    <span>🎛️ Filtrar concursos (salário, carreira, banca, estado)</span>
    <span id="fsMobileBadge" style="color:var(--accent)">Abrir ▾</span>
  </button>

  <div class="conc-layout">
    <aside class="filter-sidebar" id="filterSidebar" aria-label="Painel estruturado de filtros de concursos">
      <div class="fs-head">
        <h2>🎛️ Filtros <span class="fs-badge" id="fsActiveCount">0</span></h2>
        <button type="button" class="fs-clear" id="fsClearBtn">Limpar tudo</button>
      </div>

      <div class="fs-group">
        <label class="fs-title" for="cSearch">Buscar órgão ou cargo</label>
        <input id="cSearch" class="fs-input" type="search" placeholder="Ex.: Receita, PF, TJ, ANPD..." aria-label="Buscar concurso" />
      </div>

      <div class="fs-group">
        <label class="fs-title" for="cState">Estado ou Nacional</label>
        <select id="cState" class="fs-select" aria-label="Abrangência ou Estado"><option value="ALL">Nacional + Todos os estados</option></select>
      </div>

      <div class="fs-group">
        <span class="fs-title">Situação do edital</span>
        <div class="fs-list">
          <label class="fs-check"><input type="checkbox" name="status" value="Edital Publicado" /><span>Edital Publicado (Abertos)</span></label>
          <label class="fs-check"><input type="checkbox" name="status" value="Autorizado" /><span>Concurso Autorizado</span></label>
          <label class="fs-check"><input type="checkbox" name="status" value="Previsto" /><span>Próximos / Previstos</span></label>
        </div>
      </div>

      <div class="fs-group">
        <span class="fs-title">Faixa salarial</span>
        <div class="fs-list">
          <label class="fs-check"><input type="checkbox" name="salary" value="ate_10k" /><span>Até R$ 10 mil</span></label>
          <label class="fs-check"><input type="checkbox" name="salary" value="10k_15k" /><span>R$ 10 mil a R$ 15 mil</span></label>
          <label class="fs-check"><input type="checkbox" name="salary" value="15k_20k" /><span>R$ 15 mil a R$ 20 mil</span></label>
          <label class="fs-check"><input type="checkbox" name="salary" value="acima_20k" /><span>Acima de R$ 20 mil</span></label>
          <label class="fs-check"><input type="checkbox" name="salary" value="acima_30k" /><span>Acima de R$ 30 mil</span></label>
        </div>
      </div>

      <div class="fs-group">
        <span class="fs-title">Carreiras</span>
        <div class="fs-list">
          <label class="fs-check"><input type="checkbox" name="career" value="Carreiras Jurídicas" /><span>Carreiras Jurídicas</span></label>
          <label class="fs-check"><input type="checkbox" name="career" value="Carreira Fiscal & Controle" /><span>Fiscal &amp; Controle</span></label>
          <label class="fs-check"><input type="checkbox" name="career" value="Carreira Policial" /><span>Carreira Policial</span></label>
          <label class="fs-check"><input type="checkbox" name="career" value="Diplomacia, Comércio Ext. & Pesquisa" /><span>Diplomacia, Com. Ext. &amp; Pesquisa</span></label>
          <label class="fs-check"><input type="checkbox" name="career" value="Administrativa & Tribunais" /><span>Administrativa &amp; Tribunais</span></label>
          <label class="fs-check"><input type="checkbox" name="career" value="Saúde & Educação" /><span>Saúde &amp; Educação</span></label>
          <label class="fs-check"><input type="checkbox" name="career" value="Tecnologia & Engenharia" /><span>Tecnologia &amp; Engenharia</span></label>
        </div>
      </div>

      <div class="fs-group">
        <span class="fs-title">Escolaridade</span>
        <div class="fs-list">
          <label class="fs-check"><input type="checkbox" name="edu" value="Nível Médio" /><span>Nível Médio</span></label>
          <label class="fs-check"><input type="checkbox" name="edu" value="Nível Superior" /><span>Nível Superior</span></label>
          <label class="fs-check"><input type="checkbox" name="edu" value="Todas as Formações" /><span>Todas as Formações</span></label>
        </div>
      </div>

      <div class="fs-group">
        <label class="fs-title" for="cBanca">Banca organizadora</label>
        <select id="cBanca" class="fs-select" aria-label="Filtrar por banca" style="margin-bottom:8px"><option value="ALL">Todas as bancas</option></select>
        <label class="fs-check"><input type="checkbox" id="cOnlyBanca" /><span>Só com banca definida</span></label>
      </div>

      <div class="fs-mobile-apply">
        <button type="button" class="btn" id="fsMobileApplyBtn">Ver resultados</button>
      </div>
    </aside>

    <div class="conc-main">
      <div class="conc-toolbar">
        <div class="conc-count" id="concCount">Carregando concursos...</div>
        <div class="conc-sort">
          <label for="cSort">Ordenar:</label>
          <select id="cSort" aria-label="Ordenar concursos">
            <option value="recent">Mais recentes</option>
            <option value="salary">Maior salário</option>
          </select>
        </div>
      </div>
      <div class="active-chips" id="activeChips"></div>
      <section class="conc-grid" id="concGrid"></section>
      <div class="load-more-wrap" id="loadMoreWrap" style="display:none">
        <button type="button" class="btn" id="loadMoreBtn" style="background:var(--surface);color:var(--ink);border:1px solid var(--border)">Carregar mais concursos</button>
      </div>
    </div>
  </div>

  <div class="ad-slot" data-slot="middle" aria-hidden="true"></div>

  <section class="nl-box" aria-label="Newsletter personalizada de concursos">
    <h2 style="margin-top:0">Receba alertas de concursos com o SEU filtro</h2>
    <p style="margin-bottom:6px">Marque os filtros que você quer no painel acima (estado, salário, carreira, edital ou banca) e cadastre seu e-mail para ser avisado assim que saírem novos editais.</p>
    <div id="concFilterPreview" style="font-size:.82rem;font-weight:700;color:var(--accent)"></div>
    <form class="nl-row" id="concNlForm">
      <input type="email" name="email" required placeholder="seuemail@exemplo.com" aria-label="Seu e-mail" />
      <button class="btn" type="submit" id="concNlBtn">Ativar alerta de concursos</button>
    </form>
    <div class="form-status" id="concNlStatus" style="margin-top:12px"></div>
  </section>

  <section class="card" style="margin-top:26px">
    <h2 style="margin-top:0">📚 Essenciais mais vendidos para concurseiros</h2>
    <p style="font-size:.9rem;margin-bottom:14px">Equipamentos e livros mais procurados por quem estuda para concursos públicos (links oficiais Gran Cursos, Amazon e Mercado Livre):</p>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px">
      <a class="c-card" style="border-color:rgba(220,38,38,.35)" href="{esc(gran_url)}" target="_blank" rel="noopener sponsored"><strong>🎓 Gran Cursos Online (PDF + Videoaulas)</strong><span class="c-sub">Cursos completos e Assinatura Ilimitada para os principais editais do Brasil</span><span style="font-size:.76rem;color:#dc2626;font-weight:800">Acessar loja parceira Gran ↗</span></a>
      <a class="c-card" href="https://www.amazon.com.br/s?k=kindle+leitor+digital&tag=jornaldeboas-20" target="_blank" rel="noopener sponsored"><strong>📖 Kindle &amp; Leitura</strong><span class="c-sub">Leia PDFs, leis secas e apostilas sem cansar a vista</span><span style="font-size:.76rem;color:var(--accent);font-weight:700">Ver ofertas na Amazon ↗</span></a>
      <a class="c-card" href="https://www.amazon.com.br/s?k=fone+cancelamento+de+ruido+estudo&tag=jornaldeboas-20" target="_blank" rel="noopener sponsored"><strong>🎧 Fones com Cancelamento de Ruído</strong><span class="c-sub">Foco total em videoaulas e simulados</span><span style="font-size:.76rem;color:var(--accent);font-weight:700">Ver ofertas na Amazon ↗</span></a>
      <a class="c-card" href="https://www.amazon.com.br/s?k=livros+concursos+publicos+vade+mecum&tag=jornaldeboas-20" target="_blank" rel="noopener sponsored"><strong>⚖️ Vade Mecum &amp; Livros p/ Concursos</strong><span class="c-sub">Edições atualizadas 2026 com maior procura</span><span style="font-size:.76rem;color:var(--accent);font-weight:700">Ver ofertas na Amazon ↗</span></a>
      <a class="c-card" href="https://meli.la/2osJUGW" target="_blank" rel="noopener sponsored"><strong>💻 Destaque Mercado Livre</strong><span class="c-sub">Oferta em alta para sua rotina de estudos</span><span style="font-size:.76rem;color:var(--accent);font-weight:700">Ver no Mercado Livre ↗</span></a>
    </div>
    <p style="font-size:.74rem;color:var(--ink-3);margin:12px 0 0">Como parceiro Gran Cursos, associado Amazon e afiliado Mercado Livre, o Jornal De Boas pode receber comissão por compras qualificadas, sem custo extra para você.</p>
  </section>

  <section class="card" style="margin-top:26px">
    <h2 style="margin-top:0">🔎 Atalhos Rápidos do Radar de Concursos (por Salário, Banca, Nível, Carreira e Estado)</h2>
    <div style="display:flex;flex-wrap:wrap;gap:8px">
      <a class="tool-btn" href="/concursos/edital-publicado.html">Edital Publicado</a>
      <a class="tool-btn" href="/concursos/autorizados.html">Concursos Autorizados</a>
      <a class="tool-btn" href="/concursos/previstos-2027.html">Concursos Previstos 2027</a>
      <a class="tool-btn" href="/concursos/acima-30-mil.html">Salário acima de R$ 30 mil</a>
      <a class="tool-btn" href="/concursos/acima-20-mil.html">Salário acima de R$ 20 mil</a>
      <a class="tool-btn" href="/concursos/acima-10-mil.html">Salário acima de R$ 10 mil</a>
      <a class="tool-btn" href="/concursos/nivel-medio.html">Nível Médio</a>
      <a class="tool-btn" href="/concursos/nivel-superior.html">Nível Superior</a>
      <a class="tool-btn" href="/concursos/banca-cebraspe.html">Banca Cebraspe</a>
      <a class="tool-btn" href="/concursos/banca-fgv.html">Banca FGV</a>
      <a class="tool-btn" href="/concursos/banca-fcc.html">Banca FCC</a>
      <a class="tool-btn" href="/concursos/banca-vunesp.html">Banca Vunesp</a>
      <a class="tool-btn" href="/concursos/carreira-fiscal.html">Carreira Fiscal</a>
      <a class="tool-btn" href="/concursos/carreira-policial.html">Carreira Policial</a>
      <a class="tool-btn" href="/concursos/carreira-juridica.html">Carreira Jurídica</a>
      <a class="tool-btn" href="/concursos/comercio-exterior.html">Comércio Exterior &amp; Diplomacia</a>
      <a class="tool-btn" href="/concursos/nacional.html">Concursos Nacionais</a>
      <a class="tool-btn" href="/concursos/sp.html">Concursos SP</a>
      <a class="tool-btn" href="/concursos/rj.html">Concursos RJ</a>
      <a class="tool-btn" href="/concursos/df.html">Concursos DF</a>
      <a class="tool-btn" href="/concursos/mg.html">Concursos MG</a>
      <a class="tool-btn" href="/concursos/pr.html">Concursos PR</a>
      <a class="tool-btn" href="/concursos/rs.html">Concursos RS</a>
      <a class="tool-btn" href="/concursos/ba.html">Concursos BA</a>
    </div>
  </section>

  <section class="card" style="margin-top:28px">
    <h2 style="margin-top:0">Perguntas frequentes sobre o Radar de Concursos</h2>
    <p><strong>Quais concursos abertos têm salário acima de R$ 10 mil, R$ 20 mil ou R$ 30 mil?</strong><br />Use as caixas de <em>Faixa Salarial</em> no painel de filtros ao lado para combinar uma ou mais faixas e listar na hora todos os concursos com remuneração até R$ 10 mil, de R$ 10 mil a R$ 15 mil, de R$ 15 mil a R$ 20 mil, acima de R$ 20 mil e acima de R$ 30 mil.</p>
    <p><strong>Como ver só concursos autorizados ou com banca definida?</strong><br />Marque <em>Concurso Autorizado</em> ou <em>Edital Publicado</em> em Situação do Edital e marque a opção <em>Só com banca definida</em> (ou escolha diretamente Cebraspe, FGV, FCC, Vunesp e outras bancas).</p>
    <p><strong>Posso filtrar por carreiras jurídicas, fiscal, policial, diplomacia e escolaridade?</strong><br />Sim! Basta marcar ou desmarcar as caixas de <em>Carreiras</em> e <em>Escolaridade</em> no painel lateral e ordenar pelos mais recentes ou maiores salários.</p>
    <p><strong>De onde vêm os editais e notícias de concursos do Jornal De Boas?</strong><br />Nossa busca automática reúne e organiza em um só lugar, a cada hora, atualizações públicas de grandes referências para concurseiros — como <em>Gran Cursos</em>, <em>Estratégia Concursos</em> e <em>Concursos no Brasil</em> — além de editais das principais bancas do país (<em>Cebraspe, FGV, FCC, Vunesp, Cesgranrio, IBFC</em> e outras), sempre com link direto para a fonte original.</p>
  </section>

  <script id="conc-seed" type="application/json">{seed_json}</script>
  <script>
    (function(){{
      var items = [];
      var visibleLimit = 18;
      var stSel = document.getElementById("cState");
      var bancaSel = document.getElementById("cBanca");
      var onlyBanca = document.getElementById("cOnlyBanca");
      var qInp = document.getElementById("cSearch");
      var sortSel = document.getElementById("cSort");
      var grid = document.getElementById("concGrid");
      var countEl = document.getElementById("concCount");
      var chipsEl = document.getElementById("activeChips");
      var clearBtn = document.getElementById("fsClearBtn");
      var preview = document.getElementById("concFilterPreview");
      var loadMoreWrap = document.getElementById("loadMoreWrap");
      var loadMoreBtn = document.getElementById("loadMoreBtn");
      var sidebar = document.getElementById("filterSidebar");
      var mobileToggle = document.getElementById("fsMobileToggle");
      var mobileBadge = document.getElementById("fsMobileBadge");

      var SAL_LABELS = {{
        ate_10k: "Até R$ 10 mil",
        "10k_15k": "R$ 10k – 15k",
        "15k_20k": "R$ 15k – 20k",
        acima_20k: "Acima de R$ 20 mil",
        acima_30k: "Acima de R$ 30 mil"
      }};

      if (mobileToggle && sidebar) {{
        mobileToggle.addEventListener("click", function(){{
          var isOpen = sidebar.classList.toggle("open");
          mobileToggle.setAttribute("aria-expanded", String(isOpen));
          render();
        }});
      }}
      var mobileApplyBtn = document.getElementById("fsMobileApplyBtn");
      if (mobileApplyBtn && sidebar && mobileToggle) {{
        mobileApplyBtn.addEventListener("click", function(){{
          sidebar.classList.remove("open");
          mobileToggle.setAttribute("aria-expanded", "false");
          render();
          grid.scrollIntoView({{ behavior: "smooth", block: "start" }});
        }});
      }}

      function fmtBRL(v){{
        if (!v || v <= 0) return "";
        return "Até R$ " + Number(v).toLocaleString("pt-BR", {{ maximumFractionDigits: 0 }});
      }}

      function fmtDate(d){{
        if (!d) return "";
        var p = String(d).slice(0, 10).split("-");
        return p.length === 3 ? (p[2] + "/" + p[1]) : d;
      }}

      function matchesSalaryBand(item, band){{
        var s = Number(item.salary_max || 0);
        if (band === "ate_10k") return s > 0 && s <= 10000;
        if (band === "10k_15k") return s > 10000 && s <= 15000;
        if (band === "15k_20k") return s > 15000 && s <= 20000;
        if (band === "acima_20k") return s > 20000;
        if (band === "acima_30k") return s > 30000;
        return true;
      }}

      function getChecked(name){{
        return Array.from(document.querySelectorAll('input[name="' + name + '"]:checked')).map(function(el){{ return el.value; }});
      }}

      function clearAll(){{
        stSel.value = "ALL";
        bancaSel.value = "ALL";
        onlyBanca.checked = false;
        qInp.value = "";
        document.querySelectorAll('#filterSidebar input[type="checkbox"]').forEach(function(cb){{ cb.checked = false; }});
        visibleLimit = 18;
        render();
      }}
      clearBtn.addEventListener("click", clearAll);

      function load(data){{
        items = (data && data.items) || [];
        var pubCount = items.filter(function(i){{ return i.status === "Edital Publicado"; }}).length;
        var highCount = items.filter(function(i){{ return Number(i.salary_max || 0) > 20000; }}).length;
        document.getElementById("statTotal").textContent = items.length;
        document.getElementById("statPub").textContent = pubCount;
        document.getElementById("statHigh").textContent = highCount;

        var stateCounts = {{}};
        items.forEach(function(i){{
          var st = i.state || "Nacional";
          stateCounts[st] = (stateCounts[st] || 0) + 1;
        }});
        var states = Object.keys(stateCounts).sort(function(a,b){{
          if (a === "Nacional") return -1; if (b === "Nacional") return 1; return a.localeCompare(b, "pt-BR");
        }});
        stSel.innerHTML = '<option value="ALL">Nacional + Todos os estados (' + items.length + ')</option>' +
          states.map(function(s){{ return '<option value="' + s + '">' + s + ' (' + stateCounts[s] + ')</option>'; }}).join("");

        var bancas = Array.from(new Set(items.map(function(i){{ return i.banca_nome; }}).filter(Boolean))).sort();
        bancaSel.innerHTML = '<option value="ALL">Todas as bancas</option>' +
          bancas.map(function(b){{ return '<option value="' + b + '">' + b + '</option>'; }}).join("");
        render();
      }}

      function renderChips(st, statuses, salaries, careers, edus, banca, ob, q){{
        var chips = [];
        if (st !== "ALL") chips.push({{ label: "📍 " + st, clear: function(){{ stSel.value = "ALL"; }} }});
        statuses.forEach(function(v){{ chips.push({{ label: v, clear: function(){{ var el = document.querySelector('input[name="status"][value="' + v + '"]'); if(el) el.checked = false; }} }}); }});
        salaries.forEach(function(v){{ chips.push({{ label: "💰 " + (SAL_LABELS[v] || v), clear: function(){{ var el = document.querySelector('input[name="salary"][value="' + v + '"]'); if(el) el.checked = false; }} }}); }});
        careers.forEach(function(v){{ chips.push({{ label: v, clear: function(){{ var el = document.querySelector('input[name="career"][value="' + v + '"]'); if(el) el.checked = false; }} }}); }});
        edus.forEach(function(v){{ chips.push({{ label: v, clear: function(){{ var el = document.querySelector('input[name="edu"][value="' + v + '"]'); if(el) el.checked = false; }} }}); }});
        if (banca !== "ALL") chips.push({{ label: "Banca: " + banca, clear: function(){{ bancaSel.value = "ALL"; }} }});
        if (ob) chips.push({{ label: "Só banca definida", clear: function(){{ onlyBanca.checked = false; }} }});
        if (q) chips.push({{ label: 'Busca: "' + q + '"', clear: function(){{ qInp.value = ""; }} }});

        clearBtn.classList.toggle("show", chips.length > 0);
        var fsCountBadge = document.getElementById("fsActiveCount");
        if (fsCountBadge) {{
          fsCountBadge.textContent = chips.length;
          fsCountBadge.classList.toggle("show", chips.length > 0);
        }}
        if (mobileBadge && sidebar) {{
          var isOpen = sidebar.classList.contains("open");
          mobileBadge.textContent = isOpen ? "Fechar ▴" : (chips.length ? (chips.length + " ativos ▾") : "Abrir ▾");
        }}
        chipsEl.innerHTML = "";
        chips.forEach(function(ch){{
          var span = document.createElement("span");
          span.className = "a-chip";
          span.textContent = ch.label + " ";
          var btn = document.createElement("button");
          btn.type = "button";
          btn.setAttribute("aria-label", "Remover filtro " + ch.label);
          btn.textContent = "×";
          btn.onclick = function(){{ ch.clear(); visibleLimit = 18; render(); }};
          span.appendChild(btn);
          chipsEl.appendChild(span);
        }});
      }}

      function render(){{
        var st = stSel.value, banca = bancaSel.value, ob = onlyBanca.checked, q = qInp.value.trim().toLowerCase();
        var checkedStatuses = getChecked("status");
        var checkedSalaries = getChecked("salary");
        var checkedCareers = getChecked("career");
        var checkedEdus = getChecked("edu");

        renderChips(st, checkedStatuses, checkedSalaries, checkedCareers, checkedEdus, banca, ob, qInp.value.trim());

        var list = items.filter(function(i){{
          if (st !== "ALL" && i.state !== st) return false;
          if (checkedStatuses.length && checkedStatuses.indexOf(i.status) === -1) return false;
          if (checkedSalaries.length && !checkedSalaries.some(function(b){{ return matchesSalaryBand(i, b); }})) return false;
          if (banca !== "ALL" && i.banca_nome !== banca) return false;
          if (ob && !i.banca_definida) return false;
          if (checkedCareers.length && checkedCareers.indexOf(i.career_area) === -1) return false;
          if (checkedEdus.length) {{
            var edList = String(i.education_level || "").split(",");
            if (!checkedEdus.some(function(e){{ return edList.indexOf(e) !== -1; }})) return false;
          }}
          if (q && (i.title + " " + i.subtitle + " " + i.state + " " + i.banca_nome + " " + i.status + " " + (i.career_area||"")).toLowerCase().indexOf(q) === -1) return false;
          return true;
        }});

        if (sortSel.value === "salary") {{
          list.sort(function(a, b){{ return (Number(b.salary_max||0) - Number(a.salary_max||0)) || String(b.published_at||"").localeCompare(String(a.published_at||"")); }});
        }} else {{
          list.sort(function(a, b){{ return String(b.published_at||"").localeCompare(String(a.published_at||"")) || (Number(b.salary_max||0) - Number(a.salary_max||0)); }});
        }}

        countEl.textContent = list.length + (list.length === 1 ? " concurso encontrado" : " concursos encontrados");
        var applyBtn = document.getElementById("fsMobileApplyBtn");
        if (applyBtn) {{
          applyBtn.textContent = "Ver " + list.length + (list.length === 1 ? " concurso" : " concursos");
        }}
        var salDesc = checkedSalaries.length ? checkedSalaries.map(function(k){{ return SAL_LABELS[k] || k; }}).join(", ") : "Todas as faixas";
        preview.textContent = "Seu alerta: " + (st === "ALL" ? "Brasil todo" : st) + " · " + salDesc + " · " +
          (checkedStatuses.length ? checkedStatuses.join(", ") : "Qualquer situação") +
          (checkedCareers.length ? " · " + checkedCareers.join(", ") : "") +
          (checkedEdus.length ? " · " + checkedEdus.join(", ") : "") +
          (ob ? " · Só banca definida" : "");

        if (!list.length) {{
          grid.innerHTML = '<div class="card" style="grid-column:1/-1;text-align:center;padding:34px 20px"><p style="margin-bottom:14px">Nenhum concurso encontrado com essa combinação de filtros agora.</p><button type="button" class="btn" id="emptyResetBtn">Limpar filtros e ver todos</button></div>';
          var rb = document.getElementById("emptyResetBtn");
          if (rb) rb.onclick = clearAll;
          loadMoreWrap.style.display = "none";
          return;
        }}

        var shown = list.slice(0, visibleLimit);
        grid.innerHTML = shown.map(function(i){{
          var stCls = i.status === "Edital Publicado" ? "pub" : (i.status === "Autorizado" ? "aut" : "prev");
          var salHtml = i.salary_max > 0 ? '<span class="c-sal">' + fmtBRL(i.salary_max) + '</span>' : '';
          var metaParts = ['<span>📍 ' + (i.state || "Nacional") + '</span>'];
          if (i.banca_definida) metaParts.push('<span>📝 ' + (i.banca_nome || "Banca definida") + '</span>');
          if (i.career_area) metaParts.push('<span>🏛️ ' + i.career_area + '</span>');
          if (i.education_level) {{
            var edShort = String(i.education_level).replace("Todas as Formações", "Várias formações").split(",").slice(0, 2).join(" / ");
            metaParts.push('<span>🎓 ' + edShort + '</span>');
          }}
          var dateStr = fmtDate(i.published_at);
          return '<a class="c-card" href="' + i.source_url + '" target="_blank" rel="noopener noreferrer">' +
            '<div class="c-top"><span class="c-status ' + stCls + '">● ' + i.status + '</span>' + salHtml + '</div>' +
            '<div class="c-title">' + i.title + '</div>' +
            '<div class="c-sub">' + i.subtitle + '</div>' +
            '<div class="c-meta">' + metaParts.join("") + '</div>' +
            '<div class="c-foot"><span><strong>' + i.source_name + '</strong>' + (dateStr ? ' · ' + dateStr : '') + '</span><span class="c-cta">Ver edital ↗</span></div></a>';
        }}).join("");

        if (list.length > visibleLimit) {{
          loadMoreWrap.style.display = "block";
          loadMoreBtn.textContent = "Carregar mais concursos (" + (list.length - visibleLimit) + " restantes)";
        }} else {{
          loadMoreWrap.style.display = "none";
        }}
      }}

      loadMoreBtn.addEventListener("click", function(){{ visibleLimit += 18; render(); }});
      function onFilterChange(){{ visibleLimit = 18; render(); }}
      stSel.onchange = onFilterChange; bancaSel.onchange = onFilterChange; onlyBanca.onchange = onFilterChange;
      sortSel.onchange = render; qInp.oninput = onFilterChange;
      document.querySelectorAll('#filterSidebar input[type="checkbox"]').forEach(function(el){{ el.onchange = onFilterChange; }});

      fetch("./data/concursos.json", {{ cache: "no-store" }}).then(function(r){{ return r.ok ? r.json() : null; }}).then(function(d){{
        if (d && d.items && d.items.length) load(d);
        else load(JSON.parse(document.getElementById("conc-seed").textContent));
      }}).catch(function(){{
        load(JSON.parse(document.getElementById("conc-seed").textContent));
      }});

      document.getElementById("concNlForm").addEventListener("submit", function(e){{
        e.preventDefault();
        var btn = document.getElementById("concNlBtn"), stEl = document.getElementById("concNlStatus");
        btn.disabled = true; btn.textContent = "Ativando...";
        var fd = new FormData(e.target);
        fd.append("_subject", "Alerta Personalizado de Concursos — Jornal De Boas");
        fd.append("modulo", "Concursos Públicos");
        fd.append("filtro_estado", stSel.value);
        fd.append("filtro_salario", getChecked("salary").map(function(k){{ return SAL_LABELS[k] || k; }}).join(", ") || "Todas as faixas");
        fd.append("filtro_status", getChecked("status").join(", ") || "Todas");
        fd.append("filtro_banca", bancaSel.value);
        fd.append("so_banca_definida", onlyBanca.checked ? "Sim" : "Não");
        fd.append("filtro_carreiras", getChecked("career").join(", ") || "Todas");
        fd.append("filtro_formacao", getChecked("edu").join(", ") || "Todas");
        fetch("https://formsubmit.co/ajax/{email}", {{ method: "POST", headers: {{ "Accept": "application/json" }}, body: fd }})
          .then(function(r){{ if(!r.ok) throw new Error(); stEl.className="form-status ok"; stEl.textContent="✓ Alerta ativado! Salvamos seus filtros personalizados de concursos."; e.target.reset(); }})
          .catch(function(){{ stEl.className="form-status err"; stEl.textContent="Não foi possível ativar agora. Tente novamente em instantes."; }})
          .finally(function(){{ btn.disabled=false; btn.textContent="Ativar alerta de concursos"; }});
      }});
    }})();
  </script>"""

    return page(
        "Concursos Abertos, Autorizados e Próximos Concursos",
        "Radar de concursos públicos atualizado a cada hora: filtre por salário (até 10 mil, 10–15 mil, 15–20 mil, +20 mil, +30 mil), estado ou nacional, edital publicado, autorizado e banca definida.",
        body,
        extra_head=extra_head,
    )


def build_promocoes_page(cfg: dict, promo_data: dict) -> str:
    """Página /promocoes.html — Caçador de Promoções Confiáveis (Milhas, Passagens, Pacotes, Vouchers) + Newsletter."""
    base = cfg["siteUrl"]
    email = cfg["contactEmail"]
    seed_json = json.dumps(promo_data, ensure_ascii=False)
    schema = [
        {
            "@context": "https://schema.org",
            "@type": "CollectionPage",
            "name": "Promoções de Milhas, Passagens Aéreas, Pacotes e Descontos — Jornal De Boas",
            "url": f"{base}/promocoes.html",
            "description": "Caçador de promoções confiáveis atualizado a cada hora: transferência bonificada de milhas (Livelo, Esfera, Smiles, Latam Pass, Azul), passagens aéreas baratas, pacotes de viagem, cashback e vouchers.",
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": "Como receber alertas de promoções de milhas e passagens aéreas?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Na aba Promoções do Jornal De Boas você marca exatamente o que deseja acompanhar (Milhas & Pontos, Passagens Aéreas, Pacotes & Hotéis ou Cashback & Vouchers) e ativa sua newsletter personalizada gratuitamente."
                    },
                }
            ],
        },
    ]
    extra_head = f"""
  <meta name="keywords" content="promoções de milhas, promocoes de milhas, promocoes, promoções, transferência bonificada, transferencia bonificada, Livelo, Esfera, Smiles, Latam Pass, Azul, passagens aéreas em promoção, passagens aereas em promocao, passagens baratas, pacotes de viagem baratos, cupons, cashback, vouchers, caçador de promoções, cacador de promocoes, descontos hoje, Jornal De Boas" />
  <meta property="og:title" content="Caçador de Promoções Confiáveis: Milhas, Passagens e Descontos — Jornal De Boas" />
  <meta property="og:description" content="Promoções reais de milhas, passagens aéreas, pacotes de viagem, cashback e vouchers de fontes confiáveis, atualizadas a cada hora." />
  <meta property="og:image" content="{base}/og-image.jpg" />
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
  <style>
    main{{max-width:1360px!important}}
    .mod-hero{{margin-bottom:24px}}
    .promo-bar{{padding:18px 20px;border-radius:18px;background:var(--surface);border:1px solid var(--border);margin-bottom:18px;display:flex;flex-direction:column;gap:14px}}
    .promo-top-row{{display:flex;gap:12px;flex-wrap:wrap;align-items:center}}
    .promo-top-row input[type="search"]{{flex:1 1 260px;padding:10px 14px;border-radius:12px;border:1px solid var(--border);background:var(--bg);color:var(--ink);font:600 .88rem var(--font-sans);outline:none}}
    .check-group{{display:flex;flex-wrap:wrap;align-items:center;gap:8px}}
    .check-label{{font-size:.74rem;font-weight:800;text-transform:uppercase;letter-spacing:.06em;color:var(--ink-3);margin-right:4px}}
    .chk-chip{{display:inline-flex;align-items:center;gap:6px;padding:7px 13px;border-radius:999px;border:1px solid var(--border);background:var(--bg);font:600 .82rem var(--font-sans);color:var(--ink-2);cursor:pointer;user-select:none}}
    .chk-chip input{{width:15px;height:15px;accent-color:var(--accent)}}
    .chk-chip:has(input:checked){{background:rgba(5,150,105,.12);border-color:var(--accent);color:var(--ink)}}
    .promo-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,330px),1fr));gap:18px}}
    .p-card{{display:flex;flex-direction:column;border-radius:18px;overflow:hidden;background:var(--surface);border:1px solid var(--border);text-decoration:none;color:var(--ink);box-shadow:0 8px 24px -14px rgba(14,31,27,.10);transition:transform .22s ease,border-color .22s ease}}
    .p-card:hover{{transform:translateY(-4px);border-color:var(--accent)}}
    .p-card img{{width:100%;aspect-ratio:16/10;max-height:190px;object-fit:cover;display:block;background:#0d1c1d}}
    .p-body{{padding:18px 20px;display:flex;flex-direction:column;flex:1;gap:8px}}
    .p-badges{{display:flex;flex-wrap:wrap;gap:6px}}
    .p-tag{{font-size:.7rem;font-weight:700;padding:3px 10px;border-radius:999px;background:rgba(5,150,105,.12);color:#047857;text-transform:uppercase;letter-spacing:.03em}}
    .p-tag.hot{{background:rgba(217,119,6,.15);color:#b45309}}
    .p-title{{font-family:var(--font-serif);font-size:1.16rem;font-weight:600;line-height:1.26}}
    .p-sub{{font-size:.87rem;color:var(--ink-2);line-height:1.5}}
    .p-foot{{margin-top:auto;padding-top:10px;border-top:1px solid var(--border);display:flex;justify-content:space-between;font-size:.76rem;color:var(--ink-3)}}
    .nl-box{{margin-top:42px;padding:28px;border-radius:22px;background:linear-gradient(125deg,rgba(5,150,105,.09),rgba(217,119,6,.08));border:1px solid rgba(5,150,105,.25)}}
    .nl-row{{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}}
    .nl-row input{{flex:1 1 240px;padding:12px 16px;border-radius:999px;border:1px solid var(--border);background:#fff;font:500 .92rem var(--font-sans)}}
  </style>"""

    body = f"""
  <section class="card mod-hero">
    <div class="kicker">● Caçador de Promoções Confiáveis · Atualizado a Cada Hora</div>
    <h1>Promoções de Milhas, Passagens, Pacotes &amp; Descontos</h1>
    <p class="lead">Monitoramento automático em fontes confiáveis de <strong>troca bonificada de milhas (Livelo, Esfera, Smiles, Latam Pass, Azul)</strong>, <strong>passagens aéreas</strong>, <strong>pacotes de viagem</strong>, <strong>cashback e vouchers</strong> — apenas ofertas recentes dos últimos 7 dias.</p>
  </section>

  <section class="promo-bar" aria-label="Filtros de promoções">
    <div class="check-group">
      <span class="check-label">Marque o que deseja ver:</span>
      <label class="chk-chip"><input type="checkbox" name="pcat" value="Milhas & Pontos" /> Milhas &amp; Pontos</label>
      <label class="chk-chip"><input type="checkbox" name="pcat" value="Passagens Aéreas" /> Passagens Aéreas</label>
      <label class="chk-chip"><input type="checkbox" name="pcat" value="Pacotes & Hotéis" /> Pacotes &amp; Hotéis</label>
      <label class="chk-chip"><input type="checkbox" name="pcat" value="Descontos, Cashback & Vouchers" /> Cashback, Cupons &amp; Vouchers</label>
      <label class="chk-chip"><input type="checkbox" id="pOnlyHot" /> ⏰ Só prazo curto / bônus</label>
    </div>
    <div class="promo-top-row">
      <input id="pSearch" type="search" placeholder="Buscar Livelo, Esfera, Smiles, Azul, Latam, Europa, cashback, cupom..." aria-label="Buscar promoções" />
    </div>
  </section>

  <div id="promoCount" style="font-size:.86rem;color:var(--ink-3);margin-bottom:16px;font-weight:600"></div>
  <section class="promo-grid" id="promoGrid"></section>

  <div class="ad-slot" data-slot="middle" aria-hidden="true"></div>

  <section class="nl-box" aria-label="Newsletter personalizada de promoções">
    <h2 style="margin-top:0">Alerta de Promoções (Milheiros, Viajantes &amp; Descontos)</h2>
    <p style="margin-bottom:6px">Marque acima as categorias que você quer receber (por exemplo, só <strong>Milhas &amp; Pontos</strong> e <strong>Passagens Aéreas</strong>) e cadastre seu e-mail para ser avisado quando abrir promoção.</p>
    <div id="promoFilterPreview" style="font-size:.82rem;font-weight:700;color:var(--accent)"></div>
    <form class="nl-row" id="promoNlForm">
      <input type="email" name="email" required placeholder="seuemail@exemplo.com" aria-label="Seu e-mail" />
      <button class="btn" type="submit" id="promoNlBtn">Receber alertas de promoções</button>
    </form>
    <div class="form-status" id="promoNlStatus" style="margin-top:12px"></div>
    <p style="margin-top:14px;font-size:.76rem;color:var(--ink-3)">Aviso: prazos, bônus de transferência, tarifas aéreas e cupons podem ser encerrados a qualquer momento pelo emissor. Sempre confirme as regras diretamente na fonte original.</p>
  </section>

  <section class="card" style="margin-top:26px">
    <h2 style="margin-top:0">🧳 Essenciais mais vendidos para viajantes &amp; milheiros</h2>
    <p style="font-size:.9rem;margin-bottom:14px">Aproveitou passagem barata ou emissão com milhas? Confira os itens de viagem mais comprados hoje:</p>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px">
      <a class="p-card" style="padding:16px" href="https://www.amazon.com.br/s?k=mala+de+bordo+10kg+anac&tag=jornaldeboas-20" target="_blank" rel="noopener sponsored"><strong>🧳 Malas de Bordo 10kg (Padrão ANAC)</strong><span class="p-sub">Viaje sem pagar despacho de bagagem</span><span style="font-size:.76rem;color:var(--accent);font-weight:700">Ver na Amazon ↗</span></a>
      <a class="p-card" style="padding:16px" href="https://www.amazon.com.br/s?k=carregador+portatil+powerbank+20000mah&tag=jornaldeboas-20" target="_blank" rel="noopener sponsored"><strong>🔋 Powerbanks de Alta Capacidade</strong><span class="p-sub">Bateria garantida em conexões e voos longos</span><span style="font-size:.76rem;color:var(--accent);font-weight:700">Ver na Amazon ↗</span></a>
      <a class="p-card" style="padding:16px" href="https://www.amazon.com.br/s?k=adaptador+tomada+universal+viagem&tag=jornaldeboas-20" target="_blank" rel="noopener sponsored"><strong>🔌 Adaptador Universal de Tomadas</strong><span class="p-sub">Compatível com mais de 150 países</span><span style="font-size:.76rem;color:var(--accent);font-weight:700">Ver na Amazon ↗</span></a>
      <a class="p-card" style="padding:16px" href="https://meli.la/2DXdMsD" target="_blank" rel="noopener sponsored"><strong>✈️ Oferta em Alta no Mercado Livre</strong><span class="p-sub">Item mais procurado da semana</span><span style="font-size:.76rem;color:var(--accent);font-weight:700">Ver no Mercado Livre ↗</span></a>
    </div>
    <p style="font-size:.74rem;color:var(--ink-3);margin:12px 0 0">Links de afiliado Amazon e Mercado Livre — você não paga nada a mais e ajuda a manter o Jornal De Boas gratuito.</p>
  </section>

  <section class="card" style="margin-top:28px">
    <h2 style="margin-top:0">Perguntas frequentes sobre Promoções, Milhas e Passagens</h2>
    <p><strong>Como acompanhar promoções de transferência de milhas (Livelo, Esfera, Smiles, Latam Pass e Azul)?</strong><br />Marque o filtro <em>Milhas &amp; Pontos</em> no topo desta página para ver apenas bônus de transferência, compra de pontos e ofertas confiáveis atualizadas a cada hora.</p>
    <p><strong>Onde encontrar descontos de passagens aéreas, pacotes de viagem, cashback e vouchers?</strong><br />Você pode combinar livremente os filtros de <em>Passagens Aéreas</em>, <em>Pacotes &amp; Hotéis</em>, <em>Cashback, Cupons &amp; Vouchers</em> e <em>Só prazo curto / bônus</em> — e ativar o alerta por e-mail com suas escolhas.</p>
  </section>

  <script id="promo-seed" type="application/json">{seed_json}</script>
  <script>
    (function(){{
      var items = [];
      var qInp = document.getElementById("pSearch");
      var onlyHot = document.getElementById("pOnlyHot");
      var grid = document.getElementById("promoGrid");
      var countEl = document.getElementById("promoCount");
      var preview = document.getElementById("promoFilterPreview");

      function load(data){{
        items = (data && data.items) || [];
        render();
      }}

      function render(){{
        var checkedCats = Array.from(document.querySelectorAll('input[name="pcat"]:checked')).map(function(el){{ return el.value; }});
        var hot = onlyHot.checked;
        var q = qInp.value.trim().toLowerCase();

        var list = items.filter(function(i){{
          if (checkedCats.length && checkedCats.indexOf(i.category) === -1) return false;
          if (hot && !i.has_deadline) return false;
          if (q && (i.title + " " + i.subtitle + " " + i.category + " " + i.source_name).toLowerCase().indexOf(q) === -1) return false;
          return true;
        }});

        countEl.textContent = list.length + (list.length === 1 ? " promoção confiável ativa" : " promoções confiáveis ativas");
        preview.textContent = "Seu alerta: " + (checkedCats.length ? checkedCats.join(" · ") : "Todas as promoções") + (hot ? " · Só prazo curto / bônus" : "");

        if (!list.length) {{
          grid.innerHTML = '<div class="card" style="grid-column:1/-1;text-align:center">Nenhuma promoção encontrada para essa combinação agora. Tente desmarcar algum filtro.</div>';
          return;
        }}

        grid.innerHTML = list.map(function(i){{
          var img = i.image_url ? '<img src="' + i.image_url + '" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()" />' : '';
          var hotBadge = i.has_deadline ? '<span class="p-tag hot">⏰ Prazo / Bônus</span>' : '';
          return '<a class="p-card" href="' + i.source_url + '" target="_blank" rel="noopener noreferrer">' + img +
            '<div class="p-body"><div class="p-badges"><span class="p-tag">' + i.category + '</span>' + hotBadge + '</div>' +
            '<div class="p-title">' + i.title + '</div><div class="p-sub">' + i.subtitle + '</div>' +
            '<div class="p-foot"><strong>' + i.source_name + '</strong><span>Ver oferta na fonte ↗</span></div></div></a>';
        }}).join("");
      }}

      qInp.oninput = render;
      onlyHot.onchange = render;
      document.querySelectorAll('input[name="pcat"]').forEach(function(el){{ el.onchange = render; }});

      fetch("./data/promocoes.json", {{ cache: "no-store" }}).then(function(r){{ return r.ok ? r.json() : null; }}).then(function(d){{
        if (d && d.items && d.items.length) load(d);
        else load(JSON.parse(document.getElementById("promo-seed").textContent));
      }}).catch(function(){{
        load(JSON.parse(document.getElementById("promo-seed").textContent));
      }});

      document.getElementById("promoNlForm").addEventListener("submit", function(e){{
        e.preventDefault();
        var btn = document.getElementById("promoNlBtn"), stEl = document.getElementById("promoNlStatus");
        btn.disabled = true; btn.textContent = "Ativando...";
        var fd = new FormData(e.target);
        fd.append("_subject", "Alerta de Promoções & Milhas — Jornal De Boas");
        fd.append("modulo", "Promoções");
        fd.append("categorias", Array.from(document.querySelectorAll('input[name="pcat"]:checked')).map(function(el){{ return el.value; }}).join(", ") || "Todas");
        fd.append("so_prazo_curto", onlyHot.checked ? "Sim" : "Não");
        fetch("https://formsubmit.co/ajax/{email}", {{ method: "POST", headers: {{ "Accept": "application/json" }}, body: fd }})
          .then(function(r){{ if(!r.ok) throw new Error(); stEl.className="form-status ok"; stEl.textContent="✓ Alerta ativado! Você receberá as novas promoções conforme suas marcações."; e.target.reset(); }})
          .catch(function(){{ stEl.className="form-status err"; stEl.textContent="Não foi possível ativar agora. Tente novamente em instantes."; }})
          .finally(function(){{ btn.disabled=false; btn.textContent="Receber alertas de promoções"; }});
      }});
    }})();
  </script>"""

    return page(
        "Promoções de Milhas, Passagens Aéreas e Descontos",
        "Caçador de promoções confiáveis atualizado a cada hora: milhas (Livelo, Esfera, Smiles), passagens aéreas, pacotes de viagem, cashback e vouchers.",
        body,
        extra_head=extra_head,
    )


CATEGORY_CONTEXT = {
    "Curas & Medicina": "Avanços médicos e descobertas científicas verificadas ajudam a ampliar a expectativa de vida, acelerar diagnósticos e levar tratamentos mais eficazes à população.",
    "Ciência & Tecnologia": "Pesquisas e inovações tecnológicas de universidades e centros reconhecidos impulsionam soluções práticas para saúde, educação, produtividade e sustentabilidade.",
    "Clima & Natureza": "Iniciativas de preservação, biodiversidade e recuperação ambiental protegem ecossistemas essenciais e garantem qualidade de vida para as próximas gerações.",
    "Energia Limpa": "A expansão das energias renováveis e da mobilidade sustentável reduz emissões, barateia custos no longo prazo e acelera a transição verde no Brasil e no mundo.",
    "Diplomacia & Comércio Exterior": "Diálogo internacional, atuação diplomática, comércio exterior e acordos comerciais fortalecem a estabilidade, as exportações e a cooperação global.",
    "Política & Cidadania": "Políticas públicas eficientes, leis de impacto social positivo e avanços econômicos verificados em fontes oficiais contribuem diretamente para o bem-estar coletivo.",
}


def build_article_pages(
    articles: list[dict],
    cfg: dict,
    out_dir: Path,
    conc_items: list[dict] | None = None,
    promo_items: list[dict] | None = None,
) -> list[dict]:
    """Gera /noticia/<slug>.html rico para SEO, Google Discover e aprovação AdSense."""
    base = cfg["siteUrl"]
    art_dir = out_dir / "noticia"
    art_dir.mkdir(parents=True, exist_ok=True)
    generated: list[dict] = []

    for art in articles:
        pt = (art.get("translations") or {}).get("pt") or {}
        title = pt.get("title") or art["title"]
        subtitle = pt.get("subtitle") or art["subtitle"]
        raw_sum = art.get("summary") or ""
        pt_sum = pt.get("summary") or ""
        # Usa sempre o texto mais completo (multi-parágrafo quando existir) e remove qualquer corte solto
        summary = raw_sum if len(raw_sum) >= len(pt_sum) else pt_sum
        summary = "\n".join(
            re.sub(
                r"\s+(?:de|do|da|dos|das|em|no|na|para|com|por|que|a|o|e|um|uma)$",
                "…",
                p.strip(),
                flags=re.IGNORECASE,
            )
            for p in str(summary).split("\n")
            if p.strip()
        )
        slug = art.get("slug") or slugify(title, art["id"])
        art["slug"] = slug
        rel_path = f"/noticia/{slug}.html"
        full_url = f"{base}{rel_path}"

        place = art.get("country") or art.get("region") or "Mundo"
        region = art.get("region") or "Mundo"
        place_line = region if place in ("Nacional", "Global") else f"{place}, {region}"

        # 3 matérias relacionadas
        related = [a for a in articles if a["id"] != art["id"] and (a.get("category") == art.get("category") or a.get("region") == region)][:3]
        if len(related) < 3:
            for a in articles:
                if a["id"] != art["id"] and a not in related:
                    related.append(a)
                if len(related) == 3:
                    break

        rel_cards = []
        for r in related:
            rpt = (r.get("translations") or {}).get("pt") or {}
            rtitle = rpt.get("title") or r["title"]
            rslug = r.get("slug") or slugify(rtitle, r["id"])
            rimg = f'<img src="{esc(r["image_url"])}" alt="{esc(rtitle)}" loading="lazy" referrerpolicy="no-referrer" />' if r.get("image_url") else ""
            rel_cards.append(
                f'<a class="rel-card" href="/noticia/{rslug}.html">'
                f'{rimg}'
                f'<div><span>{esc(r["category"])}</span><strong>{esc(rtitle)}</strong></div></a>'
            )

        art_img = art.get("image_url") or ""
        if any(b in art_img.lower() for b in ("ebc.png", "o=rss", "1x1", "pixel", "logo", ".svg")):
            art_img = ""
        og_img = art_img if art_img else f"{base}/og-image.jpg"
        schema = {
            "@context": "https://schema.org",
            "@type": "NewsArticle",
            "headline": title,
            "description": subtitle,
            "image": [og_img],
            "datePublished": art["published_at"],
            "dateModified": art["published_at"],
            "inLanguage": "pt-BR",
            "mainEntityOfPage": full_url,
            "publisher": {
                "@type": "NewsMediaOrganization",
                "name": "Jornal De Boas",
                "logo": {"@type": "ImageObject", "url": f"{base}/icon-512.png"},
            },
        }

        extra_head = f"""
  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="Jornal De Boas" />
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(subtitle)}" />
  <meta property="og:image" content="{esc(og_img)}" />
  <meta property="og:url" content="{esc(full_url)}" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(title)}" />
  <meta name="twitter:description" content="{esc(subtitle)}" />
  <meta name="twitter:image" content="{esc(og_img)}" />
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>"""

        hero_media_html = (
            f'<div class="article-hero" id="artHeroBox"><img src="{esc(art_img)}" alt="{esc(title)}" referrerpolicy="no-referrer" onload="if(this.naturalWidth<180||this.naturalHeight<120){{var b=document.getElementById(\'artHeroBox\'),c=document.getElementById(\'artPhotoCred\');if(b)b.remove();if(c)c.remove();}}" onerror="var b=document.getElementById(\'artHeroBox\'),c=document.getElementById(\'artPhotoCred\');if(b)b.remove();if(c)c.remove();" /></div>'
            f'<div class="photo-credit" id="artPhotoCred">Foto / Imagem: {esc(art["source_name"])}</div>'
            if art_img
            else ""
        )

        wa_text = esc(f"{title} — Leia no Jornal De Boas: {full_url}")
        x_text = esc(title)
        why_good = CATEGORY_CONTEXT.get(
            art.get("category", ""),
            "Esta notícia passou pelo filtro editorial independente do Jornal De Boas por trazer um avanço real, verificável e construtivo de fonte confiável.",
        )
        top_conc_html = "".join(
            f'<li><a href="{esc(c["source_url"])}" target="_blank" rel="noopener noreferrer">{esc(c["title"])}</a> <small style="color:var(--ink-3)">({esc(c.get("state","Nacional"))} · {esc(c.get("status",""))})</small></li>'
            for c in (conc_items or [])[:3]
        )
        top_promo_html = "".join(
            f'<li><a href="{esc(p["source_url"])}" target="_blank" rel="noopener noreferrer">{esc(p["title"])}</a> <small style="color:var(--ink-3)">({esc(p.get("category",""))})</small></li>'
            for p in (promo_items or [])[:2]
        )
        extras_box = ""
        if top_conc_html or top_promo_html:
            extras_box = f"""
  <section class="card" style="margin-top:26px">
    <h2 style="margin-top:0">🔥 Oportunidades em alta hoje no Jornal De Boas</h2>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:18px">
      <div><strong>🏛️ Concursos Públicos (<a href="/concursos.html">ver todos</a>)</strong><ul>{top_conc_html}</ul></div>
      <div><strong>🏷️ Promoções &amp; Milhas (<a href="/promocoes.html">ver todas</a>)</strong><ul>{top_promo_html}</ul></div>
    </div>
    <div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:12px">
      <a class="tool-btn" href="{esc(cfg['granAffiliateUrl'])}" target="_blank" rel="noopener sponsored">🎓 Preparatório Gran Cursos ↗</a>
      <a class="tool-btn" href="/cotacoes.html">💵 Dólar &amp; Euro Hoje</a>
      <a class="tool-btn" href="/ferramentas.html">🧮 Salário Líquido &amp; Calculadoras</a>
      <a class="tool-btn" href="/tempo.html">☀️ Previsão do Tempo</a>
      <a class="tool-btn" href="/feriados.html">📅 Próximos Feriados</a>
    </div>
  </section>"""

        art_i18n = {
            "pt": {"title": title, "subtitle": subtitle, "summary": summary},
            "en": (art.get("translations") or {}).get("en") or {"title": title, "subtitle": subtitle, "summary": summary},
            "es": (art.get("translations") or {}).get("es") or {"title": title, "subtitle": subtitle, "summary": summary},
        }
        art_i18n_json = json.dumps(art_i18n, ensure_ascii=False).replace("</", "<\\/")

        body = f"""<div class="ad-slot" data-slot="top" aria-hidden="true"></div>
  <article class="card">
    <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-bottom:8px">
      <div class="kicker" style="margin:0">{esc(place_line)} · {esc(art['category'])} · {esc(art['published_at'])}</div>
      <div class="lang-pill" id="artLangBar" role="group" aria-label="Idioma da matéria">
        <button type="button" class="lang-btn active" data-lang="pt">PT</button>
        <button type="button" class="lang-btn" data-lang="en">EN</button>
        <button type="button" class="lang-btn" data-lang="es">ES</button>
      </div>
    </div>
    <h1 id="artTitle">{esc(title)}</h1>
    <p class="lead" id="artLead">{esc(subtitle)}</p>

    <div class="tools-bar">
      <div class="tool-group">
        <button type="button" class="tool-btn" id="btnSmaller" aria-label="Diminuir letra">A-</button>
        <button type="button" class="tool-btn" id="btnLarger" aria-label="Aumentar letra">A+</button>
        <button type="button" class="tool-btn" id="btnSpeak">🔊 Ouvir notícia</button>
      </div>
      <div class="tool-group">
        <button type="button" class="tool-btn" id="btnCardImg">🖼️ Card Stories</button>
        <a class="tool-btn wa" href="https://wa.me/?text={wa_text}" target="_blank" rel="noopener">WhatsApp</a>
        <a class="tool-btn" href="https://twitter.com/intent/tweet?text={x_text}&url={esc(full_url)}" target="_blank" rel="noopener">X</a>
        <button type="button" class="tool-btn" id="btnCopy">Copiar link</button>
      </div>
    </div>

    {hero_media_html}

    <div class="article-body" id="articleBody">
      {''.join(f'<p>{esc(p.strip())}</p>' for p in str(summary).split(chr(10)) if p.strip())}
    </div>

    <div style="display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;padding-top:18px;border-top:1px solid var(--border)">
      <span style="font-size:.86rem;color:var(--ink-3)"><strong>{esc(art['category'])}</strong> · {esc(place_line)} · Fonte: <strong>{esc(art['source_name'])}</strong></span>
      <a class="tool-btn" href="{esc(art['source_url'])}" target="_blank" rel="noopener noreferrer">Referência na fonte original ↗</a>
    </div>
  </article>

  <div class="ad-slot" data-slot="middle" aria-hidden="true"></div>

  <section class="related">
    <h2>Você também pode gostar no Jornal De Boas</h2>
    <div class="rel-grid">{''.join(rel_cards)}</div>
  </section>
  {extras_box}
  <div class="ad-slot" data-slot="bottom" aria-hidden="true"></div>

  <script id="art-i18n" type="application/json">{art_i18n_json}</script>
  <script>
    (function(){{
      var size = 1.12;
      var body = document.getElementById("articleBody");
      var i18n = JSON.parse(document.getElementById("art-i18n").textContent);
      var curLang = "pt";
      document.querySelectorAll("#artLangBar .lang-btn").forEach(function(btn){{
        btn.onclick = function(){{
          curLang = btn.dataset.lang;
          var tr = i18n[curLang] || i18n.pt;
          document.getElementById("artTitle").textContent = tr.title || i18n.pt.title;
          document.getElementById("artLead").textContent = tr.subtitle || i18n.pt.subtitle;
          body.innerHTML = String(tr.summary || i18n.pt.summary).split("\\n").filter(Boolean).map(function(p){{ return "<p>" + p.replace(/</g,"&lt;") + "</p>"; }}).join("");
          document.querySelectorAll("#artLangBar .lang-btn").forEach(function(b){{ b.classList.toggle("active", b === btn); }});
        }};
      }});
      document.getElementById("btnSmaller").onclick = function(){{ size = Math.max(0.92, size - 0.1); body.style.setProperty("--art-size", size + "rem"); }};
      document.getElementById("btnLarger").onclick = function(){{ size = Math.min(1.52, size + 0.1); body.style.setProperty("--art-size", size + "rem"); }};
      var speakBtn = document.getElementById("btnSpeak");
      speakBtn.onclick = function(){{
        if (!("speechSynthesis" in window)) return;
        if (window.speechSynthesis.speaking) {{ window.speechSynthesis.cancel(); speakBtn.textContent = "🔊 Ouvir notícia"; return; }}
        var u = new SpeechSynthesisUtterance(document.getElementById("artTitle").textContent + ". " + document.getElementById("artLead").textContent + " " + body.textContent);
        u.lang = curLang === "en" ? "en-US" : curLang === "es" ? "es-ES" : "pt-BR";
        u.onend = function(){{ speakBtn.textContent = "🔊 Ouvir notícia"; }};
        speakBtn.textContent = "⏹ Parar áudio";
        window.speechSynthesis.speak(u);
      }};
      var copyBtn = document.getElementById("btnCopy");
      copyBtn.onclick = function(){{
        navigator.clipboard && navigator.clipboard.writeText(window.location.href).then(function(){{
          copyBtn.textContent = "✓ Link copiado!";
          setTimeout(function(){{ copyBtn.textContent = "Copiar link"; }}, 2200);
        }});
      }};
      var cardBtn = document.getElementById("btnCardImg");
      if (cardBtn) cardBtn.onclick = function(){{
        var prev = cardBtn.textContent; cardBtn.textContent = "⏳ Gerando...";
        try {{
          var cv = document.createElement("canvas"); cv.width = 1080; cv.height = 1920;
          var g = cv.getContext("2d");
          g.fillStyle = "#f7faf9"; g.fillRect(0, 0, 1080, 1920);
          g.fillStyle = "#0f172a"; g.fillRect(72, 110, 936, 8); g.fillRect(72, 240, 936, 4); g.fillRect(72, 252, 936, 2);
          g.font = "900 72px Georgia, serif"; g.textAlign = "center"; g.fillText("JORNAL DE BOAS", 540, 204);
          g.fillStyle = "#059669"; g.font = "700 28px sans-serif"; g.fillText("NOTÍCIAS QUE FAZEM BEM", 540, 305);
          g.textAlign = "left";
          function wrap(txt, maxW, font, maxL){{
            g.font = font; var ws = (txt||"").split(/\\s+/), ls = [], ln = "";
            ws.forEach(function(w){{ var t = ln ? ln + " " + w : w; if(g.measureText(t).width > maxW && ln){{ if(ls.length < maxL) ls.push(ln); ln = w; }} else ln = t; }});
            if(ln && ls.length < maxL) ls.push(ln); return ls;
          }}
          var tLines = wrap(document.getElementById("artTitle").textContent, 908, "700 66px Georgia, serif", 6);
          g.fillStyle = "#0f172a"; g.font = "700 66px Georgia, serif"; var y = 460;
          tLines.forEach(function(l){{ g.fillText(l, 86, y); y += 84; }});
          g.fillStyle = "#059669"; g.fillRect(86, y + 12, 180, 6); y += 84;
          var sLines = wrap(document.getElementById("artLead").textContent, 908, "400 38px Georgia, serif", 7);
          g.fillStyle = "#334155"; g.font = "400 38px Georgia, serif";
          sLines.forEach(function(l){{ g.fillText(l, 86, y); y += 54; }});
          g.fillStyle = "#0f172a"; g.fillRect(72, 1660, 936, 4); g.fillRect(72, 1670, 936, 2);
          g.fillStyle = "#059669"; g.font = "800 40px sans-serif"; g.fillText("jornaldeboas.com.br", 86, 1785);
          cv.toBlob(function(blob){{
            var a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "cartao-jornal-de-boas.png"; a.click();
            cardBtn.textContent = "✓ Card pronto!"; setTimeout(function(){{ cardBtn.textContent = prev; }}, 2200);
          }}, "image/png");
        }} catch(e) {{ cardBtn.textContent = prev; }}
      }};
    }})();
  </script>"""

        html_out = page(title, subtitle, body, extra_head=extra_head)
        (art_dir / f"{slug}.html").write_text(html_out, encoding="utf-8")
        generated.append({"path": rel_path, "lastmod": art["published_at"], "url": full_url, "title": title, "subtitle": subtitle, "category": art["category"], "id": art["id"]})

    return generated


def build_concursos_seo_hubs(cfg: dict, conc_data: dict, out_dir: Path) -> list[dict]:
    """Gera páginas SEO programáticas de alto CPC em /concursos/*.html (por estado, salário e carreira)."""
    base = cfg["siteUrl"]
    today = date.today().isoformat()
    year = date.today().year
    items = conc_data.get("items") or []
    hub_dir = out_dir / "concursos"
    hub_dir.mkdir(parents=True, exist_ok=True)

    hubs = [
        ("edital-publicado", f"Concursos com Edital Publicado e Inscrições Abertas ({year})",
         "Lista atualizada a cada hora de concursos públicos com edital publicado no Brasil, com link direto para a fonte e banca.",
         "edital publicado, concursos abertos, concursos abertos hoje, inscricoes abertas concursos, radar de concursos, gran cursos, estrategia concursos",
         lambda i: i.get("status") == "Edital Publicado"),
        ("autorizados", f"Próximos Concursos Autorizados e com Banca Definida ({year})",
         "Acompanhe os próximos concursos públicos autorizados e com banca definida (Cebraspe, FGV, FCC, Vunesp e mais).",
         "concursos autorizados, proximos concursos, próximos concursos, concursos banca definida, radar de concursos",
         lambda i: i.get("status") in ("Autorizado", "Concurso Autorizado") or bool(i.get("banca_definida"))),
        ("previstos-2027", f"Concursos Previstos {year + 1}: Editais, Vagas e Salários",
         f"Veja os principais concursos previstos para {year + 1} no Brasil (federais, estaduais e tribunais), atualizados a cada hora no Radar de Concursos.",
         f"concursos {year + 1}, concursos previstos {year + 1}, proximos concursos {year + 1}, editais {year + 1}, radar de concursos",
         lambda i: str(year + 1) in (i.get("title", "") + " " + i.get("subtitle", "")) or i.get("status") == "Previsto"),
        ("acima-30-mil", f"Concursos Públicos com Salário Acima de R$ 30 mil ({year}/{year + 1})",
         "Os concursos públicos mais bem pagos do Brasil com remuneração acima de R$ 30.000, atualizados a cada hora.",
         "concursos salario acima de 30 mil, concursos acima de 30 mil, maiores salarios concursos publicos, auditor fiscal, magistratura, delegado",
         lambda i: (i.get("salary_max") or 0) >= 30000),
        ("acima-20-mil", f"Concursos Públicos com Salário Acima de R$ 20 mil ({year})",
         "Seleção atualizada a cada hora dos concursos de elite no Brasil com remuneração acima de R$ 20.000 e R$ 30.000.",
         "concursos salario acima de 20 mil, concursos acima de 20 mil, maiores salarios concursos publicos, radar de concursos",
         lambda i: (i.get("salary_max") or 0) >= 20000),
        ("acima-10-mil", f"Concursos Públicos com Salário Acima de R$ 10 mil ({year})",
         "Concursos abertos e autorizados com salários acima de R$ 10.000 no Brasil inteiro, atualizados de hora em hora.",
         "concursos salario acima de 10 mil, concursos 10 mil a 15 mil, concursos 15 mil a 20 mil, radar de concursos",
         lambda i: (i.get("salary_max") or 0) >= 10000),
        ("nivel-medio", f"Concursos de Nível Médio Abertos e Previstos ({year}/{year + 1})",
         "Concursos públicos abertos, autorizados e previstos para quem tem ensino médio completo em todo o Brasil.",
         "concursos nivel medio, concursos nível médio, concursos ensino medio abertos, vagas nivel medio concurso",
         lambda i: "Médio" in str(i.get("education_level") or "")),
        ("nivel-superior", f"Concursos de Nível Superior Abertos e Previstos ({year}/{year + 1})",
         "Editais abertos e autorizados para nível superior em todas as áreas e carreiras de estado no Brasil.",
         "concursos nivel superior, concursos nível superior, concursos graduacao, vagas nivel superior",
         lambda i: "Superior" in str(i.get("education_level") or "")),
        ("banca-cebraspe", f"Concursos Banca Cebraspe (CESPE) Abertos e Previstos ({year})",
         "Acompanhe todos os editais e concursos públicos organizados pela banca Cebraspe (antigo CESPE) no Brasil.",
         "concursos cebraspe, banca cebraspe, concursos cespe abertos, editais cebraspe",
         lambda i: "cebraspe" in str(i.get("banca_nome") or "").lower()),
        ("banca-fgv", f"Concursos Banca FGV Abertos e Previstos ({year})",
         "Lista atualizada de concursos públicos organizados pela Fundação Getulio Vargas (FGV) em todo o país.",
         "concursos fgv, banca fgv, editais fgv abertos, concursos fundacao getulio vargas",
         lambda i: "fgv" in str(i.get("banca_nome") or "").lower()),
        ("banca-fcc", f"Concursos Banca FCC Abertos e Previstos ({year})",
         "Editais e concursos públicos organizados pela Fundação Carlos Chagas (FCC) para tribunais e órgãos públicos.",
         "concursos fcc, banca fcc, editais fcc abertos, fundacao carlos chagas concursos",
         lambda i: "fcc" in str(i.get("banca_nome") or "").lower()),
        ("banca-vunesp", f"Concursos Banca Vunesp Abertos e Previstos ({year})",
         "Concursos públicos abertos e previstos organizados pela Fundação Vunesp em São Paulo e no Brasil.",
         "concursos vunesp, banca vunesp, editais vunesp abertos, concursos sp vunesp",
         lambda i: "vunesp" in str(i.get("banca_nome") or "").lower()),
        ("carreira-fiscal", f"Concursos Carreira Fiscal e Controle ({year}) — Sefaz, Receita, TCE e TCU",
         "Acompanhe editais abertos e autorizados da Carreira Fiscal e Controle: auditor fiscal, Sefaz, ISS, TCE, TCU e CGU.",
         "concursos carreira fiscal, concurso auditor fiscal, sefaz, receita federal, tce, tcu, cgu",
         lambda i: "Fiscal" in str(i.get("career_area") or "")),
        ("carreira-policial", f"Concursos Carreira Policial ({year}) — PF, PRF, Polícia Civil e PM",
         "Editais publicados e autorizados para concursos policiais: Polícia Federal, PRF, Polícia Civil, Penal e Militar.",
         "concursos carreira policial, concurso policia federal, prf, policia civil, concurso pm, delegado",
         lambda i: "Policial" in str(i.get("career_area") or "")),
        ("carreira-juridica", f"Concursos Carreiras Jurídicas ({year}) — Magistratura, MP, Defensoria e PGE",
         "Concursos jurídicos abertos e previstos para juiz, promotor, defensor público, procurador e delegado.",
         "concursos carreiras juridicas, concurso magistratura, ministerio publico, defensoria, pge, agu",
         lambda i: "Jurídica" in str(i.get("career_area") or "")),
        ("comercio-exterior", f"Concursos de Comércio Exterior, Diplomacia e Pesquisa ({year}) — CACD, MDIC e IPEA",
         "Acompanhe oportunidades em Diplomacia (Itamaraty/CACD), Comércio Exterior (MDIC/ACE), IPEA e órgãos de pesquisa.",
         "concurso diplomata cacd, concurso mdic comercio exterior, concurso ipea, carreira comercio exterior, itamaraty",
         lambda i: "Diplomacia" in str(i.get("career_area") or "") or "Comércio" in str(i.get("career_area") or "")),
        ("nacional", f"Concursos Nacionais Abertos e Autorizados ({year})",
         "Concursos públicos de abrangência nacional com vagas em todo o Brasil, atualizados a cada hora.",
         "concursos nacionais abertos, concursos federais, concursos brasil inteiro, radar de concursos",
         lambda i: i.get("state") == "Nacional"),
    ]

    uf_names = {
        "SP": ("São Paulo", "São Paulo (SP)"), "RJ": ("Rio de Janeiro", "Rio de Janeiro (RJ)"),
        "DF": ("Distrito Federal", "Distrito Federal (DF)"), "MG": ("Minas Gerais", "Minas Gerais (MG)"),
        "PR": ("Paraná", "Paraná (PR)"), "RS": ("Rio Grande do Sul", "Rio Grande do Sul (RS)"),
        "BA": ("Bahia", "Bahia (BA)"), "SC": ("Santa Catarina", "Santa Catarina (SC)"),
        "PE": ("Pernambuco", "Pernambuco (PE)"), "CE": ("Ceará", "Ceará (CE)"),
        "GO": ("Goiás", "Goiás (GO)"), "PA": ("Pará", "Pará (PA)"), "ES": ("Espírito Santo", "Espírito Santo (ES)"),
    }
    state_to_uf = {full_name: uf for uf, (full_name, _) in uf_names.items()}
    present_ufs = {state_to_uf.get(i.get("state"), i.get("state")) for i in items}
    present_ufs = {u for u in present_ufs if u in uf_names}
    for uf in sorted(present_ufs | {"SP", "RJ", "DF", "MG", "PR", "RS", "BA"}):
        full_name, label = uf_names[uf]
        hubs.append((
            uf.lower(),
            f"Concursos Abertos em {label} ({year})",
            f"Veja concursos públicos abertos, autorizados e previstos em {label} e federais com provas no estado, atualizados a cada hora.",
            f"concursos abertos {uf.lower()}, concursos {full_name.lower()}, concursos publicos {uf.lower()} {year}, radar de concursos {uf.lower()}",
            lambda i, _uf=uf, _fn=full_name: i.get("state") in (_uf, _fn, "Nacional"),
        ))

    generated: list[dict] = []
    for slug, title, desc, kw, pred in hubs:
        matched = [i for i in items if pred(i)]
        if not matched:
            matched = items[:12]
        rel_path = f"/concursos/{slug}.html"
        full_url = f"{base}{rel_path}"

        schema = [
            {
                "@context": "https://schema.org",
                "@type": "CollectionPage",
                "name": title,
                "url": full_url,
                "description": desc,
                "inLanguage": "pt-BR",
            },
            {
                "@context": "https://schema.org",
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Jornal De Boas", "item": f"{base}/"},
                    {"@type": "ListItem", "position": 2, "name": "Concursos", "item": f"{base}/concursos.html"},
                    {"@type": "ListItem", "position": 3, "name": title, "item": full_url},
                ],
            },
            {
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": f"Com que frequência a lista de {title} é atualizada?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": "O Radar de Concursos do Jornal De Boas atualiza automaticamente a cada hora, reunindo editais publicados, concursos autorizados e bancas definidas de fontes públicas confiáveis.",
                        },
                    }
                ],
            },
        ]

        cards_html = []
        for c in matched[:36]:
            sal = f'<span style="font-weight:800;color:var(--accent);font-size:.9rem">💰 Até R$ {int(c["salary_max"]):,}</span>'.replace(",", ".") if c.get("salary_max") else ""
            banca = f' · Banca: {esc(c["banca_nome"])}' if c.get("banca_nome") else ""
            cards_html.append(
                f'<a class="rel-card" style="padding:18px;gap:8px" href="{esc(c["source_url"])}" target="_blank" rel="noopener noreferrer">'
                f'<div style="padding:0"><span>{esc(c.get("status", ""))} · {esc(c.get("state", "Nacional"))}{banca}</span>'
                f'<strong>{esc(c["title"])}</strong>'
                f'<p style="font-size:.86rem;color:var(--ink-2);margin:8px 0">{esc(c.get("subtitle", ""))}</p>'
                f'<div style="display:flex;justify-content:space-between;align-items:center;padding:8px 0 0;border-top:1px solid var(--border);font-size:.76rem;color:var(--ink-3)">{sal}<b>{esc(c.get("source_name", ""))} ↗</b></div>'
                f'</div></a>'
            )

        extra_head = f"""
  <meta name="keywords" content="{esc(kw)}" />
  <link rel="canonical" href="{esc(full_url)}" />
  <meta property="og:type" content="website" />
  <meta property="og:title" content="{esc(title)} — Jornal De Boas" />
  <meta property="og:description" content="{esc(desc)}" />
  <meta property="og:url" content="{esc(full_url)}" />
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>"""

        body = f"""<div class="card" style="margin-bottom:24px">
    <div class="kicker"><a href="/concursos.html" style="color:var(--accent);text-decoration:none">← Radar Completo de Concursos</a> · Atualizado a cada hora</div>
    <h1>{esc(title)}</h1>
    <p class="lead" style="margin-bottom:14px">{esc(desc)}</p>
    <div style="display:flex;flex-wrap:wrap;gap:8px">
      <a class="tool-btn" href="/concursos.html">🔎 Abrir filtros completos (salário, banca, escolaridade)</a>
      <a class="tool-btn" href="/concursos/edital-publicado.html">Edital Publicado</a>
      <a class="tool-btn" href="/concursos/acima-20-mil.html">Acima de R$ 20 mil</a>
      <a class="tool-btn" href="/concursos/carreira-fiscal.html">Fiscal</a>
      <a class="tool-btn" href="/concursos/carreira-policial.html">Policial</a>
      <a class="tool-btn" href="/concursos/carreira-juridica.html">Jurídica</a>
    </div>
  </div>
  <div class="ad-slot" data-slot="top" aria-hidden="true"></div>
  <section class="rel-grid">{''.join(cards_html)}</section>
  <div class="ad-slot" data-slot="middle" aria-hidden="true"></div>
  <section class="card" style="margin-top:26px">
    <h2 style="margin-top:0">📚 Materiais &amp; Cursos mais procurados para preparação</h2>
    <div style="display:flex;flex-wrap:wrap;gap:10px">
      <a class="btn" href="{esc(cfg['granAffiliateUrl'])}" target="_blank" rel="noopener sponsored">🎓 Cursos &amp; Assinatura Gran Cursos Online ↗</a>
      <a class="tool-btn" href="https://www.amazon.com.br/s?k=kindle+leitor+digital&tag=jornaldeboas-20" target="_blank" rel="noopener sponsored">📖 Kindle p/ PDFs e Lei Seca (Amazon ↗)</a>
      <a class="tool-btn" href="https://www.amazon.com.br/s?k=livros+concursos+publicos+2026&tag=jornaldeboas-20" target="_blank" rel="noopener sponsored">⚖️ Livros &amp; Vade Mecum (Amazon ↗)</a>
      <a class="tool-btn" href="https://meli.la/2osJUGW" target="_blank" rel="noopener sponsored">💻 Ofertas de Estudo (Mercado Livre ↗)</a>
    </div>
  </section>"""

        html_out = page(title, desc, body, robots="noindex, follow", extra_head=extra_head)
        (hub_dir / f"{slug}.html").write_text(html_out, encoding="utf-8")
        generated.append({"path": rel_path, "lastmod": today})

    return generated


# ----------------------------------------------------------------------------- brand assets (Mascote Patinho De Boas 4K)
FAVICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="68%" stop-color="#bae6fd"/>
      <stop offset="100%" stop-color="#fef3c7"/>
    </linearGradient>
    <linearGradient id="duck" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#fde047"/>
      <stop offset="100%" stop-color="#f59e0b"/>
    </linearGradient>
  </defs>
  <rect width="128" height="128" rx="26" fill="url(#sky)"/>
  <circle cx="102" cy="24" r="11" fill="#fde047"/>
  <path d="M0 84 Q32 78 64 84 T128 82 L128 100 L0 100 Z" fill="#0ea5e9" opacity=".45"/>
  <path d="M0 94 Q64 86 128 96 L128 128 L0 128 Z" fill="#fcd34d"/>
  <line x1="28" y1="98" x2="40" y2="32" stroke="#92400e" stroke-width="4" stroke-linecap="round"/>
  <path d="M8 42 C18 14, 62 12, 74 38 Z" fill="#059669"/>
  <path d="M22 39 C29 18, 52 16, 58 38 Z" fill="#ffffff"/>
  <path d="M36 38 C40 22, 49 20, 52 38 Z" fill="#059669"/>
  <ellipse cx="70" cy="103" rx="28" ry="15" fill="url(#duck)"/>
  <circle cx="68" cy="76" r="20" fill="url(#duck)"/>
  <ellipse cx="70" cy="84" rx="10" ry="5.2" fill="#f97316"/>
  <rect x="52" y="68" width="15" height="10" rx="4" fill="#0f172a"/>
  <rect x="70" y="68" width="15" height="10" rx="4" fill="#0f172a"/>
  <line x1="67" y1="72" x2="70" y2="72" stroke="#0f172a" stroke-width="2.5"/>
  <line x1="55" y1="71" x2="60" y2="71" stroke="#38bdf8" stroke-width="1.5" stroke-linecap="round"/>
  <line x1="73" y1="71" x2="78" y2="71" stroke="#38bdf8" stroke-width="1.5" stroke-linecap="round"/>
</svg>
"""


def _font(size: int, bold: bool = True):
    from PIL import ImageFont

    candidates = (
        ["C:/Windows/Fonts/georgiab.ttf", "C:/Windows/Fonts/timesbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"]
        if bold
        else ["C:/Windows/Fonts/segoeui.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    )
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def _render_duck_icon(size: int):
    """Renderiza o mascote Patinho De Boas (de boa na praia/lagoa com guarda-sol e óculos) em super-sampling 4x 4K."""
    from PIL import Image, ImageDraw

    hi = max(size * 4, 512)
    s = hi / 128.0
    img = Image.new("RGB", (hi, hi), (56, 189, 248))
    d = ImageDraw.Draw(img)

    # Gradiente de céu tropical azul claro -> areia suave
    for y in range(hi):
        k = y / max(hi - 1, 1)
        if k < 0.68:
            t = k / 0.68
            col = (
                int(56 + (186 - 56) * t),
                int(189 + (230 - 189) * t),
                int(248 + (253 - 248) * t),
            )
        else:
            t = (k - 0.68) / 0.32
            col = (
                int(186 + (254 - 186) * t),
                int(230 + (243 - 230) * t),
                int(253 + (199 - 253) * t),
            )
        d.line([(0, y), (hi, y)], fill=col)

    # Sol radiante no canto superior direito
    d.ellipse([91 * s, 13 * s, 113 * s, 35 * s], fill=(253, 224, 71))

    # Lagoa/mar azul cristalino + faixa de areia dourada
    d.rectangle([0, int(82 * s), hi, int(102 * s)], fill=(56, 189, 248))
    d.ellipse([-20 * s, 77 * s, 90 * s, 96 * s], fill=(14, 165, 233))
    d.ellipse([50 * s, 79 * s, 150 * s, 98 * s], fill=(56, 189, 248))
    d.rectangle([0, int(94 * s), hi, hi], fill=(252, 211, 77))
    d.ellipse([-15 * s, 89 * s, 143 * s, 108 * s], fill=(252, 211, 77))

    # Haste do guarda-sol
    d.line([(28 * s, 98 * s), (40 * s, 32 * s)], fill=(146, 64, 14), width=max(2, int(4.2 * s)))

    # Copa do guarda-sol tropical (verde esmeralda + listras brancas)
    d.pieslice([8 * s, 16 * s, 74 * s, 68 * s], start=180, end=360, fill=(5, 150, 105))
    d.pieslice([21 * s, 17 * s, 61 * s, 66 * s], start=180, end=360, fill=(255, 255, 255))
    d.pieslice([33 * s, 18 * s, 50 * s, 65 * s], start=180, end=360, fill=(5, 150, 105))

    # Corpo relaxado do patinho
    d.ellipse([42 * s, 88 * s, 98 * s, 118 * s], fill=(250, 204, 21))
    d.arc([50 * s, 93 * s, 86 * s, 112 * s], start=200, end=340, fill=(217, 119, 6), width=max(2, int(2.6 * s)))

    # Cabeça do patinho + topetinho
    d.ellipse([48 * s, 56 * s, 88 * s, 96 * s], fill=(253, 224, 71))
    d.arc([62 * s, 49 * s, 75 * s, 62 * s], start=190, end=350, fill=(245, 158, 11), width=max(2, int(3.2 * s)))

    # Bico laranja sorrindo
    d.ellipse([60 * s, 79 * s, 80 * s, 89 * s], fill=(249, 115, 22))
    d.arc([63 * s, 81 * s, 77 * s, 87 * s], start=10, end=170, fill=(154, 52, 18), width=max(1, int(1.8 * s)))

    # Óculos escuros estilosos + reflexo azul
    d.rounded_rectangle([51 * s, 67 * s, 67 * s, 78 * s], radius=int(4 * s), fill=(15, 23, 42), outline=(51, 65, 85), width=max(1, int(1.2 * s)))
    d.rounded_rectangle([70 * s, 67 * s, 86 * s, 78 * s], radius=int(4 * s), fill=(15, 23, 42), outline=(51, 65, 85), width=max(1, int(1.2 * s)))
    d.line([(66 * s, 72 * s), (71 * s, 72 * s)], fill=(15, 23, 42), width=max(2, int(2.6 * s)))
    d.line([(54 * s, 70.5 * s), (60 * s, 70.5 * s)], fill=(56, 189, 248), width=max(1, int(1.6 * s)))
    d.line([(73 * s, 70.5 * s), (79 * s, 70.5 * s)], fill=(56, 189, 248), width=max(1, int(1.6 * s)))

    return img.resize((size, size), Image.Resampling.LANCZOS)


def build_brand_assets(out: Path) -> None:
    from PIL import Image, ImageDraw

    (out / "favicon.svg").write_text(FAVICON_SVG, encoding="utf-8")
    for name, size in (("favicon-32.png", 32), ("apple-touch-icon.png", 180), ("icon-192.png", 192), ("icon-512.png", 512)):
        _render_duck_icon(size).save(out / name)

    # Imagem de compartilhamento 1200x630 (estilo capa editorial 4K com Patinho De Boas)
    og = Image.new("RGB", (1200, 630), (10, 28, 24))
    d = ImageDraw.Draw(og)
    for y in range(630):
        k = y / 629
        d.line([(0, y), (1200, y)], fill=(int(9 + 10 * k), int(28 + 24 * k), int(24 + 22 * k)))

    badge = _render_duck_icon(144)
    og.paste(badge, (90, 108))
    d.text((90, 290), "Jornal De Boas", font=_font(96, bold=True), fill=(255, 255, 255))
    d.text((92, 412), "Notícias que fazem bem · Brasil e mundo", font=_font(38, bold=False), fill=(209, 250, 229))
    d.text((92, 472), "Ciência · Curas · Inovação · Paz · Natureza", font=_font(30, bold=False), fill=(110, 231, 183))
    og.save(out / "og-image.jpg", quality=92)


def build_noticias_seo_hubs(cfg: dict, articles: list[dict], out_dir: Path) -> list[dict]:
    """Gera 8 páginas SEO estáticas de alto volume para buscas de notícias em /noticias/*.html."""
    base = cfg["siteUrl"]
    today = date.today().isoformat()
    year = date.today().year
    hub_dir = out_dir / "noticias"
    hub_dir.mkdir(parents=True, exist_ok=True)

    hubs = [
        ("noticias-hoje", f"Notícias Hoje ({year}) — Últimas Notícias Boas do Brasil e do Mundo",
         "Acompanhe as últimas notícias de hoje no Brasil e no mundo atualizadas a cada hora: ciência, saúde, economia positiva, tecnologia e diplomacia sem violência.",
         "noticias hoje, notícias hoje, ultimas noticias, últimas notícias, ultimas noticias hoje, noticias de hoje, jornal hoje, noticias agora, Jornal De Boas",
         lambda a: True),
        ("noticias-boas", f"Notícias Boas Hoje — Boas Notícias e Jornalismo Positivo ({year})",
         "Portal brasileiro dedicado exclusivamente a notícias boas, leves, positivas e 100% verificadas sobre curas, descobertas científicas, meio ambiente e conquistas reais.",
         "noticias boas, notícias boas, boas noticias, boas notícias, noticias positivas, notícias positivas, noticias leves, noticias que fazem bem, jornal de boas",
         lambda a: True),
        ("noticias-brasil", f"Notícias do Brasil Hoje — Últimas Notícias Positivas ({year})",
         "Veja as principais notícias do Brasil hoje com foco em avanços reais: saúde, ciência, educação, economia, energia limpa e políticas públicas que funcionam.",
         "noticias brasil, notícias brasil, noticias do brasil hoje, últimas notícias brasil, boas noticias brasil, jornal brasil hoje",
         lambda a: a.get("region") == "Brasil"),
        ("noticias-mundo", f"Notícias do Mundo Hoje — Notícias Internacionais Positivas ({year})",
         "Últimas notícias internacionais de hoje traduzidas para o português: ciência mundial, acordos de paz, diplomacia, tecnologia e avanços humanos.",
         "noticias mundo, notícias mundo, noticias internacionais, noticias do mundo hoje, ultimas noticias mundo, diplomacia internacional",
         lambda a: a.get("region") != "Brasil"),
        ("saude-curas", f"Notícias de Saúde, Medicina e Curas Hoje ({year})",
         "Acompanhe as últimas notícias de saúde, novas vacinas, avanços médicos, pesquisas da Fiocruz e descobertas que salvam vidas no Brasil e no mundo.",
         "noticias saude, notícias saúde, noticias medicina, avancos medicina, curas e medicina, novas vacinas, fiocruz noticias",
         lambda a: "Curas" in (a.get("category") or "") or "Medicina" in (a.get("category") or "")),
        ("ciencia-tecnologia", f"Notícias de Ciência, Tecnologia e Inovação Hoje ({year})",
         "Descobertas científicas, espaço (NASA), inteligência artificial positiva e inovações tecnológicas do MIT, universidades e centros de pesquisa.",
         "noticias ciencia, notícias ciência, noticias tecnologia, inovacao tecnologica, descobertas cientificas, nasa noticias, inteligencia artificial",
         lambda a: "Ciência" in (a.get("category") or "") or "Tecnologia" in (a.get("category") or "")),
        ("meio-ambiente-energia", f"Notícias de Meio Ambiente, Clima e Energia Limpa ({year})",
         "Últimas notícias sobre preservação ambiental, energia solar e eólica, reflorestamento e soluções climáticas reais no Brasil e no planeta.",
         "noticias meio ambiente, notícias meio ambiente, energia limpa, energia solar brasil, sustentabilidade, clima e natureza",
         lambda a: any(k in (a.get("category") or "") for k in ("Clima", "Natureza", "Energia"))),
        ("diplomacia-economia", f"Notícias de Diplomacia, Comércio Exterior e Economia Positiva ({year})",
         "Acompanhe notícias de diplomacia, acordos comerciais, exportações, balança comercial, cidadania e economia positiva no Brasil e no mundo.",
         "noticias economia, notícias economia, diplomacia, comercio exterior, acordos comerciais, balanca comercial, politica e cidadania",
         lambda a: any(k in (a.get("category") or "") for k in ("Diplomacia", "Comércio", "Política", "Economia", "Paz"))),
    ]

    generated: list[dict] = []
    for slug, title, desc, kw, pred in hubs:
        matched = [a for a in articles if pred(a)]
        if not matched:
            matched = articles[:18]
        rel_path = f"/noticias/{slug}.html"
        full_url = f"{base}{rel_path}"

        schema = [
            {
                "@context": "https://schema.org",
                "@type": "CollectionPage",
                "name": title,
                "url": full_url,
                "description": desc,
                "inLanguage": "pt-BR",
            },
            {
                "@context": "https://schema.org",
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Jornal De Boas", "item": f"{base}/"},
                    {"@type": "ListItem", "position": 2, "name": "Notícias", "item": f"{base}/noticias/noticias-hoje.html"},
                    {"@type": "ListItem", "position": 3, "name": title, "item": full_url},
                ],
            },
        ]

        cards = []
        for a in matched[:24]:
            art_href = f"/noticia/{a['slug']}.html" if a.get("slug") else "/"
            img_tag = f'<img src="{esc(a["image_url"])}" alt="{esc(a["title"])}" loading="lazy" onerror="this.remove()" />' if a.get("image_url") else ""
            cards.append(
                f'<a class="rel-card" href="{art_href}">{img_tag}<div>'
                f'<span>{esc(a.get("category", ""))} · {esc(a.get("country", a.get("region", "")))} · {esc(a.get("published_at", ""))}</span>'
                f'<strong>{esc(a["title"])}</strong>'
                f'<p style="font-size:.86rem;color:var(--ink-2);margin:8px 0 0">{esc(a.get("subtitle", ""))}</p>'
                f'</div></a>'
            )

        extra_head = f"""
  <meta name="keywords" content="{esc(kw)}" />
  <link rel="canonical" href="{esc(full_url)}" />
  <meta property="og:type" content="website" />
  <meta property="og:title" content="{esc(title)} — Jornal De Boas" />
  <meta property="og:description" content="{esc(desc)}" />
  <meta property="og:url" content="{esc(full_url)}" />
  <meta property="og:image" content="{base}/og-image.jpg" />
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>"""

        body = f"""<div class="card" style="margin-bottom:24px">
    <div class="kicker"><a href="/" style="color:var(--accent);text-decoration:none">← Capa do Jornal De Boas</a> · Atualizado a cada hora</div>
    <h1>{esc(title)}</h1>
    <p class="lead" style="margin-bottom:14px">{esc(desc)}</p>
    <div style="display:flex;flex-wrap:wrap;gap:8px">
      <a class="tool-btn" href="/noticias/noticias-hoje.html">Notícias Hoje</a>
      <a class="tool-btn" href="/noticias/noticias-boas.html">Notícias Boas</a>
      <a class="tool-btn" href="/noticias/noticias-brasil.html">Brasil</a>
      <a class="tool-btn" href="/noticias/noticias-mundo.html">Mundo</a>
      <a class="tool-btn" href="/noticias/saude-curas.html">Saúde &amp; Curas</a>
      <a class="tool-btn" href="/noticias/ciencia-tecnologia.html">Ciência &amp; Tech</a>
      <a class="tool-btn" href="/noticias/meio-ambiente-energia.html">Meio Ambiente &amp; Energia</a>
      <a class="tool-btn" href="/noticias/diplomacia-economia.html">Diplomacia &amp; Economia</a>
    </div>
  </div>
  <div class="ad-slot" data-slot="top" aria-hidden="true"></div>
  <section class="rel-grid">{''.join(cards)}</section>
  <div class="ad-slot" data-slot="middle" aria-hidden="true"></div>"""

        (hub_dir / f"{slug}.html").write_text(page(title, desc, body, robots="noindex, follow", extra_head=extra_head), encoding="utf-8")
        generated.append({"path": rel_path, "lastmod": today, "url": full_url, "title": title})
    return generated


# ----------------------------------------------------------------------------- seo files
def build_seo_files(out: Path, cfg: dict, article_entries: list[dict], extra_hubs: list[dict] | None = None) -> None:
    base = cfg["siteUrl"]
    today = date.today().isoformat()

    (out / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nDisallow: /404.html\n\nUser-agent: Googlebot-News\nAllow: /\n\nUser-agent: Mediapartners-Google\nAllow: /\n\nSitemap: {base}/sitemap.xml\nSitemap: {base}/news-sitemap.xml\n",
        encoding="utf-8",
    )

    # Google News Sitemap oficial (/news-sitemap.xml) para indexação acelerada de notícias recentes
    news_items = []
    for a in article_entries[:45]:
        pub_date = a.get("lastmod") or today
        if len(pub_date) == 10:
            pub_date = pub_date + "T12:00:00-03:00"
        news_items.append(
            f"""  <url>
    <loc>{xml_escape(a['url'])}</loc>
    <news:news>
      <news:publication>
        <news:name>Jornal De Boas</news:name>
        <news:language>pt</news:language>
      </news:publication>
      <news:publication_date>{xml_escape(pub_date)}</news:publication_date>
      <news:title>{xml_escape(a['title'])}</news:title>
    </news:news>
  </url>"""
        )
    (out / "news-sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
        '        xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">\n'
        + "\n".join(news_items)
        + "\n</urlset>\n",
        encoding="utf-8",
    )

    static_urls = [
        ("/", today, "hourly", "1.0"),
        ("/guias.html", today, "weekly", "0.95"),
        ("/ferramentas.html", today, "weekly", "0.95"),
        ("/emprestimos.html", today, "weekly", "0.95"),
        ("/correcao-monetaria.html", today, "weekly", "0.95"),
        ("/rescisao.html", today, "weekly", "0.95"),
        ("/inss-mei.html", today, "weekly", "0.90"),
        ("/porcentagem.html", today, "weekly", "0.95"),
        ("/combustivel.html", today, "weekly", "0.90"),
        ("/saude.html", today, "weekly", "0.90"),
        ("/cotacoes.html", today, "hourly", "0.95"),
        ("/feriados.html", today, "weekly", "0.90"),
        ("/tempo.html", today, "hourly", "0.95"),
        ("/concursos.html", today, "hourly", "0.95"),
        ("/promocoes.html", today, "hourly", "0.90"),
        ("/entretenimento.html", today, "hourly", "0.90"),
        ("/sobre.html", today, "monthly", "0.7"),
        ("/contato.html", today, "monthly", "0.6"),
        ("/privacidade.html", today, "yearly", "0.4"),
        ("/termos.html", today, "yearly", "0.4"),
    ]
    hub_urls = [(h["path"], h["lastmod"], "hourly", "0.90") for h in (extra_hubs or [])]
    all_urls = static_urls + hub_urls + [(a["path"], a["lastmod"], "daily", "0.85") for a in article_entries]
    body = "\n".join(
        f"  <url>\n    <loc>{base}{p}</loc>\n    <lastmod>{lm}</lastmod>\n    <changefreq>{f}</changefreq>\n    <priority>{pr}</priority>\n  </url>"
        for p, lm, f, pr in all_urls
    )
    (out / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}\n</urlset>\n',
        encoding="utf-8",
    )

    # Atualiza feed.xml apontando para as páginas próprias das matérias
    rss_items = "\n".join(
        f"""    <item>
      <title>{xml_escape(a['title'])}</title>
      <link>{xml_escape(a['url'])}</link>
      <description>{xml_escape(a['subtitle'])}</description>
      <category>{xml_escape(a['category'])}</category>
      <guid isPermaLink="true">{xml_escape(a['url'])}</guid>
    </item>"""
        for a in article_entries[:30]
    )
    rss_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Jornal De Boas</title>
    <link>{base}/</link>
    <description>Notícias que fazem bem: ciência, curas, inovação tecnológica, paz e natureza.</description>
    <language>pt-BR</language>
    <lastBuildDate>{datetime.now().strftime('%a, %d %b %Y %H:%M:%S +0000')}</lastBuildDate>
{rss_items}
  </channel>
</rss>
"""
    (out / "feed.xml").write_text(rss_xml, encoding="utf-8")

    manifest = {
        "name": "Jornal De Boas",
        "short_name": "De Boas",
        "description": "Notícias que fazem bem do Brasil e do mundo.",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#f7f9f8",
        "theme_color": "#0d2822",
        "lang": "pt-BR",
        "icons": [
            {"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
        ],
    }
    (out / "manifest.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    if cfg["adsenseClient"].startswith("ca-pub-"):
        pub = cfg["adsenseClient"].replace("ca-", "")
        (out / "ads.txt").write_text(f"google.com, {pub}, DIRECT, f08c47fec0942fa0\n", encoding="utf-8")

    # llms.txt — padrão oficial de descoberta para Google AI Overviews, Gemini, ChatGPT e Perplexity
    latest_lines = "\n".join(f"- [{a['title']}]({a['url']})" for a in article_entries[:15])
    llms_txt = f"""# Jornal De Boas

> O Jornal De Boas ({base}) é um jornal digital brasileiro independente dedicado exclusivamente a notícias boas, leves e construtivas ("Notícias que fazem bem"), atualizado automaticamente a cada hora sem violência, fofoca ou sensacionalismo.

## Seções Principais
- [Página Principal — Notícias que fazem bem]({base}/): Curas, ciência, inovação tecnológica, meio ambiente, energia limpa, economia positiva e acordos de paz no Brasil (por estado) e no mundo (PT, EN, ES).
- [Radar de Concursos Públicos]({base}/concursos.html): Concursos abertos, autorizados e previstos filtráveis por faixa salarial (até R$ 10 mil até acima de R$ 30 mil), estado ou nacional, banca e carreira.
- [Caçador de Promoções & Milhas]({base}/promocoes.html): Transferências bonificadas de milhas (Livelo, Esfera, Smiles, Latam Pass, Azul), passagens aéreas, pacotes de viagem e cashback.
- [Entretenimento & Cultura]({base}/entretenimento.html): Shows, orquestras, teatro e exposições filtráveis por estado do Brasil.
- [Dólar Hoje & Conversor de Moedas]({base}/cotacoes.html): Cotação ao vivo de Dólar, Euro, Libra e Bitcoin.
- [Atualização de Valores e Correção Monetária (Selic, IPCA, IGP-M e CDI)]({base}/correcao-monetaria.html): Corrija valores por período inicial e final com dados oficiais do Banco Central.
- [Simulador de Empréstimos & Financiamentos SAC e Price]({base}/emprestimos.html): Simule parcelas na Tabela SAC e Price ou descubra a taxa de juros real (% a.m. e % a.a.) a partir da parcela.
- [Central de Cálculos & Finanças]({base}/ferramentas.html): Hub completo com módulos dedicados de finanças, trabalhista e dia a dia.
- [Calculadora de Rescisão Trabalhista & FGTS]({base}/rescisao.html): Estimativa completa de rescisão CLT e multa de 40% do FGTS.
- [Simulador de Aposentadoria (INSS) & MEI]({base}/inss-mei.html): Tempo para aposentadoria e controle de teto/DAS do MEI.
- [Calculadora de Porcentagem & Regra de 3]({base}/porcentagem.html): Porcentagens, descontos, variação percentual e regra de 3 simples.
- [Álcool ou Gasolina & Custo de Viagem]({base}/combustivel.html): Comparador de combustível e gasto total de viagem.
- [Calculadora de IMC & Água Diária]({base}/saude.html): Índice de Massa Corporal (OMS), peso saudável e hidratação diária.
- [Próximo Feriado & Feriados Prolongados]({base}/feriados.html): Contagem regressiva e calendário nacional 2026/2027.
- [Previsão do Tempo Hoje]({base}/tempo.html): Temperatura e previsão de 5 dias nas 27 capitais do Brasil.
- [Sobre o Jornal De Boas]({base}/sobre.html): Linha editorial apartidária e critérios de verificação.

## Últimas Notícias Publicadas
{latest_lines}
"""
    (out / "llms.txt").write_text(llms_txt, encoding="utf-8")


def localize_index(html: str, cfg: dict, payload: dict) -> str:
    base = cfg["siteUrl"]
    html = re.sub(r"https://[a-z0-9.-]+/og-image\.jpg", f"{base}/og-image.jpg", html)
    html = re.sub(r'(<meta property="og:url" content=")[^"]*(")', rf"\g<1>{base}/\2", html)
    # Atualiza o JSON embutido com os slugs gerados
    pattern = re.compile(
        r"(<!-- DE_BOAS_DATA_START -->\s*<script id=\"de-boas-seed\" type=\"application/json\">)(.*?)(</script>\s*<!-- DE_BOAS_DATA_END -->)",
        re.DOTALL,
    )
    if pattern.search(html):
        compact_json = json.dumps(payload, ensure_ascii=False, indent=2)
        html = pattern.sub(rf"\1\n{compact_json}\n\3", html, count=1)
    return html


# ----------------------------------------------------------------------------- main
def main() -> None:
    cfg = read_config()
    payload = json.loads((ROOT / "data" / "news.json").read_text(encoding="utf-8"))
    articles = payload.get("articles", [])

    shutil.rmtree(PACK, ignore_errors=True)
    (PACK / "data").mkdir(parents=True, exist_ok=True)

    ent_data = json.loads((ROOT / "data" / "entertainment.json").read_text(encoding="utf-8")) if (ROOT / "data" / "entertainment.json").exists() else {"items": []}
    conc_data = json.loads((ROOT / "data" / "concursos.json").read_text(encoding="utf-8")) if (ROOT / "data" / "concursos.json").exists() else {"items": []}
    promo_data = json.loads((ROOT / "data" / "promocoes.json").read_text(encoding="utf-8")) if (ROOT / "data" / "promocoes.json").exists() else {"items": []}

    # 1. Páginas individuais das matérias (/noticia/<slug>.html) ricas + injeta slug no payload
    article_entries = build_article_pages(
        articles, cfg, PACK,
        conc_items=conc_data.get("items", []),
        promo_items=promo_data.get("items", []),
    )
    (ROOT / "data" / "news.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    shutil.copy2(ROOT / "data" / "news.json", PACK / "data" / "news.json")

    # 2. Páginas institucionais + módulos Entretenimento, Concursos Públicos e Promoções
    pages = build_pages(cfg)
    pages["entretenimento.html"] = build_entertainment_page(cfg, ent_data)
    pages["concursos.html"] = build_concursos_page(cfg, conc_data)
    pages["promocoes.html"] = build_promocoes_page(cfg, promo_data)

    # 2a. Páginas evergreen de altíssima busca no Google (Dólar, Calculadoras, Feriados e Tempo)
    from utility_pages import (
        build_correcao_page,
        build_cotacoes_page,
        build_emprestimos_page,
        build_feriados_page,
        build_ferramentas_page,
        build_tempo_page,
    )
    from extra_calculators import (
        build_combustivel_page,
        build_inss_mei_page,
        build_porcentagem_page,
        build_rescisao_page,
        build_saude_page,
    )
    pages["cotacoes.html"] = build_cotacoes_page(cfg, page)
    pages["emprestimos.html"] = build_emprestimos_page(cfg, page)
    pages["correcao-monetaria.html"] = build_correcao_page(cfg, page)
    pages["rescisao.html"] = build_rescisao_page(cfg, page)
    pages["inss-mei.html"] = build_inss_mei_page(cfg, page)
    pages["porcentagem.html"] = build_porcentagem_page(cfg, page)
    pages["combustivel.html"] = build_combustivel_page(cfg, page)
    pages["saude.html"] = build_saude_page(cfg, page)
    pages["ferramentas.html"] = build_ferramentas_page(cfg, page)
    pages["feriados.html"] = build_feriados_page(cfg, page)
    pages["tempo.html"] = build_tempo_page(cfg, page)

    for name, content in pages.items():
        (ROOT / name).write_text(content, encoding="utf-8")
        (PACK / name).write_text(content, encoding="utf-8")

    # 2b. Guias Completos 100% Originais (/guias.html e /guias/*.html — alto valor editorial AdSense)
    from original_guides import build_original_guides
    guide_entries = build_original_guides(cfg, page, PACK)
    shutil.copy2(PACK / "guias.html", ROOT / "guias.html")

    # 2c. Páginas auxiliares de filtro (mantidas no ar com noindex, follow para evitar thin-content no AdSense)
    build_concursos_seo_hubs(cfg, conc_data, PACK)
    build_noticias_seo_hubs(cfg, articles, PACK)
    all_hubs = guide_entries

    for extra_json in ("entertainment.json", "concursos.json", "promocoes.json"):
        src_j = ROOT / "data" / extra_json
        if src_j.exists():
            shutil.copy2(src_j, PACK / "data" / extra_json)

    # 3. index.html atualizado com slugs e URLs
    index_html = localize_index((ROOT / "index.html").read_text(encoding="utf-8"), cfg, payload)
    (ROOT / "index.html").write_text(index_html, encoding="utf-8")
    (PACK / "index.html").write_text(index_html, encoding="utf-8")

    for name in ("config.js", "site.js", "service-worker.js", "jdb2026organicgrowthindexnowkey88.txt"):
        if (ROOT / name).exists():
            shutil.copy2(ROOT / name, PACK / name)

    if (ROOT / "assets" / "duck-quack.ogg").exists():
        (PACK / "assets").mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / "assets" / "duck-quack.ogg", PACK / "assets" / "duck-quack.ogg")

    toml = (ROOT / "netlify.toml").read_text(encoding="utf-8")
    toml = re.sub(r'publish\s*=\s*"[^"]*"', 'publish = "."', toml)
    (PACK / "netlify.toml").write_text(toml, encoding="utf-8")

    # CNAME para GitHub Pages (domínio próprio automático)
    domain_host = re.sub(r"^https?://", "", cfg["siteUrl"]).split("/")[0]
    if domain_host and not domain_host.endswith(".netlify.app") and not domain_host.endswith(".github.io"):
        (PACK / "CNAME").write_text(domain_host + "\n", encoding="utf-8")
        (PACK / ".nojekyll").write_text("", encoding="utf-8")

    # 4. Marca 4K (DB) e SEO completo
    build_brand_assets(PACK)
    build_seo_files(PACK, cfg, article_entries, extra_hubs=all_hubs)
    for name in ("robots.txt", "sitemap.xml", "news-sitemap.xml", "feed.xml", "manifest.webmanifest", "ads.txt", "favicon.svg", "llms.txt"):
        if (PACK / name).exists():
            shutil.copy2(PACK / name, ROOT / name)

    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(PACK.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(PACK).as_posix())

    print(f"[Build] Site: {cfg['siteUrl']} | Páginas de notícias geradas: {len(article_entries)}")
    print(f"[Build] ZIP: {ZIP_PATH} ({ZIP_PATH.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
