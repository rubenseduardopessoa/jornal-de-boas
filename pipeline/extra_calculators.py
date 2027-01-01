"""
Jornal De Boas — Módulos Dedicados de Cálculos de Altíssima Busca no Google
===========================================================================
Cada cálculo em sua própria página limpa e amigável (zero poluição visual, máximo SEO):
  1. /rescisao.html    — Calculadora de Rescisão Trabalhista + Multa 40% FGTS
  2. /porcentagem.html — Calculadora de Porcentagem, Descontos & Regra de 3
  3. /combustivel.html — Álcool ou Gasolina? + Custo de Combustível na Viagem
  4. /saude.html       — Calculadora de IMC, Peso Ideal & Consumo de Água Diário
  5. /inss-mei.html    — Tabela INSS, Simulador de Aposentadoria & MEI
"""

from __future__ import annotations

import json
from typing import Callable

CALC_CSS = """
  <style>
    .calc-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(195px,1fr));gap:14px;margin:14px 0}
    .calc-out{margin-top:16px;padding:18px 20px;border-radius:16px;background:rgba(5,150,105,.08);border:1px solid rgba(5,150,105,.25);display:grid;grid-template-columns:repeat(auto-fit,minmax(165px,1fr));gap:12px}
    .calc-kpi small{display:block;font-size:.74rem;color:var(--ink-3);font-weight:700;text-transform:uppercase}
    .calc-kpi strong{font-family:var(--font-serif);font-size:1.42rem;color:var(--ink)}
    .sub-card{margin-top:20px}
    .mod-nav{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}
  </style>"""

MOD_NAV_HTML = """
  <section class="card" style="margin-top:24px">
    <div style="font-size:.74rem;font-weight:800;text-transform:uppercase;letter-spacing:.08em;color:var(--accent);margin-bottom:8px">Central de Cálculos, Finanças &amp; Guias Originais</div>
    <div class="mod-nav">
      <a class="tool-btn" href="/guias.html">📚 Guias Completos (Originais)</a>
      <a class="tool-btn" href="/ferramentas.html">🧮 Todos os Cálculos</a>
      <a class="tool-btn" href="/emprestimos.html">🏦 Empréstimos (SAC &amp; Price)</a>
      <a class="tool-btn" href="/correcao-monetaria.html">📊 Correção Monetária (Selic/IPCA)</a>
      <a class="tool-btn" href="/rescisao.html">📄 Rescisão &amp; FGTS</a>
      <a class="tool-btn" href="/inss-mei.html">🏛️ INSS, Aposentadoria &amp; MEI</a>
      <a class="tool-btn" href="/porcentagem.html">% Porcentagem &amp; Regra de 3</a>
      <a class="tool-btn" href="/combustivel.html">⛽ Álcool ou Gasolina</a>
      <a class="tool-btn" href="/saude.html">💚 IMC &amp; Água Diária</a>
    </div>
    <p style="font-size:.75rem;color:var(--ink-3);margin:14px 0 0"><strong>Aviso legal:</strong> todas as calculadoras do Jornal De Boas têm caráter exclusivamente informativo e educativo, não substituindo orientação profissional de contador, advogado, banco ou médico. Consulte nossos <a href="/termos.html">Termos de Uso</a>.</p>
  </section>"""


def _app_schema(base: str, path: str, name: str, faq: list[tuple[str, str]]) -> str:
    schema = [
        {
            "@context": "https://schema.org",
            "@type": "WebApplication",
            "name": f"{name} — Jornal De Boas",
            "url": f"{base}{path}",
            "applicationCategory": "FinanceApplication",
            "operatingSystem": "All",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "BRL"},
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Jornal De Boas", "item": f"{base}/"},
                {"@type": "ListItem", "position": 2, "name": "Cálculos & Finanças", "item": f"{base}/ferramentas.html"},
                {"@type": "ListItem", "position": 3, "name": name, "item": f"{base}{path}"},
            ],
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in faq
            ],
        },
    ]
    return json.dumps(schema, ensure_ascii=False)


