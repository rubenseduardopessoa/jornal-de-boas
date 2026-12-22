"""
Jornal De Boas — Páginas de Utilidade Pública de Altíssima Busca no Google
==========================================================================
Gera 4 páginas evergreen de altíssimo volume de buscas e alto CPC (AdSense):
  1. /cotacoes.html    — Dólar Hoje, Euro, Libra, Bitcoin ao vivo + Conversor
  2. /ferramentas.html — Calculadoras: Salário Líquido, Milhas, Juros Compostos, Férias/13º
  3. /feriados.html    — Próximo Feriado (contagem regressiva) + Feriados 2026 e 2027
  4. /tempo.html       — Previsão do Tempo Hoje nas 27 Capitais do Brasil (ao vivo)
"""

from __future__ import annotations

import json
from typing import Callable


def build_cotacoes_page(cfg: dict, page_fn: Callable) -> str:
    base = cfg["siteUrl"]
    schema = [
        {
            "@context": "https://schema.org",
            "@type": "WebApplication",
            "name": "Dólar Hoje, Euro Hoje e Conversor de Moedas — Jornal De Boas",
            "url": f"{base}/cotacoes.html",
            "applicationCategory": "FinanceApplication",
            "operatingSystem": "All",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "BRL"},
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": "Qual a cotação do dólar hoje em reais?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Nesta página do Jornal De Boas você acompanha em tempo real a cotação do Dólar comercial hoje, Euro hoje, Libra Esterlina e Bitcoin em Reais, com conversor instantâneo gratuito.",
                    },
                },
                {
                    "@type": "Question",
                    "name": "Qual a diferença entre dólar comercial e dólar turismo?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "O dólar comercial é a referência do mercado financeiro internacional (exibida em tempo real acima). O dólar turismo inclui custos operacionais de casas de câmbio e IOF para viagens internacionais.",
                    },
                },
            ],
        },
    ]
    extra_head = f"""
  <meta name="keywords" content="dolar hoje, dólar hoje, cotacao dolar hoje, cotação dólar hoje, valor do dolar, euro hoje, cotacao euro, libra hoje, bitcoin hoje, conversor de moedas, quanto esta o dolar, dolar para real, Jornal De Boas" />
  <link rel="canonical" href="{base}/cotacoes.html" />
  <meta property="og:title" content="Dólar Hoje, Euro Hoje e Conversor de Moedas ao Vivo — Jornal De Boas" />
  <meta property="og:description" content="Veja a cotação do dólar hoje, euro, libra e bitcoin atualizada em tempo real e converta valores instantaneamente." />
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
  <style>
    .fx-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:16px;margin:20px 0}}
    .fx-card{{background:var(--surface);border:1px solid var(--border);border-radius:18px;padding:18px 20px;box-shadow:0 8px 24px -14px rgba(15,23,42,.08)}}
    .fx-code{{font-size:.76rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--accent)}}
    .fx-val{{font-family:var(--font-serif);font-size:1.95rem;font-weight:700;color:var(--ink);margin:6px 0}}
    .fx-var{{font-size:.82rem;font-weight:700}}
    .fx-up{{color:#059669}} .fx-dn{{color:#dc2626}}
    .conv-box{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px;align-items:end;margin-top:14px}}
    .conv-box input,.conv-box select{{width:100%;padding:12px 14px;border-radius:12px;border:1px solid var(--border);background:var(--bg);color:var(--ink);font:700 1rem var(--font-sans)}}
    .conv-res{{padding:16px 20px;border-radius:14px;background:rgba(5,150,105,.09);border:1px solid rgba(5,150,105,.25);font-size:1.25rem;font-weight:800;color:var(--ink);margin-top:16px}}
  </style>"""

    body = """
  <section class="card" style="margin-bottom:22px">
    <div class="kicker">● Cotação Comercial em Tempo Real · Atualização Automática</div>
    <h1>Dólar Hoje, Euro Hoje &amp; Conversor de Moedas</h1>
    <p class="lead">Acompanhe ao vivo quanto está o <strong>Dólar hoje</strong>, <strong>Euro</strong>, <strong>Libra</strong> e <strong>Bitcoin</strong> em Reais (BRL) e faça conversões instantâneas.</p>
    <div id="fxUpdated" style="font-size:.82rem;color:var(--ink-3);font-weight:600">Carregando cotações ao vivo...</div>
  </section>

  <section class="fx-grid" id="fxGrid">
    <div class="fx-card"><div class="fx-code">🇺🇸 Dólar Comercial (USD)</div><div class="fx-val" id="valUSD">...</div><div class="fx-var" id="varUSD"></div></div>
    <div class="fx-card"><div class="fx-code">🇪🇺 Euro (EUR)</div><div class="fx-val" id="valEUR">...</div><div class="fx-var" id="varEUR"></div></div>
    <div class="fx-card"><div class="fx-code">🇬🇧 Libra Esterlina (GBP)</div><div class="fx-val" id="valGBP">...</div><div class="fx-var" id="varGBP"></div></div>
    <div class="fx-card"><div class="fx-code">₿ Bitcoin (BTC)</div><div class="fx-val" id="valBTC">...</div><div class="fx-var" id="varBTC"></div></div>
  </section>

  <div class="ad-slot" data-slot="top" aria-hidden="true"></div>

  <section class="card" style="margin-top:22px">
    <h2 style="margin-top:0">🔄 Conversor Instantâneo de Moedas</h2>
    <div class="conv-box">
      <div class="field"><label for="cAmount">Valor</label><input id="cAmount" type="number" step="0.01" value="100" /></div>
      <div class="field"><label for="cFrom">Converter de</label>
        <select id="cFrom">
          <option value="USD">Dólar Americano (USD)</option>
          <option value="EUR">Euro (EUR)</option>
          <option value="GBP">Libra Esterlina (GBP)</option>
          <option value="BTC">Bitcoin (BTC)</option>
          <option value="BRL">Real Brasileiro (BRL)</option>
        </select>
      </div>
      <div class="field"><label for="cTo">Para</label>
        <select id="cTo">
          <option value="BRL">Real Brasileiro (BRL)</option>
          <option value="USD">Dólar Americano (USD)</option>
          <option value="EUR">Euro (EUR)</option>
          <option value="GBP">Libra Esterlina (GBP)</option>
          <option value="BTC">Bitcoin (BTC)</option>
        </select>
      </div>
    </div>
    <div class="conv-res" id="convOut">Calculando...</div>
    <div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:18px">
      <a class="tool-btn" href="/ferramentas.html">🧮 Calculadoras (Salário, Milhas, CDB)</a>
      <a class="tool-btn" href="/promocoes.html">✈️ Passagens Aéreas &amp; Milhas</a>
      <a class="tool-btn" href="/feriados.html">📅 Próximos Feriados</a>
      <a class="tool-btn" href="/tempo.html">☀️ Previsão do Tempo</a>
    </div>
  </section>

  <div class="ad-slot" data-slot="middle" aria-hidden="true"></div>

  <section class="card" style="margin-top:24px">
    <h2 style="margin-top:0">Perguntas frequentes sobre Dólar Hoje e Câmbio</h2>
    <p><strong>Qual a diferença entre dólar comercial e dólar turismo?</strong><br />O dólar comercial é usado em transações financeiras e serve de base para o mercado. O dólar turismo inclui custos de casas de câmbio e IOF, sendo um pouco mais alto para compras de viagem.</p>
    <p><strong>As cotações são atualizadas automaticamente?</strong><br />Sim! Os valores são consultados em tempo real sempre que você abre ou recarrega esta página.</p>
  </section>

  <script>
    (function(){
      var rates = { BRL: 1, USD: 5.5, EUR: 6.0, GBP: 7.0, BTC: 500000 };
      function fmtBRL(v, dec){ return Number(v).toLocaleString("pt-BR", { style: "currency", currency: "BRL", minimumFractionDigits: dec, maximumFractionDigits: dec }); }
      function convert(){
        var amt = parseFloat(document.getElementById("cAmount").value) || 0;
        var f = document.getElementById("cFrom").value;
        var t = document.getElementById("cTo").value;
        var inBrl = amt * (rates[f] || 1);
        var res = inBrl / (rates[t] || 1);
        var dec = t === "BTC" ? 6 : 2;
        document.getElementById("convOut").textContent = amt.toLocaleString("pt-BR") + " " + f + " = " + res.toLocaleString("pt-BR", { minimumFractionDigits: dec, maximumFractionDigits: dec }) + " " + t;
      }
      ["cAmount","cFrom","cTo"].forEach(function(id){ document.getElementById(id).addEventListener("input", convert); });

      fetch("https://economia.awesomeapi.com.br/json/last/USD-BRL,EUR-BRL,GBP-BRL,BTC-BRL")
        .then(function(r){ return r.json(); })
        .then(function(d){
          [["USD","USDBRL",2],["EUR","EURBRL",2],["GBP","GBPBRL",2],["BTC","BTCBRL",0]].forEach(function(pair){
            var k = pair[0], key = pair[1], dec = pair[2];
            if (!d[key]) return;
            var bid = parseFloat(d[key].bid);
            var pct = parseFloat(d[key].pctChange);
            rates[k] = bid;
            document.getElementById("val"+k).textContent = fmtBRL(bid, dec);
            var el = document.getElementById("var"+k);
            el.className = "fx-var " + (pct >= 0 ? "fx-up" : "fx-dn");
            el.textContent = (pct >= 0 ? "▲ +" : "▼ ") + pct.toFixed(2) + "% hoje";
          });
          document.getElementById("fxUpdated").textContent = "Atualizado em tempo real agora (" + new Date().toLocaleTimeString("pt-BR", {hour:"2-digit",minute:"2-digit"}) + ")";
          convert();
        })
        .catch(function(){
          document.getElementById("fxUpdated").textContent = "Valores de referência — recarregue para atualizar em tempo real.";
          convert();
        });
    })();
  </script>"""

    return page_fn(
        "Dólar Hoje, Euro Hoje e Conversor de Moedas ao Vivo",
        "Confira a cotação do dólar hoje, euro, libra e bitcoin em tempo real e converta moedas grátis no Jornal De Boas.",
        body,
        extra_head=extra_head,
    )