def build_rescisao_page(cfg: dict, page_fn: Callable) -> str:
    base = cfg["siteUrl"]
    schema = _app_schema(
        base, "/rescisao.html", "Calculadora de Rescisão Trabalhista e FGTS",
        [
            ("Como calcular o valor da rescisão trabalhista CLT?",
             "Informe o último salário bruto, o motivo do desligamento, os dias trabalhados no mês, meses do ano para 13º proporcional, férias vencidas e o saldo do FGTS para ver a estimativa completa na hora."),
            ("Quando tenho direito à multa de 40% do FGTS?",
             "Na demissão sem justa causa o empregador paga multa de 40% sobre o saldo do FGTS. No acordo consensual (CLT), a multa é de 20%."),
        ],
    )
    extra_head = f"""
  <meta name="keywords" content="calcular rescisao, calcular rescisão, calculo rescisao trabalhista, cálculo rescisão trabalhista, quanto vou receber de rescisao, multa 40 fgts, calculadora rescisao clt, aviso previo indenizado, ferias proporcionais, decimo terceiro proporcional, Jornal De Boas" />
  <link rel="canonical" href="{base}/rescisao.html" />
  <meta property="og:title" content="Calculadora de Rescisão Trabalhista CLT &amp; Multa 40% FGTS — Jornal De Boas" />
  <meta property="og:description" content="Estime grátis quanto você vai receber de rescisão trabalhista (saldo de salário, aviso prévio, 13º, férias + 1/3 e multa do FGTS)." />
  <script type="application/ld+json">{schema}</script>{CALC_CSS}"""

    body = """
  <section class="card" style="margin-bottom:22px">
    <div class="kicker">● Cálculos Trabalhistas · Estimativa Rápida CLT</div>
    <h1>Calculadora de Rescisão Trabalhista &amp; Multa do FGTS</h1>
    <p class="lead">Calcule em segundos o valor estimado do seu acerto: <strong>saldo de salário</strong>, <strong>aviso prévio</strong>, <strong>13º proporcional</strong>, <strong>férias + 1/3</strong> e <strong>multa do FGTS</strong>.</p>
  </section>

  <section class="card">
    <div class="calc-grid">
      <div class="field"><label for="rSal">Último salário bruto (R$)</label><input id="rSal" type="number" value="4000" min="100" step="100" /></div>
      <div class="field"><label for="rTipo">Motivo do desligamento</label>
        <select id="rTipo">
          <option value="sem_justa">Demissão sem justa causa</option>
          <option value="pedido">Pedido de demissão</option>
          <option value="acordo">Acordo entre empresa e funcionário</option>
          <option value="justa">Demissão por justa causa</option>
        </select>
      </div>
      <div class="field"><label for="rDias">Dias trabalhados no último mês</label><input id="rDias" type="number" value="15" min="0" max="31" /></div>
      <div class="field"><label for="rMeses13">Meses trabalhados no ano (p/ 13º)</label><input id="rMeses13" type="number" value="6" min="0" max="12" /></div>
      <div class="field"><label for="rMesesFer">Meses de férias proporcionais</label><input id="rMesesFer" type="number" value="6" min="0" max="12" /></div>
      <div class="field"><label for="rFerVenc">Possui férias vencidas?</label><select id="rFerVenc"><option value="0">Não</option><option value="1">Sim (1 período)</option></select></div>
      <div class="field"><label for="rAviso">Aviso prévio indenizado?</label><select id="rAviso"><option value="1">Sim (indenizado)</option><option value="0">Não (trabalhado)</option></select></div>
      <div class="field"><label for="rFgts">Saldo atual do FGTS (R$)</label><input id="rFgts" type="number" value="12000" min="0" step="500" /></div>
    </div>
    <div class="calc-out" id="rOut"></div>
    <p style="font-size:.78rem;color:var(--ink-3);margin:12px 0 0">Simulação informativa de verbas brutas (não substitui conferência contábil ou homologação trabalhista).</p>
  </section>
  <div class="ad-slot" data-slot="middle" aria-hidden="true"></div>""" + MOD_NAV_HTML + """
  <script>
    (function(){
      function brl(v){ return Number(v || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" }); }
      function calc(){
        var sal = Math.max(0, parseFloat(document.getElementById("rSal").value) || 0);
        var tipo = document.getElementById("rTipo").value;
        var dias = Math.min(31, Math.max(0, parseInt(document.getElementById("rDias").value, 10) || 0));
        var m13 = Math.min(12, Math.max(0, parseInt(document.getElementById("rMeses13").value, 10) || 0));
        var mFer = Math.min(12, Math.max(0, parseInt(document.getElementById("rMesesFer").value, 10) || 0));
        var venc = document.getElementById("rFerVenc").value === "1";
        var avisoInd = document.getElementById("rAviso").value === "1";
        var fgts = Math.max(0, parseFloat(document.getElementById("rFgts").value) || 0);

        var saldoSal = (sal / 30) * dias;
        var ferVenc = venc ? sal * (4 / 3) : 0;
        var aviso = 0, dec13 = 0, ferProp = 0, multaFgts = 0, saqueFgts = 0;

        if (tipo === "sem_justa") {
          aviso = avisoInd ? sal : 0;
          dec13 = (sal / 12) * m13;
          ferProp = ((sal / 12) * mFer) * (4 / 3);
          multaFgts = fgts * 0.40;
          saqueFgts = fgts + multaFgts;
        } else if (tipo === "acordo") {
          aviso = avisoInd ? sal * 0.5 : 0;
          dec13 = (sal / 12) * m13;
          ferProp = ((sal / 12) * mFer) * (4 / 3);
          multaFgts = fgts * 0.20;
          saqueFgts = (fgts + multaFgts) * 0.80;
        } else if (tipo === "pedido") {
          dec13 = (sal / 12) * m13;
          ferProp = ((sal / 12) * mFer) * (4 / 3);
        }
        var totalVerbas = saldoSal + aviso + dec13 + ferProp + ferVenc;
        document.getElementById("rOut").innerHTML =
          '<div class="calc-kpi"><small>Total Verbas Rescisórias (Bruto)</small><strong style="color:var(--accent)">' + brl(totalVerbas) + '</strong></div>' +
          '<div class="calc-kpi"><small>Multa FGTS</small><strong>' + brl(multaFgts) + '</strong></div>' +
          '<div class="calc-kpi"><small>Saque Estimado FGTS</small><strong>' + brl(saqueFgts) + '</strong></div>' +
          '<div class="calc-kpi"><small>Total Geral (Verbas + FGTS)</small><strong style="color:var(--accent)">' + brl(totalVerbas + saqueFgts) + '</strong></div>' +
          '<div class="calc-kpi"><small>Saldo de Salário</small><strong>' + brl(saldoSal) + '</strong></div>' +
          '<div class="calc-kpi"><small>13º Proporcional</small><strong>' + brl(dec13) + '</strong></div>' +
          '<div class="calc-kpi"><small>Férias + 1/3 (Prop. + Venc.)</small><strong>' + brl(ferProp + ferVenc) + '</strong></div>' +
          '<div class="calc-kpi"><small>Aviso Prévio Indenizado</small><strong>' + brl(aviso) + '</strong></div>';
      }
      ["rSal","rTipo","rDias","rMeses13","rMesesFer","rFerVenc","rAviso","rFgts"].forEach(function(id){
        document.getElementById(id).addEventListener("input", calc);
        document.getElementById(id).addEventListener("change", calc);
      });
      calc();
    })();
  </script>"""
    return page_fn(
        "Calculadora de Rescisão Trabalhista CLT e Multa 40% FGTS",
        "Calcule grátis sua rescisão trabalhista CLT (saldo de salário, aviso prévio, 13º, férias + 1/3 e multa do FGTS) no Jornal De Boas.",
        body, extra_head=extra_head,
    )


def build_porcentagem_page(cfg: dict, page_fn: Callable) -> str:
    base = cfg["siteUrl"]
    schema = _app_schema(
        base, "/porcentagem.html", "Calculadora de Porcentagem, Descontos e Regra de 3",
        [
            ("Como calcular porcentagem de um valor rapidamente?",
             "Basta digitar o percentual e o valor total no primeiro bloco desta calculadora para ver na hora o resultado, o valor com desconto e o valor com acréscimo."),
            ("Como calcular o aumento ou desconto percentual entre dois preços?",
             "Use o bloco Variação Percentual informando o valor inicial e o valor final para descobrir exatamente quantos por cento subiu ou caiu."),
        ],
    )
    extra_head = f"""
  <meta name="keywords" content="calcular porcentagem, calculadora de porcentagem, quanto e porcentagem de um valor, calcular desconto percentual, aumento percentual, regra de 3 simples, calculadora regra de tres, porcentagem online gratis, Jornal De Boas" />
  <link rel="canonical" href="{base}/porcentagem.html" />
  <meta property="og:title" content="Calculadora de Porcentagem, Descontos e Regra de 3 — Jornal De Boas" />
  <meta property="og:description" content="Calcule porcentagem de um valor, descontos, aumentos percentuais e regra de 3 simples instantaneamente." />
  <script type="application/ld+json">{schema}</script>{CALC_CSS}"""

    body = """
  <section class="card" style="margin-bottom:22px">
    <div class="kicker">● Ferramenta Rápida do Dia a Dia</div>
    <h1>Calculadora de Porcentagem, Descontos &amp; Regra de 3</h1>
    <p class="lead">Resolva na hora qualquer conta de <strong>porcentagem</strong>, <strong>desconto/acréscimo</strong>, <strong>variação percentual</strong> e <strong>regra de 3 simples</strong>.</p>
  </section>

  <section class="card">
    <h2 style="margin-top:0">1. Quanto é X% de um valor? (com Desconto e Acréscimo)</h2>
    <div class="calc-grid">
      <div class="field"><label for="pPct">Porcentagem (%)</label><input id="pPct" type="number" value="15" step="0.5" /></div>
      <div class="field"><label for="pVal">Valor base</label><input id="pVal" type="number" value="200" step="10" /></div>
    </div>
    <div class="calc-out" id="pOut1"></div>
  </section>

  <section class="card sub-card">
    <h2 style="margin-top:0">2. Qual foi o aumento ou desconto percentual?</h2>
    <div class="calc-grid">
      <div class="field"><label for="vIni">Valor inicial (antes)</label><input id="vIni" type="number" value="120" step="10" /></div>
      <div class="field"><label for="vFim">Valor final (depois)</label><input id="vFim" type="number" value="150" step="10" /></div>
    </div>
    <div class="calc-out" id="pOut2"></div>
  </section>

  <section class="card sub-card">
    <h2 style="margin-top:0">3. Regra de 3 Simples</h2>
    <div class="calc-grid">
      <div class="field"><label for="rA">Se A vale...</label><input id="rA" type="number" value="100" step="1" /></div>
      <div class="field"><label for="rB">...está para B</label><input id="rB" type="number" value="250" step="1" /></div>
      <div class="field"><label for="rC">Então C vale...</label><input id="rC" type="number" value="40" step="1" /></div>
    </div>
    <div class="calc-out" id="pOut3"></div>
  </section>
  <div class="ad-slot" data-slot="middle" aria-hidden="true"></div>""" + MOD_NAV_HTML + """
  <script>
    (function(){
      function fmt(v){ return Number(v || 0).toLocaleString("pt-BR", { maximumFractionDigits: 2 }); }
      function c1(){
        var p = parseFloat(document.getElementById("pPct").value) || 0;
        var v = parseFloat(document.getElementById("pVal").value) || 0;
        var part = v * (p / 100);
        document.getElementById("pOut1").innerHTML =
          '<div class="calc-kpi"><small>' + fmt(p) + '% de ' + fmt(v) + '</small><strong style="color:var(--accent)">' + fmt(part) + '</strong></div>' +
          '<div class="calc-kpi"><small>Com desconto (-' + fmt(p) + '%)</small><strong>' + fmt(v - part) + '</strong></div>' +
          '<div class="calc-kpi"><small>Com acréscimo (+' + fmt(p) + '%)</small><strong>' + fmt(v + part) + '</strong></div>';
      }
      function c2(){
        var a = parseFloat(document.getElementById("vIni").value) || 0;
        var b = parseFloat(document.getElementById("vFim").value) || 0;
        var pct = a !== 0 ? ((b - a) / a) * 100 : 0;
        var diff = b - a;
        document.getElementById("pOut2").innerHTML =
          '<div class="calc-kpi"><small>Variação Percentual</small><strong style="color:var(--accent)">' + (pct >= 0 ? "+" : "") + pct.toFixed(2) + '%</strong></div>' +
          '<div class="calc-kpi"><small>Diferença Absoluta</small><strong>' + (diff >= 0 ? "+" : "") + fmt(diff) + '</strong></div>';
      }
      function c3(){
        var a = parseFloat(document.getElementById("rA").value) || 0;
        var b = parseFloat(document.getElementById("rB").value) || 0;
        var c = parseFloat(document.getElementById("rC").value) || 0;
        var x = a !== 0 ? (b * c) / a : 0;
        document.getElementById("pOut3").innerHTML =
          '<div class="calc-kpi"><small>Resultado (X)</small><strong style="color:var(--accent)">' + fmt(x) + '</strong></div>';
      }
      ["pPct","pVal"].forEach(function(id){ document.getElementById(id).addEventListener("input", c1); });
      ["vIni","vFim"].forEach(function(id){ document.getElementById(id).addEventListener("input", c2); });
      ["rA","rB","rC"].forEach(function(id){ document.getElementById(id).addEventListener("input", c3); });
      c1(); c2(); c3();
    })();
  </script>"""
    return page_fn(
        "Calculadora de Porcentagem, Descontos e Regra de 3 Simples",
        "Calcule porcentagem, descontos, aumento percentual e regra de 3 simples grátis no Jornal De Boas.",
        body, extra_head=extra_head,
    )