def build_ferramentas_page(cfg: dict, page_fn: Callable) -> str:
    base = cfg["siteUrl"]
    schema = [
        {
            "@context": "https://schema.org",
            "@type": "WebApplication",
            "name": "Calculadoras Gratuitas: Salário Líquido, Milhas, Juros Compostos e Férias — Jornal De Boas",
            "url": f"{base}/ferramentas.html",
            "applicationCategory": "FinanceApplication",
            "operatingSystem": "All",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "BRL"},
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": "Como calcular o salário líquido com descontos de INSS e IRRF?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Basta informar seu salário bruto e número de dependentes na Calculadora de Salário Líquido do Jornal De Boas para ver instantaneamente o desconto progressivo de INSS, Imposto de Renda e o valor líquido que cai na conta.",
                    },
                },
                {
                    "@type": "Question",
                    "name": "Como saber se vale mais a pena comprar passagem em milhas ou em dinheiro?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Na Calculadora de Milhas do Jornal De Boas você informa a quantidade de milhas pedida, as taxas e o preço em dinheiro — ela calcula o valor real do milheiro e mostra na hora qual opção economiza mais.",
                    },
                },
            ],
        },
    ]
    extra_head = f"""
  <meta name="keywords" content="calculadora salario liquido 2026, calculadora salário líquido, calcular salario liquido, calculadora inss irrf, calculadora de milhas, quanto vale 1000 milhas, calculadora juros compostos, simulador cdb poupanca, calculadora ferias, calcular ferias, calculadora decimo terceiro, Jornal De Boas" />
  <link rel="canonical" href="{base}/ferramentas.html" />
  <meta property="og:title" content="Calculadoras Gratuitas: Salário Líquido, Milhas, CDB e Férias — Jornal De Boas" />
  <meta property="og:description" content="Calcule grátis seu salário líquido (INSS e IRRF), se compensa usar milhas ou dinheiro, rendimento de juros compostos/CDB e valor de férias + 13º." />
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
  <style>
    .calc-tabs{{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:20px}}
    .calc-tab{{padding:10px 16px;border-radius:999px;border:1px solid var(--border);background:var(--surface);color:var(--ink);font:700 .86rem var(--font-sans);cursor:pointer}}
    .calc-tab.active{{background:var(--ink);color:#fff;border-color:transparent}}
    .calc-pane{{display:none}}
    .calc-pane.active{{display:block}}
    .calc-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px;margin:14px 0}}
    .calc-out{{margin-top:16px;padding:18px 20px;border-radius:16px;background:rgba(5,150,105,.08);border:1px solid rgba(5,150,105,.25);display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px}}
    .calc-kpi small{{display:block;font-size:.74rem;color:var(--ink-3);font-weight:700;text-transform:uppercase}}
    .calc-kpi strong{{font-family:var(--font-serif);font-size:1.5rem;color:var(--ink)}}
  </style>"""

    body = """
  <section class="card" style="margin-bottom:22px">
    <div class="kicker">● Ferramentas Gratuitas de Finanças, Carreira &amp; Viagens</div>
    <h1>Calculadoras Inteligentes do Jornal De Boas</h1>
    <p class="lead">Simule em segundos seu <strong>Salário Líquido (INSS + IRRF)</strong>, <strong>Milhas × Dinheiro</strong>, <strong>Juros Compostos (Poupança × CDB)</strong> e <strong>Férias + 13º Salário</strong>.</p>
  </section>

  <div class="calc-tabs" role="tablist">
    <button type="button" class="calc-tab active" data-pane="paneSal">💼 Salário Líquido</button>
    <button type="button" class="calc-tab" data-pane="paneMilhas">✈️ Milhas × Dinheiro</button>
    <button type="button" class="calc-tab" data-pane="paneJuros">📈 Juros Compostos / CDB</button>
    <button type="button" class="calc-tab" data-pane="paneFerias">🏖️ Férias &amp; 13º</button>
  </div>

  <!-- 1. SALÁRIO LÍQUIDO -->
  <section class="card calc-pane active" id="paneSal">
    <h2 style="margin-top:0">💼 Calculadora de Salário Líquido (INSS + IRRF)</h2>
    <p>Ideal para conferir quanto cai líquido no salário de um cargo ou <strong>concurso público</strong>:</p>
    <div class="calc-grid">
      <div class="field"><label for="sBruto">Salário Bruto (R$)</label><input id="sBruto" type="number" value="8500" step="100" /></div>
      <div class="field"><label for="sDep">Dependentes</label><input id="sDep" type="number" value="0" min="0" max="15" /></div>
      <div class="field"><label for="sOutros">Outros descontos (R$)</label><input id="sOutros" type="number" value="0" min="0" step="50" /></div>
    </div>
    <div class="calc-out" id="outSal"></div>
    <div style="margin-top:14px;display:flex;flex-wrap:wrap;gap:10px">
      <a class="tool-btn" href="/concursos.html">🏛️ Ver Concursos Abertos nessa faixa salarial ↗</a>
      <a class="tool-btn" href="https://afiliado.grancursosonline.com.br/?utm_source=mais&amp;utm_medium=jornaldeboas&amp;m_token=e2a7b22bc35dd665b7c370cab77acf4f" target="_blank" rel="noopener sponsored">🎓 Preparatório Gran Cursos Online ↗</a>
    </div>
  </section>

  <!-- 2. MILHAS X DINHEIRO -->
  <section class="card calc-pane" id="paneMilhas">
    <h2 style="margin-top:0">✈️ Calculadora de Milhas × Dinheiro</h2>
    <p>Descubra na hora se compensa emitir sua passagem com milhas (Smiles, Latam Pass, Azul) ou pagar em reais:</p>
    <div class="calc-grid">
      <div class="field"><label for="mQtd">Quantidade de milhas</label><input id="mQtd" type="number" value="25000" step="1000" /></div>
      <div class="field"><label for="mCusto">Valor do milheiro (R$ / 1.000 milhas)</label><input id="mCusto" type="number" value="24" step="1" /></div>
      <div class="field"><label for="mTaxas">Taxas de embarque (R$)</label><input id="mTaxas" type="number" value="95" step="10" /></div>
      <div class="field"><label for="mDinheiro">Preço da passagem em dinheiro (R$)</label><input id="mDinheiro" type="number" value="980" step="20" /></div>
    </div>
    <div class="calc-out" id="outMilhas"></div>
    <div style="margin-top:14px"><a class="tool-btn" href="/promocoes.html">🏷️ Ver Promoções de Milhas &amp; Passagens Hoje ↗</a></div>
  </section>

  <!-- 3. JUROS COMPOSTOS / CDB -->
  <section class="card calc-pane" id="paneJuros">
    <h2 style="margin-top:0">📈 Simulador de Juros Compostos (Poupança × CDB / Tesouro Selic)</h2>
    <div class="calc-grid">
      <div class="field"><label for="jIni">Valor inicial (R$)</label><input id="jIni" type="number" value="5000" step="500" /></div>
      <div class="field"><label for="jMes">Aporte mensal (R$)</label><input id="jMes" type="number" value="500" step="100" /></div>
      <div class="field"><label for="jTaxa">Taxa anual CDB/Selic (%)</label><input id="jTaxa" type="number" value="13.5" step="0.25" /></div>
      <div class="field"><label for="jAnos">Prazo (anos)</label><input id="jAnos" type="number" value="5" min="1" max="40" /></div>
    </div>
    <div class="calc-out" id="outJuros"></div>
  </section>

  <!-- 4. FÉRIAS E 13º -->
  <section class="card calc-pane" id="paneFerias">
    <h2 style="margin-top:0">🏖️ Calculadora de Férias (+ 1/3 Constitucional) &amp; 13º Salário</h2>
    <div class="calc-grid">
      <div class="field"><label for="fSal">Salário Bruto (R$)</label><input id="fSal" type="number" value="4500" step="100" /></div>
      <div class="field"><label for="fDias">Dias de férias</label><input id="fDias" type="number" value="30" min="5" max="30" /></div>
      <div class="field"><label for="fAbono">Vender 10 dias (Abono Pecuniário)?</label>
        <select id="fAbono"><option value="0">Não</option><option value="1">Sim (vender 10 dias)</option></select>
      </div>
      <div class="field"><label for="fMeses">Meses trabalhados no ano (p/ 13º)</label><input id="fMeses" type="number" value="12" min="1" max="12" /></div>
    </div>
    <div class="calc-out" id="outFerias"></div>
  </section>

  <div class="ad-slot" data-slot="middle" aria-hidden="true"></div>

  <section class="card" style="margin-top:24px">
    <div style="display:flex;flex-wrap:wrap;gap:10px">
      <a class="tool-btn" href="/cotacoes.html">💵 Dólar &amp; Euro Hoje</a>
      <a class="tool-btn" href="/feriados.html">📅 Próximos Feriados</a>
      <a class="tool-btn" href="/tempo.html">☀️ Previsão do Tempo</a>
      <a class="tool-btn" href="/concursos.html">🏛️ Concursos Abertos</a>
      <a class="tool-btn" href="/promocoes.html">🏷️ Promoções &amp; Milhas</a>
    </div>
  </section>

  <script>
    (function(){
      function brl(v){ return Number(v || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" }); }

      document.querySelectorAll(".calc-tab").forEach(function(btn){
        btn.addEventListener("click", function(){
          document.querySelectorAll(".calc-tab").forEach(function(b){ b.classList.remove("active"); });
          document.querySelectorAll(".calc-pane").forEach(function(p){ p.classList.remove("active"); });
          btn.classList.add("active");
          document.getElementById(btn.dataset.pane).classList.add("active");
        });
      });

      // 1. Salário Líquido (INSS progressivo + IRRF)
      function calcSal(){
        var bruto = Math.max(0, parseFloat(document.getElementById("sBruto").value) || 0);
        var dep = Math.max(0, parseInt(document.getElementById("sDep").value, 10) || 0);
        var outros = Math.max(0, parseFloat(document.getElementById("sOutros").value) || 0);
        var faixas = [[1518, 0.075], [2793.88, 0.09], [4190.83, 0.12], [8157.41, 0.14]];
        var inss = 0, prev = 0;
        for (var i = 0; i < faixas.length; i++) {
          if (bruto > prev) {
            var base = Math.min(bruto, faixas[i][0]) - prev;
            inss += base * faixas[i][1];
            prev = faixas[i][0];
          }
        }
        var baseIR = Math.max(0, bruto - inss - dep * 189.59);
        var ir = 0;
        if (baseIR > 4664.68) ir = baseIR * 0.275 - 896.00;
        else if (baseIR > 3751.05) ir = baseIR * 0.225 - 662.77;
        else if (baseIR > 2826.65) ir = baseIR * 0.15 - 381.44;
        else if (baseIR > 2259.20) ir = baseIR * 0.075 - 169.44;
        ir = Math.max(0, ir);
        var liq = Math.max(0, bruto - inss - ir - outros);
        document.getElementById("outSal").innerHTML =
          '<div class="calc-kpi"><small>Salário Líquido Estimado</small><strong style="color:var(--accent)">' + brl(liq) + '</strong></div>' +
          '<div class="calc-kpi"><small>Desconto INSS</small><strong>' + brl(inss) + '</strong></div>' +
          '<div class="calc-kpi"><small>Desconto IRRF</small><strong>' + brl(ir) + '</strong></div>' +
          '<div class="calc-kpi"><small>Total Descontos</small><strong>' + brl(inss + ir + outros) + '</strong></div>';
      }
      ["sBruto","sDep","sOutros"].forEach(function(id){ document.getElementById(id).addEventListener("input", calcSal); });
      calcSal();

      // 2. Milhas x Dinheiro
      function calcMilhas(){
        var qtd = Math.max(0, parseFloat(document.getElementById("mQtd").value) || 0);
        var custo = Math.max(0, parseFloat(document.getElementById("mCusto").value) || 0);
        var taxas = Math.max(0, parseFloat(document.getElementById("mTaxas").value) || 0);
        var din = Math.max(0, parseFloat(document.getElementById("mDinheiro").value) || 0);
        var totalMilhas = (qtd / 1000) * custo + taxas;
        var diff = din - totalMilhas;
        var veredito = diff > 0 ? "✅ Vale MILHAS (economia de " + brl(diff) + ")" : "💳 Vale DINHEIRO (economia de " + brl(-diff) + ")";
        document.getElementById("outMilhas").innerHTML =
          '<div class="calc-kpi"><small>Custo Total em Milhas</small><strong>' + brl(totalMilhas) + '</strong></div>' +
          '<div class="calc-kpi"><small>Preço em Dinheiro</small><strong>' + brl(din) + '</strong></div>' +
          '<div class="calc-kpi" style="grid-column:1/-1"><small>Veredito</small><strong style="color:var(--accent);font-size:1.25rem">' + veredito + '</strong></div>';
      }
      ["mQtd","mCusto","mTaxas","mDinheiro"].forEach(function(id){ document.getElementById(id).addEventListener("input", calcMilhas); });
      calcMilhas();

      // 3. Juros Compostos
      function calcJuros(){
        var ini = Math.max(0, parseFloat(document.getElementById("jIni").value) || 0);
        var mes = Math.max(0, parseFloat(document.getElementById("jMes").value) || 0);
        var taxaA = Math.max(0, parseFloat(document.getElementById("jTaxa").value) || 0) / 100;
        var anos = Math.max(1, parseInt(document.getElementById("jAnos").value, 10) || 1);
        var n = anos * 12;
        var rCdb = Math.pow(1 + taxaA, 1/12) - 1;
        var rPoup = Math.pow(1 + 0.0617, 1/12) - 1;
        function fv(r){ return ini * Math.pow(1 + r, n) + mes * ((Math.pow(1 + r, n) - 1) / (r || 1)); }
        var totalInv = ini + mes * n;
        var brutoCdb = fv(rCdb);
        var liqCdb = totalInv + (brutoCdb - totalInv) * 0.85; // IR 15% acima de 2 anos
        var poup = fv(rPoup);
        document.getElementById("outJuros").innerHTML =
          '<div class="calc-kpi"><small>Total Investido</small><strong>' + brl(totalInv) + '</strong></div>' +
          '<div class="calc-kpi"><small>CDB/Selic Líquido</small><strong style="color:var(--accent)">' + brl(liqCdb) + '</strong></div>' +
          '<div class="calc-kpi"><small>Na Poupança</small><strong>' + brl(poup) + '</strong></div>' +
          '<div class="calc-kpi"><small>Ganho Extra no CDB</small><strong>+' + brl(Math.max(0, liqCdb - poup)) + '</strong></div>';
      }
      ["jIni","jMes","jTaxa","jAnos"].forEach(function(id){ document.getElementById(id).addEventListener("input", calcJuros); });
      calcJuros();

      // 4. Férias & 13º
      function calcFerias(){
        var sal = Math.max(0, parseFloat(document.getElementById("fSal").value) || 0);
        var dias = Math.min(30, Math.max(5, parseInt(document.getElementById("fDias").value, 10) || 30));
        var abono = document.getElementById("fAbono").value === "1";
        var meses = Math.min(12, Math.max(1, parseInt(document.getElementById("fMeses").value, 10) || 12));
        var baseFerias = (sal / 30) * dias;
        var terco = baseFerias / 3;
        var valAbono = abono ? ((sal / 30) * 10) * 1.3333 : 0;
        var totalFeriasBruto = baseFerias + terco + valAbono;
        var decimoBruto = (sal / 12) * meses;
        document.getElementById("outFerias").innerHTML =
          '<div class="calc-kpi"><small>Férias + 1/3 (Bruto)</small><strong style="color:var(--accent)">' + brl(totalFeriasBruto) + '</strong></div>' +
          '<div class="calc-kpi"><small>Apenas 1/3 Constitucional</small><strong>' + brl(terco) + '</strong></div>' +
          '<div class="calc-kpi"><small>13º Salário Proporcional (Bruto)</small><strong>' + brl(decimoBruto) + '</strong></div>';
      }
      ["fSal","fDias","fAbono","fMeses"].forEach(function(id){ document.getElementById(id).addEventListener("input", calcFerias); });
      calcFerias();
    })();
  </script>"""

    return page_fn(
        "Calculadoras Gratuitas: Salário Líquido, Milhas, Juros Compostos e Férias",
        "Calcule grátis seu salário líquido (INSS e IRRF), milhas vs dinheiro, juros compostos (Poupança vs CDB/Selic) e férias + 13º no Jornal De Boas.",
        body,
        extra_head=extra_head,
    )