def build_combustivel_page(cfg: dict, page_fn: Callable) -> str:
    base = cfg["siteUrl"]
    schema = _app_schema(
        base, "/combustivel.html", "Calculadora Álcool ou Gasolina e Custo de Viagem",
        [
            ("Como saber se compensa abastecer com álcool ou gasolina?",
             "Divida o preço do litro do etanol pelo preço da gasolina. Em média, se o resultado for até 0,70 (70%), o etanol compensa mais; acima disso, a gasolina tende a render melhor."),
            ("Como calcular o gasto de combustível em uma viagem de carro?",
             "Informe a distância total em quilômetros, o consumo médio do carro (km/L) e o preço do combustível para saber quantos litros serão gastos e o valor total."),
        ],
    )
    extra_head = f"""
  <meta name="keywords" content="alcool ou gasolina calcular, álcool ou gasolina, etanol ou gasolina compensa, calculadora combustivel viagem, calcular gasto gasolina viagem, consumo carro km por litro, Jornal De Boas" />
  <link rel="canonical" href="{base}/combustivel.html" />
  <meta property="og:title" content="Álcool ou Gasolina? + Calculadora de Custo de Viagem — Jornal De Boas" />
  <meta property="og:description" content="Descubra na hora se vale mais abastecer com etanol ou gasolina e calcule quanto vai gastar de combustível na viagem." />
  <script type="application/ld+json">{schema}</script>{CALC_CSS}"""

    body = """
  <section class="card" style="margin-bottom:22px">
    <div class="kicker">● Economia no Posto &amp; Planejamento de Viagem</div>
    <h1>Álcool ou Gasolina? &amp; Custo de Combustível na Viagem</h1>
    <p class="lead">Descubra na hora qual combustível compensa mais no posto e calcule o <strong>gasto exato de combustível</strong> para a sua viagem.</p>
  </section>

  <section class="card">
    <h2 style="margin-top:0">⛽ Álcool (Etanol) ou Gasolina: qual vale mais a pena?</h2>
    <div class="calc-grid">
      <div class="field"><label for="gEtanol">Preço do Etanol / Álcool (R$/L)</label><input id="gEtanol" type="number" value="4.19" step="0.05" /></div>
      <div class="field"><label for="gGas">Preço da Gasolina (R$/L)</label><input id="gGas" type="number" value="6.19" step="0.05" /></div>
    </div>
    <div class="calc-out" id="gOut1"></div>
  </section>

  <section class="card sub-card">
    <h2 style="margin-top:0">🚗 Quanto vou gastar de combustível na viagem?</h2>
    <div class="calc-grid">
      <div class="field"><label for="vDist">Distância total ida e volta (km)</label><input id="vDist" type="number" value="400" step="10" /></div>
      <div class="field"><label for="vCons">Consumo médio do carro (km/L)</label><input id="vCons" type="number" value="12" step="0.5" /></div>
      <div class="field"><label for="vPreco">Preço do litro (R$)</label><input id="vPreco" type="number" value="6.19" step="0.05" /></div>
      <div class="field"><label for="vPed">Pedágios (R$)</label><input id="vPed" type="number" value="45" step="5" /></div>
    </div>
    <div class="calc-out" id="gOut2"></div>
  </section>
  <div class="ad-slot" data-slot="middle" aria-hidden="true"></div>""" + MOD_NAV_HTML + """
  <script>
    (function(){
      function brl(v){ return Number(v || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" }); }
      function c1(){
        var e = Math.max(0.01, parseFloat(document.getElementById("gEtanol").value) || 0.01);
        var g = Math.max(0.01, parseFloat(document.getElementById("gGas").value) || 0.01);
        var rel = (e / g) * 100;
        var ver = rel <= 70 ? "✅ Abasteça com ÁLCOOL (Etanol)" : "✅ Abasteça com GASOLINA";
        document.getElementById("gOut1").innerHTML =
          '<div class="calc-kpi"><small>Relação Etanol / Gasolina</small><strong>' + rel.toFixed(1) + '%</strong></div>' +
          '<div class="calc-kpi" style="grid-column:span 2"><small>Melhor Escolha</small><strong style="color:var(--accent)">' + ver + '</strong></div>';
      }
      function c2(){
        var d = Math.max(0, parseFloat(document.getElementById("vDist").value) || 0);
        var c = Math.max(0.1, parseFloat(document.getElementById("vCons").value) || 1);
        var p = Math.max(0, parseFloat(document.getElementById("vPreco").value) || 0);
        var ped = Math.max(0, parseFloat(document.getElementById("vPed").value) || 0);
        var litros = d / c, custoComb = litros * p, total = custoComb + ped;
        document.getElementById("gOut2").innerHTML =
          '<div class="calc-kpi"><small>Litros Necessários</small><strong>' + litros.toFixed(1) + ' L</strong></div>' +
          '<div class="calc-kpi"><small>Gasto com Combustível</small><strong>' + brl(custoComb) + '</strong></div>' +
          '<div class="calc-kpi"><small>Total com Pedágios</small><strong style="color:var(--accent)">' + brl(total) + '</strong></div>' +
          '<div class="calc-kpi"><small>Custo por km</small><strong>' + brl(d > 0 ? total / d : 0) + '/km</strong></div>';
      }
      ["gEtanol","gGas"].forEach(function(id){ document.getElementById(id).addEventListener("input", c1); });
      ["vDist","vCons","vPreco","vPed"].forEach(function(id){ document.getElementById(id).addEventListener("input", c2); });
      c1(); c2();
    })();
  </script>"""
    return page_fn(
        "Álcool ou Gasolina? e Calculadora de Gasto de Combustível na Viagem",
        "Descubra se compensa álcool ou gasolina no posto e calcule o custo total de combustível e pedágios da sua viagem grátis no Jornal De Boas.",
        body, extra_head=extra_head,
    )


def build_saude_page(cfg: dict, page_fn: Callable) -> str:
    base = cfg["siteUrl"]
    schema = _app_schema(
        base, "/saude.html", "Calculadora de IMC, Peso Ideal e Água Diária",
        [
            ("Como calcular o IMC (Índice de Massa Corporal)?",
             "O IMC divide o peso (em kg) pela altura ao quadrado (em metros). Valores entre 18,5 e 24,9 correspondem à faixa considerada adequada pela OMS."),
            ("Quantos litros de água devo beber por dia?",
             "A referência prática mais usada por nutricionistas é de cerca de 35 ml de água por quilo de peso corporal ao dia."),
        ],
    )
    extra_head = f"""
  <meta name="keywords" content="calcular imc, calculadora de imc, tabela imc, peso ideal, quantos litros de agua por dia, calculadora agua diaria, saude e bem estar, Jornal De Boas" />
  <link rel="canonical" href="{base}/saude.html" />
  <meta property="og:title" content="Calculadora de IMC, Peso Ideal &amp; Água por Dia — Jornal De Boas" />
  <meta property="og:description" content="Calcule grátis seu IMC (Índice de Massa Corporal), faixa de peso saudável e quantidade ideal de água por dia." />
  <script type="application/ld+json">{schema}</script>{CALC_CSS}"""

    body = """
  <section class="card" style="margin-bottom:22px">
    <div class="kicker">● Saúde &amp; Bem-Estar · Referência OMS</div>
    <h1>Calculadora de IMC, Peso Ideal &amp; Água Diária</h1>
    <p class="lead">Informe seu <strong>peso</strong> e sua <strong>altura</strong> para conferir seu IMC, a faixa de peso saudável e a meta diária de hidratação.</p>
  </section>

  <section class="card">
    <div class="calc-grid">
      <div class="field"><label for="iPeso">Peso (kg)</label><input id="iPeso" type="number" value="72" min="20" max="300" step="0.5" /></div>
      <div class="field"><label for="iAlt">Altura (cm)</label><input id="iAlt" type="number" value="172" min="100" max="240" step="1" /></div>
    </div>
    <div class="calc-out" id="iOut"></div>
    <p style="font-size:.78rem;color:var(--ink-3);margin:12px 0 0">Indicador de referência populacional (OMS). Para avaliação clínica individual, consulte um médico ou nutricionista.</p>
  </section>
  <div class="ad-slot" data-slot="middle" aria-hidden="true"></div>""" + MOD_NAV_HTML + """
  <script>
    (function(){
      function calc(){
        var p = Math.max(10, parseFloat(document.getElementById("iPeso").value) || 70);
        var cm = Math.max(80, parseFloat(document.getElementById("iAlt").value) || 170);
        var m = cm / 100;
        var imc = p / (m * m);
        var faixa = imc < 18.5 ? "Abaixo do peso" : imc < 25 ? "Peso adequado" : imc < 30 ? "Sobrepeso" : imc < 35 ? "Obesidade grau I" : imc < 40 ? "Obesidade grau II" : "Obesidade grau III";
        var minP = 18.5 * m * m, maxP = 24.9 * m * m;
        var aguaL = (p * 35) / 1000;
        document.getElementById("iOut").innerHTML =
          '<div class="calc-kpi"><small>Seu IMC</small><strong style="color:var(--accent)">' + imc.toFixed(1) + '</strong></div>' +
          '<div class="calc-kpi"><small>Classificação (OMS)</small><strong>' + faixa + '</strong></div>' +
          '<div class="calc-kpi"><small>Faixa de Peso Saudável</small><strong>' + minP.toFixed(1) + ' kg a ' + maxP.toFixed(1) + ' kg</strong></div>' +
          '<div class="calc-kpi"><small>Meta de Água por Dia</small><strong style="color:var(--accent)">' + aguaL.toFixed(2) + ' litros</strong></div>';
      }
      ["iPeso","iAlt"].forEach(function(id){ document.getElementById(id).addEventListener("input", calc); });
      calc();
    })();
  </script>"""
    return page_fn(
        "Calculadora de IMC, Peso Ideal e Água por Dia",
        "Calcule seu IMC (Índice de Massa Corporal), faixa de peso saudável e quantos litros de água beber por dia no Jornal De Boas.",
        body, extra_head=extra_head,
    )