def build_feriados_page(cfg: dict, page_fn: Callable) -> str:
    base = cfg["siteUrl"]
    schema = [
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": "Qual é o próximo feriado nacional no Brasil?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Nesta página do Jornal De Boas você vê a contagem regressiva ao vivo para o próximo feriado nacional e a lista completa de feriados prolongados de 2026 e 2027.",
                    },
                }
            ],
        }
    ]
    extra_head = f"""
  <meta name="keywords" content="proximo feriado, próximo feriado, feriados 2026, feriados 2027, feriados nacionais 2026, feriados nacionais 2027, feriados prolongados, quantos dias faltam para o proximo feriado, calendario feriados brasil, Jornal De Boas" />
  <link rel="canonical" href="{base}/feriados.html" />
  <meta property="og:title" content="Próximo Feriado &amp; Calendário de Feriados Prolongados 2026 e 2027 — Jornal De Boas" />
  <meta property="og:description" content="Veja quantos dias faltam para o próximo feriado nacional e todos os feriadões prolongados de 2026 e 2027 no Brasil." />
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
  <style>
    .next-hol{{background:linear-gradient(125deg,rgba(5,150,105,.12),rgba(2,132,199,.10));border:1px solid rgba(5,150,105,.28);border-radius:20px;padding:24px;margin-bottom:24px}}
    .hol-table{{width:100%;border-collapse:collapse;margin-top:14px}}
    .hol-table th,.hol-table td{{text-align:left;padding:12px 10px;border-bottom:1px solid var(--border);font-size:.94rem}}
    .hol-table th{{font-size:.76rem;text-transform:uppercase;letter-spacing:.08em;color:var(--ink-3)}}
    .hol-badge{{display:inline-block;padding:3px 10px;border-radius:999px;font-size:.72rem;font-weight:800;background:rgba(5,150,105,.14);color:var(--accent)}}
  </style>"""

    body = """
  <section class="next-hol">
    <div class="kicker">● Contagem Regressiva ao Vivo · Feriados Nacionais</div>
    <h1 id="nextHolTitle" style="margin-bottom:8px">Próximo Feriado Nacional no Brasil</h1>
    <p class="lead" id="nextHolSub" style="margin-bottom:14px">Calculando quantos dias faltam...</p>
    <div style="display:flex;flex-wrap:wrap;gap:10px">
      <a class="btn" href="/promocoes.html">✈️ Ver Promoções de Passagens &amp; Pacotes</a>
      <a class="tool-btn" href="/entretenimento.html">🎭 Shows &amp; Cultura no Feriado</a>
      <a class="tool-btn" href="/tempo.html">☀️ Previsão do Tempo</a>
    </div>
  </section>

  <div class="ad-slot" data-slot="top" aria-hidden="true"></div>

  <section class="card" style="margin-top:22px">
    <h2 style="margin-top:0">📅 Calendário Completo de Feriados Nacionais (2026 &amp; 2027)</h2>
    <p>Feriados que caem na <strong>segunda, terça, quinta ou sexta-feira</strong> aparecem marcados como <strong>Feriadão / Ponte</strong> para você planejar viagens e descansos com antecedência.</p>
    <table class="hol-table">
      <thead><tr><th>Data</th><th>Dia da Semana</th><th>Feriado Nacional</th><th>Destaque</th></tr></thead>
      <tbody id="holBody"></tbody>
    </table>
  </section>

  <div class="ad-slot" data-slot="middle" aria-hidden="true"></div>

  <script>
    (function(){
      var HOL = [
        ["2026-12-25","Natal"],
        ["2027-01-01","Confraternização Universal (Ano Novo)"],
        ["2027-02-09","Carnaval (Ponto Facultativo)"],
        ["2027-03-26","Sexta-feira Santa (Paixão de Cristo)"],
        ["2027-04-21","Tiradentes"],
        ["2027-05-01","Dia do Trabalho"],
        ["2027-05-27","Corpus Christi (Ponto Facultativo)"],
        ["2027-09-07","Independência do Brasil"],
        ["2027-10-12","Nossa Senhora Aparecida"],
        ["2027-11-02","Finados"],
        ["2027-11-15","Proclamação da República"],
        ["2027-11-20","Dia Nacional da Consciência Negra"],
        ["2027-12-25","Natal"]
      ];
      var now = new Date();
      var today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
      var daysPt = ["Domingo","Segunda-feira","Terça-feira","Quarta-feira","Quinta-feira","Sexta-feira","Sábado"];
      var nextFound = null;
      var rows = [];

      HOL.forEach(function(h){
        var p = h[0].split("-");
        var dt = new Date(parseInt(p[0],10), parseInt(p[1],10)-1, parseInt(p[2],10));
        if (dt < today) return;
        var diff = Math.round((dt - today) / 86400000);
        if (!nextFound) nextFound = { name: h[1], dt: dt, diff: diff };
        var wd = dt.getDay();
        var isLong = (wd === 1 || wd === 2 || wd === 4 || wd === 5);
        rows.push("<tr><td><strong>" + p[2] + "/" + p[1] + "/" + p[0] + "</strong></td><td>" + daysPt[wd] + "</td><td>" + h[1] + "</td><td>" + (isLong ? '<span class="hol-badge">✨ Feriadão / Ponte</span>' : "—") + "</td></tr>");
      });

      document.getElementById("holBody").innerHTML = rows.join("");
      if (nextFound) {
        var dtStr = nextFound.dt.toLocaleDateString("pt-BR", { weekday: "long", day: "numeric", month: "long", year: "numeric" });
        document.getElementById("nextHolTitle").textContent = nextFound.diff === 0
          ? "Hoje é " + nextFound.name + "!"
          : "Faltam " + nextFound.diff + (nextFound.diff === 1 ? " dia" : " dias") + " para " + nextFound.name;
        document.getElementById("nextHolSub").textContent = "Data: " + dtStr + ".";
      }
    })();
  </script>"""

    return page_fn(
        "Próximo Feriado & Calendário de Feriados Prolongados 2026 e 2027",
        "Veja quantos dias faltam para o próximo feriado nacional no Brasil e planeje os feriadões prolongados de 2026 e 2027.",
        body,
        extra_head=extra_head,
    )