def build_inss_mei_page(cfg: dict, page_fn: Callable) -> str:
    base = cfg["siteUrl"]
    schema = _app_schema(
        base, "/inss-mei.html", "Simulador de Aposentadoria, Tabela INSS e Calculadora MEI",
        [
            ("Qual é a idade mínima para se aposentar pelo INSS?",
             "Pela regra geral após a reforma da Previdência, a idade mínima é de 62 anos para mulheres (com 15 anos de contribuição) e 65 anos para homens (com 15 ou 20 anos de contribuição, conforme a data de filiação)."),
            ("Qual é o limite de faturamento anual do MEI?",
             "O teto vigente do MEI é de R$ 81.000,00 por ano (média de R$ 6.750,00 por mês proporcional aos meses de abertura)."),
        ],
    )
    extra_head = f"""
  <meta name="keywords" content="simulador aposentadoria, quando posso me aposentar, tabela inss 2026, calcular inss, calculadora mei, limite faturamento mei, quanto custa das mei, contribuicao inss, Jornal De Boas" />
  <link rel="canonical" href="{base}/inss-mei.html" />
  <meta property="og:title" content="Simulador de Aposentadoria, Tabela INSS &amp; Calculadora MEI — Jornal De Boas" />
  <meta property="og:description" content="Simule quanto tempo falta para sua aposentadoria pelo INSS e controle o limite anual de faturamento e o DAS do MEI." />
  <script type="application/ld+json">{schema}</script>{CALC_CSS}"""

    body = """
  <section class="card" style="margin-bottom:22px">
    <div class="kicker">● Previdência &amp; Empreendedorismo</div>
    <h1>Simulador de Aposentadoria (INSS) &amp; Controle do MEI</h1>
    <p class="lead">Veja quanto falta para a <strong>aposentadoria por idade (INSS)</strong> e acompanhe o <strong>limite de faturamento e guia DAS do MEI</strong>.</p>
  </section>

  <section class="card">
    <h2 style="margin-top:0">🏛️ Simulador Rápido de Aposentadoria (Regra Geral INSS)</h2>
    <div class="calc-grid">
      <div class="field"><label for="aSexo">Perfil</label><select id="aSexo"><option value="M">Homem (idade mínima 65 anos)</option><option value="F">Mulher (idade mínima 62 anos)</option></select></div>
      <div class="field"><label for="aIdade">Sua idade atual (anos)</label><input id="aIdade" type="number" value="38" min="16" max="80" /></div>
      <div class="field"><label for="aContrib">Tempo já contribuído (anos)</label><input id="aContrib" type="number" value="14" min="0" max="50" /></div>
    </div>
    <div class="calc-out" id="aOut"></div>
  </section>

  <section class="card sub-card">
    <h2 style="margin-top:0">🧾 Calculadora de Faturamento &amp; DAS do MEI</h2>
    <div class="calc-grid">
      <div class="field"><label for="mFat">Faturamento médio mensal (R$)</label><input id="mFat" type="number" value="5200" min="0" step="200" /></div>
      <div class="field"><label for="mMeses">Meses de atividade no ano</label><input id="mMeses" type="number" value="12" min="1" max="12" /></div>
      <div class="field"><label for="mAtiv">Atividade do MEI</label>
        <select id="mAtiv">
          <option value="76.90">Comércio / Indústria (INSS + ICMS)</option>
          <option value="80.90">Serviços (INSS + ISS)</option>
          <option value="81.90">Comércio e Serviços (INSS + ICMS + ISS)</option>
        </select>
      </div>
    </div>
    <div class="calc-out" id="mOut"></div>
  </section>
  <div class="ad-slot" data-slot="middle" aria-hidden="true"></div>""" + MOD_NAV_HTML + """
  <script>
    (function(){
      function brl(v){ return Number(v || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" }); }
      function calcApos(){
        var sexo = document.getElementById("aSexo").value;
        var idade = Math.max(16, parseInt(document.getElementById("aIdade").value, 10) || 35);
        var contrib = Math.max(0, parseInt(document.getElementById("aContrib").value, 10) || 0);
        var minIdade = sexo === "F" ? 62 : 65;
        var minContrib = 15;
        var faltamIdade = Math.max(0, minIdade - idade);
        var faltamContrib = Math.max(0, minContrib - contrib);
        var faltam = Math.max(faltamIdade, faltamContrib);
        var anoPrev = new Date().getFullYear() + faltam;
        var status = faltam === 0 ? "✅ Requisitos mínimos atingidos" : ("Faltam " + faltam + (faltam === 1 ? " ano" : " anos"));
        document.getElementById("aOut").innerHTML =
          '<div class="calc-kpi"><small>Situação Estimada</small><strong style="color:var(--accent)">' + status + '</strong></div>' +
          '<div class="calc-kpi"><small>Ano Previsto</small><strong>' + anoPrev + '</strong></div>' +
          '<div class="calc-kpi"><small>Idade na Aposentadoria</small><strong>' + (idade + faltam) + ' anos</strong></div>';
      }
      function calcMei(){
        var fat = Math.max(0, parseFloat(document.getElementById("mFat").value) || 0);
        var meses = Math.min(12, Math.max(1, parseInt(document.getElementById("mMeses").value, 10) || 12));
        var das = parseFloat(document.getElementById("mAtiv").value) || 80.90;
        var anual = fat * meses;
        var teto = 6750 * meses;
        var uso = teto > 0 ? (anual / teto) * 100 : 0;
        var sit = anual <= teto ? "✅ Dentro do limite MEI" : "⚠️ Acima do teto MEI";
        document.getElementById("mOut").innerHTML =
          '<div class="calc-kpi"><small>Faturamento no Ano</small><strong>' + brl(anual) + '</strong></div>' +
          '<div class="calc-kpi"><small>Teto Proporcional (' + meses + 'm)</small><strong>' + brl(teto) + ' (' + uso.toFixed(0) + '%)</strong></div>' +
          '<div class="calc-kpi"><small>Guia DAS Mensal Estimada</small><strong style="color:var(--accent)">' + brl(das) + '</strong></div>' +
          '<div class="calc-kpi"><small>Enquadramento</small><strong>' + sit + '</strong></div>';
      }
      ["aSexo","aIdade","aContrib"].forEach(function(id){ document.getElementById(id).addEventListener("input", calcApos); document.getElementById(id).addEventListener("change", calcApos); });
      ["mFat","mMeses","mAtiv"].forEach(function(id){ document.getElementById(id).addEventListener("input", calcMei); document.getElementById(id).addEventListener("change", calcMei); });
      calcApos(); calcMei();
    })();
  </script>"""
    return page_fn(
        "Simulador de Aposentadoria (INSS) e Calculadora de Limite e DAS do MEI",
        "Simule quanto falta para sua aposentadoria no INSS e acompanhe o limite de faturamento e guia DAS do MEI grátis no Jornal De Boas.",
        body, extra_head=extra_head,
    )