def build_tempo_page(cfg: dict, page_fn: Callable) -> str:
    base = cfg["siteUrl"]
    schema = [
        {
            "@context": "https://schema.org",
            "@type": "WebApplication",
            "name": "Previsão do Tempo Hoje nas 27 Capitais do Brasil — Jornal De Boas",
            "url": f"{base}/tempo.html",
            "applicationCategory": "WeatherApplication",
            "operatingSystem": "All",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "BRL"},
        }
    ]
    extra_head = f"""
  <meta name="keywords" content="previsao do tempo hoje, previsão do tempo hoje, clima hoje, tempo agora sao paulo, tempo agora rio de janeiro, previsao do tempo brasilia, temperatura hoje, chuva hoje, meteorologia brasil, Jornal De Boas" />
  <link rel="canonical" href="{base}/tempo.html" />
  <meta property="og:title" content="Previsão do Tempo Hoje nas Capitais do Brasil (Ao Vivo) — Jornal De Boas" />
  <meta property="og:description" content="Consulte a temperatura agora e a previsão do tempo para os próximos 5 dias em todas as 27 capitais do Brasil ou na sua localização." />
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
  <style>
    .wx-bar{{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:16px 0 22px}}
    .wx-bar select{{flex:1 1 260px;padding:12px 14px;border-radius:12px;border:1px solid var(--border);background:var(--surface);color:var(--ink);font:700 .95rem var(--font-sans)}}
    .wx-now{{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:18px;padding:24px;border-radius:20px;background:linear-gradient(125deg,rgba(2,132,199,.12),rgba(5,150,105,.10));border:1px solid rgba(2,132,199,.25);margin-bottom:22px}}
    .wx-temp{{font-family:var(--font-serif);font-size:clamp(2.4rem,4vw,3.4rem);font-weight:700;color:var(--ink);line-height:1}}
    .wx-days{{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px}}
    .wx-day{{background:var(--surface);border:1px solid var(--border);border-radius:16px;padding:14px;text-align:center}}
  </style>"""

    body = """
  <section class="card" style="margin-bottom:22px">
    <div class="kicker">● Meteorologia ao Vivo · 27 Capitais + Sua Localização</div>
    <h1>Previsão do Tempo Hoje no Brasil</h1>
    <p class="lead">Veja a temperatura agora, sensação térmica, vento e a previsão completa para os próximos 5 dias.</p>
    <div class="wx-bar">
      <select id="wxCity" aria-label="Escolha a capital"></select>
      <button type="button" class="btn" id="wxGeo">📍 Usar minha localização</button>
    </div>
  </section>

  <section class="wx-now" id="wxNow">
    <div>
      <div style="font-size:.82rem;font-weight:800;text-transform:uppercase;color:var(--accent)" id="wxCityTitle">Carregando...</div>
      <div class="wx-temp" id="wxTemp">--°C</div>
      <div style="font-size:.98rem;color:var(--ink-2);margin-top:6px" id="wxCond">Buscando dados meteorológicos ao vivo...</div>
    </div>
    <div style="font-size:.9rem;color:var(--ink-2)" id="wxExtra"></div>
  </section>

  <section class="wx-days" id="wxDays"></section>

  <div class="ad-slot" data-slot="middle" aria-hidden="true"></div>

  <section class="card" style="margin-top:24px">
    <div style="display:flex;flex-wrap:wrap;gap:10px">
      <a class="tool-btn" href="/cotacoes.html">💵 Dólar &amp; Euro Hoje</a>
      <a class="tool-btn" href="/ferramentas.html">🧮 Calculadoras Grátis</a>
      <a class="tool-btn" href="/feriados.html">📅 Próximos Feriados</a>
      <a class="tool-btn" href="/entretenimento.html">🎭 Shows &amp; Cultura</a>
    </div>
  </section>

  <script>
    (function(){
      var CAPITALS = [
        ["São Paulo (SP)",-23.5505,-46.6333],["Rio de Janeiro (RJ)",-22.9068,-43.1729],["Brasília (DF)",-15.7939,-47.8828],
        ["Belo Horizonte (MG)",-19.9167,-43.9345],["Curitiba (PR)",-25.4284,-49.2733],["Porto Alegre (RS)",-30.0346,-51.2177],
        ["Salvador (BA)",-12.9714,-38.5014],["Recife (PE)",-8.0476,-34.8770],["Fortaleza (CE)",-3.7172,-38.5433],
        ["Florianópolis (SC)",-27.5954,-48.5480],["Goiânia (GO)",-16.6869,-49.2648],["Manaus (AM)",-3.1190,-60.0217],
        ["Belém (PA)",-1.4558,-48.4902],["Vitória (ES)",-20.3155,-40.3128],["Campinas / Interior SP",-22.9099,-47.0626],
        ["João Pessoa (PB)",-7.1195,-34.8450],["Natal (RN)",-5.7945,-35.2110],["Maceió (AL)",-9.6658,-35.7353],
        ["Aracaju (SE)",-10.9472,-37.0731],["São Luís (MA)",-2.5307,-44.3068],["Teresina (PI)",-5.0920,-42.8038],
        ["Cuiabá (MT)",-15.6014,-56.0979],["Campo Grande (MS)",-20.4697,-54.6201],["Palmas (TO)",-10.1840,-48.3336],
        ["Porto Velho (RO)",-8.7612,-63.9004],["Rio Branco (AC)",-9.9754,-67.8249],["Macapá (AP)",0.0349,-51.0694],
        ["Boa Vista (RR)",2.8235,-60.6758]
      ];
      var sel = document.getElementById("wxCity");
      sel.innerHTML = CAPITALS.map(function(c, i){ return '<option value="' + i + '">' + c[0] + '</option>'; }).join("");

      function wmoDesc(c){
        if (c === 0) return "☀️ Céu limpo";
        if (c <= 3) return "⛅ Parcialmente nublado";
        if (c <= 48) return "🌫️ Neblina";
        if (c <= 67) return "🌧️ Chuva";
        if (c <= 82) return "🌦️ Pancadas de chuva";
        return "⛈️ Tempestade";
      }

      function loadWx(name, lat, lon){
        document.getElementById("wxCityTitle").textContent = name;
        fetch("https://api.open-meteo.com/v1/forecast?latitude=" + lat + "&longitude=" + lon + "&current=temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max&timezone=America%2FSao_Paulo&forecast_days=5")
          .then(function(r){ return r.json(); })
          .then(function(d){
            var cur = d.current;
            document.getElementById("wxTemp").textContent = Math.round(cur.temperature_2m) + "°C";
            document.getElementById("wxCond").textContent = wmoDesc(cur.weather_code);
            document.getElementById("wxExtra").innerHTML =
              "Sensação: <strong>" + Math.round(cur.apparent_temperature) + "°C</strong><br/>" +
              "Umidade: <strong>" + cur.relative_humidity_2m + "%</strong><br/>" +
              "Vento: <strong>" + Math.round(cur.wind_speed_10m) + " km/h</strong>";
            var days = d.daily;
            document.getElementById("wxDays").innerHTML = days.time.map(function(t, i){
              var p = t.split("-");
              var dt = new Date(parseInt(p[0],10), parseInt(p[1],10)-1, parseInt(p[2],10));
              var wd = dt.toLocaleDateString("pt-BR", { weekday: "short", day: "numeric", month: "short" });
              return '<div class="wx-day"><div style="font-size:.76rem;font-weight:800;color:var(--ink-3);text-transform:uppercase">' + wd + '</div>' +
                '<div style="font-size:1.15rem;margin:8px 0">' + wmoDesc(days.weather_code[i]) + '</div>' +
                '<div style="font-weight:800">' + Math.round(days.temperature_2m_max[i]) + '° / <span style="color:var(--ink-3)">' + Math.round(days.temperature_2m_min[i]) + '°</span></div>' +
                '<div style="font-size:.76rem;color:var(--accent);margin-top:4px">💧 ' + (days.precipitation_probability_max[i] || 0) + '% chuva</div></div>';
            }).join("");
          });
      }

      sel.addEventListener("change", function(){
        var c = CAPITALS[parseInt(sel.value, 10)] || CAPITALS[0];
        loadWx(c[0], c[1], c[2]);
      });
      document.getElementById("wxGeo").addEventListener("click", function(){
        if (!navigator.geolocation) return;
        navigator.geolocation.getCurrentPosition(function(pos){
          loadWx("Sua Localização Atual", pos.coords.latitude.toFixed(4), pos.coords.longitude.toFixed(4));
        });
      });
      loadWx(CAPITALS[0][0], CAPITALS[0][1], CAPITALS[0][2]);
    })();
  </script>"""

    return page_fn(
        "Previsão do Tempo Hoje nas Capitais do Brasil (Ao Vivo)",
        "Consulte a previsão do tempo hoje, temperatura agora e chance de chuva em todas as capitais do Brasil ao vivo no Jornal De Boas.",
        body,
        extra_head=extra_head,
    )
