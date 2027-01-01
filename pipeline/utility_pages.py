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
            "name": "Calculadoras Gratuitas: Salário Líquido, Empréstimos SAC e Price, Taxa de Juros, Milhas e Férias — Jornal De Boas",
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
                    "name": "Qual a diferença entre Tabela SAC e Tabela Price no financiamento?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Na Tabela Price todas as parcelas são fixas do início ao fim. Na Tabela SAC a amortização é constante, então a primeira parcela começa mais alta e vai diminuindo todo mês, gerando menos juros pagos no total.",
                    },
                },
                {
                    "@type": "Question",
                    "name": "Como descobrir a taxa de juros real de um empréstimo pelo valor da parcela?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Basta informar o valor emprestado, a quantidade de parcelas e o valor da parcela mensal na aba Descobrir Taxa de Juros do Jornal De Boas para obter imediatamente a taxa real ao mês (% a.m.) e ao ano (% a.a.).",
                    },
                },
                {
                    "@type": "Question",
                    "name": "Como fazer atualização de valores e correção monetária pela Selic, IPCA ou IGP-M?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Na calculadora de Atualização e Correção Monetária do Jornal De Boas você escolhe o índice oficial (Selic, IPCA, IGP-M ou CDI), informa o valor original e o período inicial e final para calcular a correção usando as séries oficiais do Banco Central do Brasil.",
                    },
                },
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
  <meta name="keywords" content="calculadora salario liquido 2026, atualizacao de valores, atualização de valores, correcao monetaria, correção monetária, corrigir valor pela selic, atualizar valor pelo ipca, atualizar valor igpm, calculadora correcao monetaria banco central, simulador de emprestimo, simulador de empréstimo, simulador de financiamento, tabela sac e price, calculo de taxa de juros, cálculo de taxa de juros, descobrir taxa de juros emprestimo, calculadora inss irrf, calculadora de milhas, calculadora juros compostos, simulador cdb poupanca, calculadora ferias, Jornal De Boas" />
  <link rel="canonical" href="{base}/ferramentas.html" />
  <meta property="og:title" content="Calculadoras: Salário Líquido, Empréstimos (SAC/Price), Correção Monetária (Selic/IPCA) e Milhas — Jornal De Boas" />
  <meta property="og:description" content="Faça atualização de valores e correção monetária (Selic, IPCA, IGP-M, CDI), simule empréstimos SAC/Price, descubra taxa de juros real e calcule salário líquido grátis." />
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
  <style>
    .calc-tabs{{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:20px}}
    .calc-tab{{padding:10px 16px;border-radius:999px;border:1px solid var(--border);background:var(--surface);color:var(--ink);font:700 .86rem var(--font-sans);cursor:pointer}}
    .calc-tab.active{{background:var(--ink);color:var(--bg);border-color:transparent}}
    .calc-pane{{display:none}}
    .calc-pane.active{{display:block}}
    .calc-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;margin:14px 0}}
    .calc-out{{margin-top:16px;padding:18px 20px;border-radius:16px;background:rgba(5,150,105,.08);border:1px solid rgba(5,150,105,.25);display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px}}
    .calc-kpi small{{display:block;font-size:.74rem;color:var(--ink-3);font-weight:700;text-transform:uppercase}}
    .calc-kpi strong{{font-family:var(--font-serif);font-size:1.45rem;color:var(--ink)}}
    .amort-wrap{{margin-top:16px;overflow-x:auto;border:1px solid var(--border);border-radius:14px;max-height:360px;overflow-y:auto}}
    .amort-tbl{{width:100%;border-collapse:collapse;font-size:.82rem}}
    .amort-tbl th{{position:sticky;top:0;background:var(--bg);padding:9px 10px;text-align:right;font-weight:800;color:var(--ink-3);border-bottom:1px solid var(--border)}}
    .amort-tbl th:first-child,.amort-tbl td:first-child{{text-align:center}}
    .amort-tbl td{{padding:8px 10px;text-align:right;border-bottom:1px solid var(--border);color:var(--ink-2)}}
    .rate-alert{{margin-top:12px;padding:12px 15px;border-radius:12px;font-size:.86rem;font-weight:600;background:rgba(217,119,6,.12);border:1px solid rgba(217,119,6,.3);color:var(--ink)}}
  </style>"""

    body = """
  <section class="card" style="margin-bottom:22px">
    <div class="kicker">● Central de Cálculos, Finanças &amp; Atualizações Monetárias</div>
    <h1>Central de Cálculos &amp; Finanças do Jornal De Boas</h1>
    <p class="lead">Escolha o módulo que você precisa abaixo — cada calculadora abre em sua própria tela limpa, sem poluição visual e 100% gratuita.</p>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin-top:16px">
      <a class="rel-card" style="padding:16px" href="/emprestimos.html"><div style="padding:0"><span>Financiamentos</span><strong>🏦 Empréstimos (SAC &amp; Price) + Taxa de Juros</strong></div></a>
      <a class="rel-card" style="padding:16px" href="/correcao-monetaria.html"><div style="padding:0"><span>Banco Central</span><strong>📊 Atualização de Valores (Selic, IPCA, IGP-M)</strong></div></a>
      <a class="rel-card" style="padding:16px" href="/rescisao.html"><div style="padding:0"><span>Trabalhista CLT</span><strong>📄 Rescisão Trabalhista &amp; Multa 40% FGTS</strong></div></a>
      <a class="rel-card" style="padding:16px" href="/inss-mei.html"><div style="padding:0"><span>Previdência &amp; PJ</span><strong>🏛️ Aposentadoria (INSS) &amp; Controle MEI</strong></div></a>
      <a class="rel-card" style="padding:16px" href="/porcentagem.html"><div style="padding:0"><span>Dia a Dia</span><strong>% Porcentagem, Descontos &amp; Regra de 3</strong></div></a>
      <a class="rel-card" style="padding:16px" href="/combustivel.html"><div style="padding:0"><span>Economia</span><strong>⛽ Álcool ou Gasolina &amp; Custo de Viagem</strong></div></a>
      <a class="rel-card" style="padding:16px" href="/saude.html"><div style="padding:0"><span>Bem-Estar</span><strong>💚 IMC, Peso Ideal &amp; Água Diária</strong></div></a>
      <a class="rel-card" style="padding:16px" href="/cotacoes.html"><div style="padding:0"><span>Câmbio ao Vivo</span><strong>💵 Dólar, Euro, Libra &amp; Bitcoin Hoje</strong></div></a>
    </div>
  </section>

  <h2 style="margin:0 0 12px;font-size:1.15rem">⚡ Cálculos Rápidos na Hora</h2>
  <div class="calc-tabs" role="tablist">
    <button type="button" class="calc-tab active" data-pane="paneSal">💼 Salário &amp; Descontos</button>
    <button type="button" class="calc-tab" data-pane="paneEmp">🏦 Empréstimo (SAC &amp; Price)</button>
    <button type="button" class="calc-tab" data-pane="paneTaxa">🔎 Descobrir Taxa de Juros</button>
    <button type="button" class="calc-tab" data-pane="paneCorr">📊 Corrigir Valor (Selic / IPCA)</button>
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

  <!-- 2. EMPRÉSTIMO & FINANCIAMENTO (SAC / PRICE) -->
  <section class="card calc-pane" id="paneEmp">
    <h2 style="margin-top:0">🏦 Simulador de Empréstimo &amp; Financiamento (Tabela SAC e Price)</h2>
    <p>Informe o <strong>valor financiado</strong>, o <strong>prazo</strong> e a <strong>taxa de juros</strong> para ver as parcelas, o total de juros e comparar <strong>SAC × Price</strong> na hora:</p>
    <div class="calc-grid">
      <div class="field"><label for="eValor">Valor do empréstimo / financiamento (R$)</label><input id="eValor" type="number" value="50000" min="100" step="500" /></div>
      <div class="field"><label for="ePrazo">Prazo</label><input id="ePrazo" type="number" value="48" min="1" max="420" step="1" /></div>
      <div class="field"><label for="ePrazoUn">Unidade do prazo</label>
        <select id="ePrazoUn"><option value="m">Meses</option><option value="a">Anos</option></select>
      </div>
      <div class="field"><label for="eTaxa">Taxa de juros (%)</label><input id="eTaxa" type="number" value="1.49" min="0" max="50" step="0.05" /></div>
      <div class="field"><label for="eTaxaUn">Período da taxa</label>
        <select id="eTaxaUn"><option value="m">% ao mês (a.m.)</option><option value="a">% ao ano (a.a.)</option></select>
      </div>
      <div class="field"><label for="eSis">Sistema de amortização</label>
        <select id="eSis">
          <option value="compare">Comparar SAC × Price</option>
          <option value="price">Tabela Price (parcelas fixas)</option>
          <option value="sac">Tabela SAC (parcelas decrescentes)</option>
        </select>
      </div>
    </div>
    <div class="calc-out" id="outEmp"></div>
    <details style="margin-top:14px">
      <summary style="cursor:pointer;font-weight:700;color:var(--accent);font-size:.9rem">📋 Ver tabela completa de parcelas mês a mês (amortização, juros e saldo devedor)</summary>
      <div class="amort-wrap" id="outEmpTable"></div>
    </details>
    <div style="margin-top:14px;display:flex;flex-wrap:wrap;gap:10px">
      <a class="tool-btn" href="/emprestimos.html">🔗 Página dedicada de Simulador de Financiamento ↗</a>
    </div>
  </section>

  <!-- 3. DESCOBRIR TAXA DE JUROS REAL -->
  <section class="card calc-pane" id="paneTaxa">
    <h2 style="margin-top:0">🔎 Descobrir a Taxa de Juros Real do Empréstimo</h2>
    <p>O banco ou loja só te passou o valor da parcela? Coloque o <strong>valor emprestado</strong>, a <strong>quantidade de parcelas</strong> e o <strong>valor de cada parcela</strong> para descobrir exatamente qual taxa de juros estão cobrando:</p>
    <div class="calc-grid">
      <div class="field"><label for="tValor">Valor emprestado / financiado (R$)</label><input id="tValor" type="number" value="20000" min="50" step="500" /></div>
      <div class="field"><label for="tMeses">Número de parcelas (meses)</label><input id="tMeses" type="number" value="36" min="1" max="420" step="1" /></div>
      <div class="field"><label for="tParcela">Valor da parcela mensal (R$)</label><input id="tParcela" type="number" value="850" min="1" step="10" /></div>
    </div>
    <div class="calc-out" id="outTaxa"></div>
    <div id="outTaxaAlert"></div>
  </section>

  <!-- 4. ATUALIZAÇÃO / CORREÇÃO DE VALORES (BANCO CENTRAL: SELIC / IPCA / IGP-M / CDI) -->
  <section class="card calc-pane" id="paneCorr">
    <h2 style="margin-top:0">📊 Atualização / Correção de Valores (Selic, IPCA, IGP-M e CDI)</h2>
    <p>Escolha o índice oficial, o valor e o período inicial e final — os dados vêm direto das séries oficiais do <strong>Banco Central do Brasil</strong>:</p>
    <div class="calc-grid">
      <div class="field"><label for="crValor">Valor original (R$)</label><input id="crValor" type="number" value="1000" min="1" step="100" /></div>
      <div class="field"><label for="crIdx">Índice usado na correção</label>
        <select id="crIdx">
          <option value="4390|Taxa Selic (Banco Central)">Taxa Selic (juros básicos / processos)</option>
          <option value="433|IPCA (Inflação oficial — IBGE)">IPCA (inflação oficial — IBGE)</option>
          <option value="189|IGP-M (FGV — aluguéis e contratos)">IGP-M (FGV — aluguéis e contratos)</option>
          <option value="4391|CDI (Rendimento renda fixa)">CDI (renda fixa)</option>
        </select>
      </div>
      <div class="field"><label for="crIni">Mês/Ano Inicial</label><input id="crIni" type="month" value="2022-01" /></div>
      <div class="field"><label for="crFim">Mês/Ano Final</label><input id="crFim" type="month" value="2026-11" /></div>
    </div>
    <button type="button" class="btn" id="crBtn" style="margin-top:4px">Calcular valor atualizado</button>
    <div class="calc-out" id="outCorr"></div>
    <p id="crSourceNote" style="font-size:.78rem;color:var(--ink-3);margin:10px 0 0"></p>
  </section>

  <!-- 5. MILHAS X DINHEIRO -->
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
      <a class="tool-btn" href="/guias.html">📚 Guias Completos (Originais)</a>
      <a class="tool-btn" href="/cotacoes.html">💵 Dólar &amp; Euro Hoje</a>
      <a class="tool-btn" href="/feriados.html">📅 Próximos Feriados</a>
      <a class="tool-btn" href="/tempo.html">☀️ Previsão do Tempo</a>
      <a class="tool-btn" href="/concursos.html">🏛️ Radar de Concursos</a>
      <a class="tool-btn" href="/promocoes.html">🏷️ Promoções &amp; Milhas</a>
    </div>
    <p style="font-size:.76rem;color:var(--ink-3);margin:14px 0 0"><strong>Aviso legal:</strong> todas as calculadoras desta página são estimativas educativas gratuitas e não substituem aconselhamento contábil, jurídico, financeiro ou médico. Consulte nossos <a href="/termos.html">Termos de Uso</a>.</p>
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

      // Abre aba direta via ?aba=emprestimo ou ?aba=taxa
      try {
        var abaParam = (new URLSearchParams(location.search).get("aba") || location.hash.replace("#", "")).toLowerCase();
        var mapAba = { emprestimo: "paneEmp", financiamento: "paneEmp", sac: "paneEmp", price: "paneEmp", taxa: "paneTaxa", correcao: "paneCorr", selic: "paneCorr", ipca: "paneCorr", atualizar: "paneCorr", juros: "paneJuros", milhas: "paneMilhas", ferias: "paneFerias" };
        if (mapAba[abaParam]) {
          var targetBtn = document.querySelector('.calc-tab[data-pane="' + mapAba[abaParam] + '"]');
          if (targetBtn) targetBtn.click();
        }
      } catch(e){}

      // Simulador Empréstimo / Financiamento (SAC e Price)
      function calcEmp(){
        var pv = Math.max(0, parseFloat(document.getElementById("eValor").value) || 0);
        var prazoRaw = Math.max(1, parseInt(document.getElementById("ePrazo").value, 10) || 1);
        var n = document.getElementById("ePrazoUn").value === "a" ? prazoRaw * 12 : prazoRaw;
        n = Math.min(480, Math.max(1, n));
        var taxaRaw = Math.max(0, parseFloat(document.getElementById("eTaxa").value) || 0) / 100;
        var i = document.getElementById("eTaxaUn").value === "a" ? (Math.pow(1 + taxaRaw, 1 / 12) - 1) : taxaRaw;
        var sis = document.getElementById("eSis").value;

        var pmtPrice = i > 0 ? pv * (i * Math.pow(1 + i, n)) / (Math.pow(1 + i, n) - 1) : (pv / n);
        var totalPrice = pmtPrice * n;
        var jurosPrice = totalPrice - pv;

        var amortSac = pv / n;
        var primSac = amortSac + pv * i;
        var ultSac = amortSac + amortSac * i;
        var totalSac = 0;
        var rowsSac = [], rowsPrice = [];
        var saldoS = pv, saldoP = pv;
        for (var m = 1; m <= n; m++) {
          var jS = saldoS * i;
          var pS = amortSac + jS;
          saldoS = Math.max(0, saldoS - amortSac);
          totalSac += pS;
          if (m <= 360) rowsSac.push('<tr><td>' + m + '</td><td>' + brl(pS) + '</td><td>' + brl(amortSac) + '</td><td>' + brl(jS) + '</td><td>' + brl(saldoS) + '</td></tr>');

          var jP = saldoP * i;
          var aP = pmtPrice - jP;
          saldoP = Math.max(0, saldoP - aP);
          if (m <= 360) rowsPrice.push('<tr><td>' + m + '</td><td>' + brl(pmtPrice) + '</td><td>' + brl(aP) + '</td><td>' + brl(jP) + '</td><td>' + brl(saldoP) + '</td></tr>');
        }
        var jurosSac = totalSac - pv;
        var taxaAnualEf = (Math.pow(1 + i, 12) - 1) * 100;

        if (sis === "price") {
          document.getElementById("outEmp").innerHTML =
            '<div class="calc-kpi"><small>Parcela Fixa (Price)</small><strong style="color:var(--accent)">' + brl(pmtPrice) + '</strong></div>' +
            '<div class="calc-kpi"><small>Total de Juros</small><strong>' + brl(jurosPrice) + '</strong></div>' +
            '<div class="calc-kpi"><small>Total Pago (' + n + 'x)</small><strong>' + brl(totalPrice) + '</strong></div>' +
            '<div class="calc-kpi"><small>Taxa Equivalente</small><strong>' + (i * 100).toFixed(2) + '% a.m. · ' + taxaAnualEf.toFixed(2) + '% a.a.</strong></div>';
          document.getElementById("outEmpTable").innerHTML = '<table class="amort-tbl"><thead><tr><th>Mês</th><th>Parcela (Price)</th><th>Amortização</th><th>Juros</th><th>Saldo Devedor</th></tr></thead><tbody>' + rowsPrice.join("") + '</tbody></table>';
        } else if (sis === "sac") {
          document.getElementById("outEmp").innerHTML =
            '<div class="calc-kpi"><small>1ª Parcela (SAC)</small><strong style="color:var(--accent)">' + brl(primSac) + '</strong></div>' +
            '<div class="calc-kpi"><small>Última Parcela (SAC)</small><strong>' + brl(ultSac) + '</strong></div>' +
            '<div class="calc-kpi"><small>Total de Juros (SAC)</small><strong>' + brl(jurosSac) + '</strong></div>' +
            '<div class="calc-kpi"><small>Total Pago (' + n + 'x)</small><strong>' + brl(totalSac) + '</strong></div>';
          document.getElementById("outEmpTable").innerHTML = '<table class="amort-tbl"><thead><tr><th>Mês</th><th>Parcela (SAC)</th><th>Amortização</th><th>Juros</th><th>Saldo Devedor</th></tr></thead><tbody>' + rowsSac.join("") + '</tbody></table>';
        } else {
          var econ = Math.max(0, totalPrice - totalSac);
          document.getElementById("outEmp").innerHTML =
            '<div class="calc-kpi"><small>Price (Parcela Fixa)</small><strong>' + brl(pmtPrice) + '</strong><small style="margin-top:4px">Total: ' + brl(totalPrice) + '</small></div>' +
            '<div class="calc-kpi"><small>SAC (1ª → Última)</small><strong style="color:var(--accent)">' + brl(primSac) + ' → ' + brl(ultSac) + '</strong><small style="margin-top:4px">Total: ' + brl(totalSac) + '</small></div>' +
            '<div class="calc-kpi"><small>Economia no SAC</small><strong style="color:var(--accent)">' + brl(econ) + '</strong><small style="margin-top:4px">menos juros pagos</small></div>' +
            '<div class="calc-kpi"><small>Taxa Efetiva</small><strong>' + (i * 100).toFixed(2) + '% a.m.</strong><small style="margin-top:4px">' + taxaAnualEf.toFixed(2) + '% ao ano</small></div>';
          document.getElementById("outEmpTable").innerHTML = '<table class="amort-tbl"><thead><tr><th>Mês</th><th>Parcela (SAC)</th><th>Amortização</th><th>Juros</th><th>Saldo Devedor</th></tr></thead><tbody>' + rowsSac.join("") + '</tbody></table>';
        }
      }
      ["eValor","ePrazo","ePrazoUn","eTaxa","eTaxaUn","eSis"].forEach(function(id){ document.getElementById(id).addEventListener("input", calcEmp); document.getElementById(id).addEventListener("change", calcEmp); });
      calcEmp();

      // Descobrir Taxa de Juros Real (Busca Binária Tabela Price)
      function calcTaxa(){
        var pv = Math.max(0, parseFloat(document.getElementById("tValor").value) || 0);
        var n = Math.max(1, parseInt(document.getElementById("tMeses").value, 10) || 1);
        var pmt = Math.max(0, parseFloat(document.getElementById("tParcela").value) || 0);
        var total = pmt * n;
        var juros = total - pv;
        var alertEl = document.getElementById("outTaxaAlert");
        if (pv <= 0 || pmt <= 0) {
          document.getElementById("outTaxa").innerHTML = '<div class="calc-kpi"><small>Aguardando dados</small><strong>Preencha os campos</strong></div>';
          alertEl.innerHTML = "";
          return;
        }
        if (total < pv - 0.01) {
          document.getElementById("outTaxa").innerHTML =
            '<div class="calc-kpi"><small>Total das Parcelas</small><strong>' + brl(total) + '</strong></div>' +
            '<div class="calc-kpi"><small>Valor Emprestado</small><strong>' + brl(pv) + '</strong></div>';
          alertEl.innerHTML = '<div class="rate-alert">⚠️ O total das parcelas (' + brl(total) + ') está menor que o valor emprestado (' + brl(pv) + '). Confira os números digitados.</div>';
          return;
        }
        var lo = 0, hi = 1.0;
        for (var k = 0; k < 80; k++) {
          var mid = (lo + hi) / 2;
          var est = mid > 0 ? pv * (mid * Math.pow(1 + mid, n)) / (Math.pow(1 + mid, n) - 1) : (pv / n);
          if (est > pmt) hi = mid; else lo = mid;
        }
        var iMes = (lo + hi) / 2;
        var iAno = Math.pow(1 + iMes, 12) - 1;
        var pctJuros = pv > 0 ? (juros / pv) * 100 : 0;
        document.getElementById("outTaxa").innerHTML =
          '<div class="calc-kpi"><small>Taxa de Juros Real (ao mês)</small><strong style="color:var(--accent)">' + (iMes * 100).toFixed(2) + '% a.m.</strong></div>' +
          '<div class="calc-kpi"><small>Taxa Efetiva (ao ano)</small><strong>' + (iAno * 100).toFixed(2) + '% a.a.</strong></div>' +
          '<div class="calc-kpi"><small>Total Pago no Contrato</small><strong>' + brl(total) + '</strong></div>' +
          '<div class="calc-kpi"><small>Total Só de Juros</small><strong>' + brl(juros) + ' (+' + pctJuros.toFixed(1) + '%)</strong></div>';
        if (iMes * 100 >= 4.0) {
          alertEl.innerHTML = '<div class="rate-alert">💡 Atenção: taxa acima de 4% ao mês (' + (iAno * 100).toFixed(1) + '% ao ano). Vale comparar propostas ou consultar a taxa média do Banco Central antes de assinar.</div>';
        } else {
          alertEl.innerHTML = "";
        }
      }
      ["tValor","tMeses","tParcela"].forEach(function(id){ document.getElementById(id).addEventListener("input", calcTaxa); });
      calcTaxa();

      // Atualização / Correção de Valores via API Oficial do Banco Central (SGS)
      var bcbCache = {};
      function calcCorr(){
        var val = Math.max(0, parseFloat(document.getElementById("crValor").value) || 0);
        var parts = document.getElementById("crIdx").value.split("|");
        var serie = parts[0], idxLabel = parts[1];
        var ini = document.getElementById("crIni").value;
        var fim = document.getElementById("crFim").value;
        var outEl = document.getElementById("outCorr");
        var noteEl = document.getElementById("crSourceNote");
        if (!val || !ini || !fim || ini > fim) {
          outEl.innerHTML = '<div class="calc-kpi"><small>Atenção</small><strong style="font-size:1.05rem">Informe valor e período válido (inicial menor ou igual ao final).</strong></div>';
          noteEl.textContent = "";
          return;
        }
        var pI = ini.split("-"), pF = fim.split("-");
        var dIni = "01/" + pI[1] + "/" + pI[0];
        var lastDay = new Date(parseInt(pF[0], 10), parseInt(pF[1], 10), 0).getDate();
        var dFim = String(lastDay).padStart(2, "0") + "/" + pF[1] + "/" + pF[0];
        var key = serie + "|" + dIni + "|" + dFim;

        function renderSeries(rows){
          if (!rows || !rows.length) {
            outEl.innerHTML = '<div class="calc-kpi"><small>Sem dados para o período</small><strong style="font-size:1.05rem">O Banco Central ainda não divulgou o índice para esse mês. Tente um mês anterior.</strong></div>';
            noteEl.textContent = "";
            return;
          }
          var fator = 1.0;
          rows.forEach(function(r){
            var taxa = parseFloat(String(r.valor || "0").replace(",", "."));
            if (!isNaN(taxa)) fator *= (1 + taxa / 100);
          });
          var atualizado = val * fator;
          var diff = atualizado - val;
          var pct = (fator - 1) * 100;
          var firstDt = rows[0].data.slice(3);
          var lastDt = rows[rows.length - 1].data.slice(3);
          outEl.innerHTML =
            '<div class="calc-kpi"><small>Valor Atualizado</small><strong style="color:var(--accent)">' + brl(atualizado) + '</strong></div>' +
            '<div class="calc-kpi"><small>Correção Acumulada</small><strong>' + (pct >= 0 ? "+" : "") + pct.toFixed(2) + '%</strong></div>' +
            '<div class="calc-kpi"><small>Diferença (Juros / Correção)</small><strong>' + (diff >= 0 ? "+" : "") + brl(diff) + '</strong></div>' +
            '<div class="calc-kpi"><small>Índice Aplicado</small><strong style="font-size:1rem">' + idxLabel + '</strong></div>';
          noteEl.textContent = "Fonte oficial: Banco Central do Brasil (SGS série " + serie + ") · Período efetivamente apurado: " + firstDt + " até " + lastDt + " (" + rows.length + (rows.length === 1 ? " mês" : " meses") + ").";
        }

        if (bcbCache[key]) { renderSeries(bcbCache[key]); return; }
        outEl.innerHTML = '<div class="calc-kpi"><small>Consultando Banco Central...</small><strong style="font-size:1.05rem">Calculando ' + idxLabel + '...</strong></div>';
        noteEl.textContent = "";
        var url = "https://api.bcb.gov.br/dados/serie/bcdata.sgs." + serie + "/dados?formato=json&dataInicial=" + dIni + "&dataFinal=" + dFim;
        fetch(url)
          .then(function(r){ if (!r.ok) throw new Error(); return r.json(); })
          .then(function(rows){ bcbCache[key] = rows; renderSeries(rows); })
          .catch(function(){
            outEl.innerHTML = '<div class="calc-kpi"><small>Banco Central indisponível no momento</small><strong style="font-size:1rem">Não foi possível consultar a série oficial agora. Tente novamente em instantes.</strong></div>';
          });
      }
      document.getElementById("crBtn").addEventListener("click", calcCorr);
      ["crValor","crIdx","crIni","crFim"].forEach(function(id){ document.getElementById(id).addEventListener("change", calcCorr); });
      calcCorr();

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
        "Central de Cálculos & Finanças: Empréstimos, Correção Monetária, Rescisão e Mais",
        "Acesse a Central de Cálculos & Finanças do Jornal De Boas: empréstimos SAC/Price, taxa de juros, atualização de valores (Selic/IPCA), rescisão CLT, INSS/MEI, porcentagem, combustível e IMC.",
        body,
        extra_head=extra_head,
    )


def build_emprestimos_page(cfg: dict, page_fn: Callable) -> str:
    """Página dedicada /emprestimos.html — Simulador de Financiamento SAC e Price + Descobrir Taxa de Juros."""
    base = cfg["siteUrl"]
    schema = [
        {
            "@context": "https://schema.org",
            "@type": "WebApplication",
            "name": "Simulador de Financiamento SAC e Price + Calculadora de Taxa de Juros — Jornal De Boas",
            "url": f"{base}/emprestimos.html",
            "applicationCategory": "FinanceApplication",
            "operatingSystem": "All",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "BRL"},
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Jornal De Boas", "item": f"{base}/"},
                {"@type": "ListItem", "position": 2, "name": "Calculadoras", "item": f"{base}/ferramentas.html"},
                {"@type": "ListItem", "position": 3, "name": "Simulador de Empréstimos e Financiamentos", "item": f"{base}/emprestimos.html"},
            ],
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": "Como calcular financiamento pela Tabela SAC e Tabela Price?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Informe o valor financiado, o prazo (em meses ou anos) e a taxa de juros (% ao mês ou ao ano). O simulador do Jornal De Boas calcula na hora a parcela fixa da Tabela Price, as parcelas decrescentes da Tabela SAC, o total de juros pagos e a tabela mês a mês.",
                    },
                },
                {
                    "@type": "Question",
                    "name": "Como descobrir a taxa de juros de um empréstimo pelo valor da parcela?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "No modo Descobrir Taxa de Juros desta página, digite o valor emprestado, a quantidade de parcelas e o valor da prestação mensal. A calculadora encontra automaticamente a taxa real mensal (% a.m.) e anual (% a.a.).",
                    },
                },
            ],
        },
    ]
    extra_head = f"""
  <meta name="keywords" content="simulador de financiamento, simulador de emprestimo, simulador de empréstimo, calculo de emprestimos, cálculo de empréstimos, tabela sac e price, simulador sac e price, calculo de taxa de juros, cálculo de taxa de juros, descobrir taxa de juros emprestimo, calcular juros da parcela, financiamento imobiliario sac price, financiamento veiculo, amortizacao sac, Jornal De Boas" />
  <link rel="canonical" href="{base}/emprestimos.html" />
  <meta property="og:title" content="Simulador de Financiamento (SAC e Price) &amp; Descobrir Taxa de Juros — Jornal De Boas" />
  <meta property="og:description" content="Simule parcelas de empréstimos e financiamentos na Tabela SAC e Price ou descubra a taxa de juros real (% a.m. e % a.a.) a partir do valor da parcela." />
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
  <style>
    .mode-switch{{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:18px}}
    .mode-btn{{padding:11px 18px;border-radius:999px;border:1px solid var(--border);background:var(--surface);color:var(--ink);font:700 .88rem var(--font-sans);cursor:pointer}}
    .mode-btn.active{{background:var(--ink);color:var(--bg);border-color:transparent}}
    .mode-pane{{display:none}}
    .mode-pane.active{{display:block}}
    .calc-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(195px,1fr));gap:14px;margin:14px 0}}
    .calc-out{{margin-top:16px;padding:18px 20px;border-radius:16px;background:rgba(5,150,105,.08);border:1px solid rgba(5,150,105,.25);display:grid;grid-template-columns:repeat(auto-fit,minmax(165px,1fr));gap:12px}}
    .calc-kpi small{{display:block;font-size:.74rem;color:var(--ink-3);font-weight:700;text-transform:uppercase}}
    .calc-kpi strong{{font-family:var(--font-serif);font-size:1.45rem;color:var(--ink)}}
    .amort-wrap{{margin-top:14px;overflow-x:auto;border:1px solid var(--border);border-radius:14px;max-height:380px;overflow-y:auto}}
    .amort-tbl{{width:100%;border-collapse:collapse;font-size:.82rem}}
    .amort-tbl th{{position:sticky;top:0;background:var(--bg);padding:9px 10px;text-align:right;font-weight:800;color:var(--ink-3);border-bottom:1px solid var(--border)}}
    .amort-tbl th:first-child,.amort-tbl td:first-child{{text-align:center}}
    .amort-tbl td{{padding:8px 10px;text-align:right;border-bottom:1px solid var(--border);color:var(--ink-2)}}
    .rate-alert{{margin-top:12px;padding:12px 15px;border-radius:12px;font-size:.86rem;font-weight:600;background:rgba(217,119,6,.12);border:1px solid rgba(217,119,6,.3);color:var(--ink)}}
  </style>"""

    body = """
  <section class="card" style="margin-bottom:22px">
    <div class="kicker">● Simulador Financeiro Gratuito · SAC, Price &amp; Taxa Real de Juros</div>
    <h1>Simulador de Empréstimos, Financiamento (SAC e Price) e Taxa de Juros</h1>
    <p class="lead">Escolha abaixo: <strong>simule parcelas pelo valor, prazo e taxa (SAC × Price)</strong> ou <strong>descubra a taxa de juros real</strong> que estão cobrando em um empréstimo a partir da parcela.</p>
  </section>

  <div class="mode-switch" role="tablist">
    <button type="button" class="mode-btn active" data-mp="mpSim">🏦 Simular Parcelas (SAC &amp; Price)</button>
    <button type="button" class="mode-btn" data-mp="mpTaxa">🔎 Descobrir Taxa de Juros do Empréstimo</button>
  </div>

  <section class="card mode-pane active" id="mpSim">
    <h2 style="margin-top:0">🏦 Simular Empréstimo ou Financiamento (Valor + Prazo + Taxa)</h2>
    <div class="calc-grid">
      <div class="field"><label for="deValor">Valor financiado / emprestado (R$)</label><input id="deValor" type="number" value="100000" min="100" step="1000" /></div>
      <div class="field"><label for="dePrazo">Prazo</label><input id="dePrazo" type="number" value="60" min="1" max="420" step="1" /></div>
      <div class="field"><label for="dePrazoUn">Unidade</label><select id="dePrazoUn"><option value="m">Meses</option><option value="a">Anos</option></select></div>
      <div class="field"><label for="deTaxa">Taxa de juros (%)</label><input id="deTaxa" type="number" value="1.25" min="0" max="50" step="0.05" /></div>
      <div class="field"><label for="deTaxaUn">Período da taxa</label><select id="deTaxaUn"><option value="m">% ao mês (a.m.)</option><option value="a">% ao ano (a.a.)</option></select></div>
      <div class="field"><label for="deSis">Sistema</label>
        <select id="deSis">
          <option value="compare">Comparar SAC × Price</option>
          <option value="price">Tabela Price (parcelas fixas)</option>
          <option value="sac">Tabela SAC (parcelas decrescentes)</option>
        </select>
      </div>
    </div>
    <div class="calc-out" id="deOut"></div>
    <details style="margin-top:14px" open>
      <summary style="cursor:pointer;font-weight:700;color:var(--accent);font-size:.9rem">📋 Tabela de amortização mês a mês</summary>
      <div class="amort-wrap" id="deTable"></div>
    </details>
  </section>

  <section class="card mode-pane" id="mpTaxa">
    <h2 style="margin-top:0">🔎 Descobrir a Taxa de Juros Real (Valor + Prazo + Parcela)</h2>
    <p>Coloque os dados da proposta que o banco ou financeira te enviou e descubra exatamente a <strong>taxa de juros mensal (% a.m.)</strong> e <strong>anual (% a.a.)</strong> embutida:</p>
    <div class="calc-grid">
      <div class="field"><label for="dtValor">Valor emprestado (R$)</label><input id="dtValor" type="number" value="25000" min="50" step="500" /></div>
      <div class="field"><label for="dtMeses">Quantidade de parcelas (meses)</label><input id="dtMeses" type="number" value="48" min="1" max="420" step="1" /></div>
      <div class="field"><label for="dtParcela">Valor da parcela mensal (R$)</label><input id="dtParcela" type="number" value="890" min="1" step="10" /></div>
    </div>
    <div class="calc-out" id="dtOut"></div>
    <div id="dtAlert"></div>
  </section>

  <div class="ad-slot" data-slot="middle" aria-hidden="true"></div>

  <section class="card" style="margin-top:24px">
    <h2 style="margin-top:0">Dúvidas frequentes: Tabela SAC × Price e Cálculo de Juros</h2>
    <p><strong>Qual compensa mais: Tabela SAC ou Tabela Price?</strong><br />No <strong>SAC</strong>, você amortiza o mesmo valor da dívida todo mês, por isso a 1ª parcela é mais alta e vai caindo — no final você paga <strong>menos juros</strong>. Na <strong>Price</strong>, todas as parcelas têm o mesmo valor, o que facilita caber no orçamento inicial, mas o total de juros ao fim do contrato é maior.</p>
    <p><strong>Como funciona o cálculo para descobrir a taxa de juros?</strong><br />Com o valor financiado, o número de parcelas e o valor de cada prestação, o simulador resolve a equação financeira da Tabela Price e devolve com precisão a taxa mensal (% a.m.), a taxa efetiva anual (% a.a.) e o total pago apenas em juros.</p>
    <div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:16px">
      <a class="tool-btn" href="/guias/tabela-sac-ou-price-qual-escolher.html">📚 Ler Guia Completo: SAC ou Price?</a>
      <a class="tool-btn" href="/ferramentas.html">🧮 Central de Cálculos &amp; Finanças</a>
      <a class="tool-btn" href="/correcao-monetaria.html">📊 Correção Monetária (Selic/IPCA)</a>
      <a class="tool-btn" href="/cotacoes.html">💵 Dólar &amp; Euro Hoje</a>
    </div>
    <p style="font-size:.76rem;color:var(--ink-3);margin:14px 0 0"><strong>Aviso legal:</strong> simulação estritamente educativa e matemática; não constitui oferta de crédito nem substitui o Custo Efetivo Total (CET) oficial do banco. Veja nossos <a href="/termos.html">Termos de Uso</a>.</p>
  </section>

  <script>
    (function(){
      function brl(v){ return Number(v || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" }); }
      document.querySelectorAll(".mode-btn").forEach(function(btn){
        btn.addEventListener("click", function(){
          document.querySelectorAll(".mode-btn").forEach(function(b){ b.classList.remove("active"); });
          document.querySelectorAll(".mode-pane").forEach(function(p){ p.classList.remove("active"); });
          btn.classList.add("active");
          document.getElementById(btn.dataset.mp).classList.add("active");
        });
      });

      function runSim(){
        var pv = Math.max(0, parseFloat(document.getElementById("deValor").value) || 0);
        var pr = Math.max(1, parseInt(document.getElementById("dePrazo").value, 10) || 1);
        var n = Math.min(480, document.getElementById("dePrazoUn").value === "a" ? pr * 12 : pr);
        var tx = Math.max(0, parseFloat(document.getElementById("deTaxa").value) || 0) / 100;
        var i = document.getElementById("deTaxaUn").value === "a" ? (Math.pow(1 + tx, 1 / 12) - 1) : tx;
        var sis = document.getElementById("deSis").value;

        var pmtP = i > 0 ? pv * (i * Math.pow(1 + i, n)) / (Math.pow(1 + i, n) - 1) : (pv / n);
        var totP = pmtP * n, jurP = totP - pv;
        var amS = pv / n, primS = amS + pv * i, ultS = amS + amS * i, totS = 0;
        var rS = [], rP = [], sS = pv, sP = pv;
        for (var m = 1; m <= n; m++) {
          var jS = sS * i, pS = amS + jS; sS = Math.max(0, sS - amS); totS += pS;
          if (m <= 360) rS.push('<tr><td>' + m + '</td><td>' + brl(pS) + '</td><td>' + brl(amS) + '</td><td>' + brl(jS) + '</td><td>' + brl(sS) + '</td></tr>');
          var jP = sP * i, aP = pmtP - jP; sP = Math.max(0, sP - aP);
          if (m <= 360) rP.push('<tr><td>' + m + '</td><td>' + brl(pmtP) + '</td><td>' + brl(aP) + '</td><td>' + brl(jP) + '</td><td>' + brl(sP) + '</td></tr>');
        }
        var jurS = totS - pv, efA = (Math.pow(1 + i, 12) - 1) * 100;
        if (sis === "price") {
          document.getElementById("deOut").innerHTML =
            '<div class="calc-kpi"><small>Parcela Fixa (Price)</small><strong style="color:var(--accent)">' + brl(pmtP) + '</strong></div>' +
            '<div class="calc-kpi"><small>Total de Juros</small><strong>' + brl(jurP) + '</strong></div>' +
            '<div class="calc-kpi"><small>Total Pago (' + n + 'x)</small><strong>' + brl(totP) + '</strong></div>' +
            '<div class="calc-kpi"><small>Taxa Efetiva</small><strong>' + (i * 100).toFixed(2) + '% a.m. · ' + efA.toFixed(2) + '% a.a.</strong></div>';
          document.getElementById("deTable").innerHTML = '<table class="amort-tbl"><thead><tr><th>Mês</th><th>Parcela (Price)</th><th>Amortização</th><th>Juros</th><th>Saldo Devedor</th></tr></thead><tbody>' + rP.join("") + '</tbody></table>';
        } else if (sis === "sac") {
          document.getElementById("deOut").innerHTML =
            '<div class="calc-kpi"><small>1ª Parcela (SAC)</small><strong style="color:var(--accent)">' + brl(primS) + '</strong></div>' +
            '<div class="calc-kpi"><small>Última Parcela (SAC)</small><strong>' + brl(ultS) + '</strong></div>' +
            '<div class="calc-kpi"><small>Total de Juros (SAC)</small><strong>' + brl(jurS) + '</strong></div>' +
            '<div class="calc-kpi"><small>Total Pago (' + n + 'x)</small><strong>' + brl(totS) + '</strong></div>';
          document.getElementById("deTable").innerHTML = '<table class="amort-tbl"><thead><tr><th>Mês</th><th>Parcela (SAC)</th><th>Amortização</th><th>Juros</th><th>Saldo Devedor</th></tr></thead><tbody>' + rS.join("") + '</tbody></table>';
        } else {
          document.getElementById("deOut").innerHTML =
            '<div class="calc-kpi"><small>Price (Parcela Fixa)</small><strong>' + brl(pmtP) + '</strong><small style="margin-top:4px">Total: ' + brl(totP) + '</small></div>' +
            '<div class="calc-kpi"><small>SAC (1ª → Última)</small><strong style="color:var(--accent)">' + brl(primS) + ' → ' + brl(ultS) + '</strong><small style="margin-top:4px">Total: ' + brl(totS) + '</small></div>' +
            '<div class="calc-kpi"><small>Economia no SAC</small><strong style="color:var(--accent)">' + brl(Math.max(0, totP - totS)) + '</strong><small style="margin-top:4px">menos juros</small></div>' +
            '<div class="calc-kpi"><small>Taxa Efetiva</small><strong>' + (i * 100).toFixed(2) + '% a.m.</strong><small style="margin-top:4px">' + efA.toFixed(2) + '% ao ano</small></div>';
          document.getElementById("deTable").innerHTML = '<table class="amort-tbl"><thead><tr><th>Mês</th><th>Parcela (SAC)</th><th>Amortização</th><th>Juros</th><th>Saldo Devedor</th></tr></thead><tbody>' + rS.join("") + '</tbody></table>';
        }
      }
      ["deValor","dePrazo","dePrazoUn","deTaxa","deTaxaUn","deSis"].forEach(function(id){ document.getElementById(id).addEventListener("input", runSim); document.getElementById(id).addEventListener("change", runSim); });
      runSim();

      function runTaxa(){
        var pv = Math.max(0, parseFloat(document.getElementById("dtValor").value) || 0);
        var n = Math.max(1, parseInt(document.getElementById("dtMeses").value, 10) || 1);
        var pmt = Math.max(0, parseFloat(document.getElementById("dtParcela").value) || 0);
        var tot = pmt * n, jur = tot - pv;
        var al = document.getElementById("dtAlert");
        if (pv <= 0 || pmt <= 0) { document.getElementById("dtOut").innerHTML = ""; al.innerHTML = ""; return; }
        if (tot < pv - 0.01) {
          document.getElementById("dtOut").innerHTML = '<div class="calc-kpi"><small>Total das Parcelas</small><strong>' + brl(tot) + '</strong></div><div class="calc-kpi"><small>Valor Emprestado</small><strong>' + brl(pv) + '</strong></div>';
          al.innerHTML = '<div class="rate-alert">⚠️ O total das parcelas (' + brl(tot) + ') é menor que o valor emprestado (' + brl(pv) + '). Confira os dados informados.</div>';
          return;
        }
        var lo = 0, hi = 1.0;
        for (var k = 0; k < 80; k++) {
          var mid = (lo + hi) / 2;
          var est = mid > 0 ? pv * (mid * Math.pow(1 + mid, n)) / (Math.pow(1 + mid, n) - 1) : (pv / n);
          if (est > pmt) hi = mid; else lo = mid;
        }
        var im = (lo + hi) / 2, ia = Math.pow(1 + im, 12) - 1, pct = pv > 0 ? (jur / pv) * 100 : 0;
        document.getElementById("dtOut").innerHTML =
          '<div class="calc-kpi"><small>Taxa de Juros Real (ao mês)</small><strong style="color:var(--accent)">' + (im * 100).toFixed(2) + '% a.m.</strong></div>' +
          '<div class="calc-kpi"><small>Taxa Efetiva (ao ano)</small><strong>' + (ia * 100).toFixed(2) + '% a.a.</strong></div>' +
          '<div class="calc-kpi"><small>Total Pago no Contrato</small><strong>' + brl(tot) + '</strong></div>' +
          '<div class="calc-kpi"><small>Total Só de Juros</small><strong>' + brl(jur) + ' (+' + pct.toFixed(1) + '%)</strong></div>';
        al.innerHTML = im * 100 >= 4.0 ? '<div class="rate-alert">💡 Atenção: taxa acima de 4% ao mês (' + (ia * 100).toFixed(1) + '% ao ano). Vale comparar ofertas antes de fechar.</div>' : '';
      }
      ["dtValor","dtMeses","dtParcela"].forEach(function(id){ document.getElementById(id).addEventListener("input", runTaxa); });
      runTaxa();
    })();
  </script>"""

    return page_fn(
        "Simulador de Financiamento (SAC e Price) e Cálculo de Taxa de Juros",
        "Simule empréstimos e financiamentos na Tabela SAC e Price ou descubra a taxa de juros real (% a.m. e % a.a.) pelo valor da parcela grátis no Jornal De Boas.",
        body,
        extra_head=extra_head,
    )


def build_correcao_page(cfg: dict, page_fn: Callable) -> str:
    """Página dedicada /correcao-monetaria.html — Atualização de Valores e Correção Monetária (Selic, IPCA, IGP-M, CDI)."""
    base = cfg["siteUrl"]
    schema = [
        {
            "@context": "https://schema.org",
            "@type": "WebApplication",
            "name": "Calculadora de Atualização de Valores e Correção Monetária (Selic, IPCA, IGP-M e CDI) — Jornal De Boas",
            "url": f"{base}/correcao-monetaria.html",
            "applicationCategory": "FinanceApplication",
            "operatingSystem": "All",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "BRL"},
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Jornal De Boas", "item": f"{base}/"},
                {"@type": "ListItem", "position": 2, "name": "Calculadoras", "item": f"{base}/ferramentas.html"},
                {"@type": "ListItem", "position": 3, "name": "Atualização de Valores e Correção Monetária", "item": f"{base}/correcao-monetaria.html"},
            ],
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": "Como fazer atualização de valores pela Taxa Selic ou IPCA?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Informe o valor original, selecione o índice desejado (Taxa Selic, IPCA, IGP-M ou CDI) e escolha o mês/ano inicial e final. A ferramenta consulta automaticamente as séries oficiais do Banco Central do Brasil e mostra o valor corrigido na hora.",
                    },
                },
                {
                    "@type": "Question",
                    "name": "Qual índice usar: Selic, IPCA ou IGP-M?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "O IPCA é a inflação oficial do país (IBGE), muito usado para medir perda do poder de compra; a Taxa Selic é a taxa básica de juros usada em tributos federais e processos judiciais; e o IGP-M (FGV) é tradicionalmente usado no reajuste de contratos e aluguéis.",
                    },
                },
            ],
        },
    ]
    extra_head = f"""
  <meta name="keywords" content="atualizacao de valores, atualização de valores, correcao monetaria, correção monetária, corrigir valor pela selic, atualizar valor pela selic, corrigir valor pelo ipca, atualizar valor pelo ipca, correcao monetaria igpm, calculadora correcao monetaria, atualizar dinheiro antigo, calcular correcao monetaria banco central, reajuste de aluguel igpm ipca, Jornal De Boas" />
  <link rel="canonical" href="{base}/correcao-monetaria.html" />
  <meta property="og:title" content="Atualização de Valores e Correção Monetária (Selic, IPCA, IGP-M e CDI) — Jornal De Boas" />
  <meta property="og:description" content="Atualize qualquer valor antigo pela Taxa Selic, IPCA, IGP-M ou CDI com data inicial e final usando os índices oficiais do Banco Central do Brasil." />
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
  <style>
    .calc-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(195px,1fr));gap:14px;margin:14px 0}}
    .calc-out{{margin-top:16px;padding:18px 20px;border-radius:16px;background:rgba(5,150,105,.08);border:1px solid rgba(5,150,105,.25);display:grid;grid-template-columns:repeat(auto-fit,minmax(165px,1fr));gap:12px}}
    .calc-kpi small{{display:block;font-size:.74rem;color:var(--ink-3);font-weight:700;text-transform:uppercase}}
    .calc-kpi strong{{font-family:var(--font-serif);font-size:1.45rem;color:var(--ink)}}
  </style>"""

    body = """
  <section class="card" style="margin-bottom:22px">
    <div class="kicker">● Correção Monetária Oficial · Dados do Banco Central do Brasil</div>
    <h1>Atualização de Valores e Correção Monetária (Selic, IPCA, IGP-M e CDI)</h1>
    <p class="lead">Corrija valores de forma simples e clara: escolha o <strong>índice oficial</strong>, digite o <strong>valor</strong> e informe o <strong>período inicial e final</strong>.</p>
  </section>

  <section class="card">
    <div class="calc-grid">
      <div class="field"><label for="cmValor">Valor original (R$)</label><input id="cmValor" type="number" value="1000" min="1" step="100" /></div>
      <div class="field"><label for="cmIdx">Índice usado na correção</label>
        <select id="cmIdx">
          <option value="4390|Taxa Selic (Banco Central)">Taxa Selic (juros básicos / processos)</option>
          <option value="433|IPCA (Inflação oficial — IBGE)">IPCA (inflação oficial — IBGE)</option>
          <option value="189|IGP-M (FGV — aluguéis e contratos)">IGP-M (FGV — aluguéis e contratos)</option>
          <option value="4391|CDI (Rendimento renda fixa)">CDI (renda fixa)</option>
        </select>
      </div>
      <div class="field"><label for="cmIni">Mês/Ano Inicial</label><input id="cmIni" type="month" value="2022-01" /></div>
      <div class="field"><label for="cmFim">Mês/Ano Final</label><input id="cmFim" type="month" value="2026-11" /></div>
    </div>
    <button type="button" class="btn" id="cmBtn" style="margin-top:4px">Calcular valor atualizado</button>
    <div class="calc-out" id="cmOut"></div>
    <p id="cmNote" style="font-size:.8rem;color:var(--ink-3);margin:10px 0 0"></p>
  </section>

  <div class="ad-slot" data-slot="middle" aria-hidden="true"></div>

  <section class="card" style="margin-top:24px">
    <h2 style="margin-top:0">Qual índice escolher na atualização de valores?</h2>
    <p><strong>Taxa Selic:</strong> é a taxa básica de juros da economia, muito utilizada para atualizar tributos federais, precatórios e cálculos judiciais.</p>
    <p><strong>IPCA (IBGE):</strong> é o índice oficial da inflação no Brasil, ideal para saber quanto um valor antigo representa hoje em poder de compra.</p>
    <p><strong>IGP-M (FGV):</strong> muito utilizado no reajuste anual de contratos de aluguel e serviços.</p>
    <p><strong>CDI:</strong> principal referência de rendimento de CDBs e aplicações de renda fixa.</p>
    <div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:16px">
      <a class="tool-btn" href="/guias/correcao-monetaria-selic-ipca-igpm-cdi.html">📚 Ler Guia Completo: Quando Usar Selic, IPCA ou IGP-M?</a>
      <a class="tool-btn" href="/emprestimos.html">🏦 Simulador de Empréstimos (SAC &amp; Price)</a>
      <a class="tool-btn" href="/ferramentas.html">🧮 Central de Cálculos &amp; Finanças</a>
      <a class="tool-btn" href="/cotacoes.html">💵 Dólar &amp; Euro Hoje</a>
    </div>
    <p style="font-size:.76rem;color:var(--ink-3);margin:14px 0 0"><strong>Aviso legal:</strong> cálculo informativo baseado nas séries públicas oficiais do Banco Central do Brasil (SGS). Para liquidações judiciais ou contratos formais, confirme sempre com advogado ou contador. Veja nossos <a href="/termos.html">Termos de Uso</a>.</p>
  </section>

  <script>
    (function(){
      function brl(v){ return Number(v || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" }); }
      var cache = {};
      function run(){
        var val = Math.max(0, parseFloat(document.getElementById("cmValor").value) || 0);
        var parts = document.getElementById("cmIdx").value.split("|");
        var serie = parts[0], idxLabel = parts[1];
        var ini = document.getElementById("cmIni").value, fim = document.getElementById("cmFim").value;
        var outEl = document.getElementById("cmOut"), noteEl = document.getElementById("cmNote");
        if (!val || !ini || !fim || ini > fim) {
          outEl.innerHTML = '<div class="calc-kpi"><small>Atenção</small><strong style="font-size:1.05rem">Informe um valor e um período válido (inicial menor ou igual ao final).</strong></div>';
          noteEl.textContent = "";
          return;
        }
        var pI = ini.split("-"), pF = fim.split("-");
        var dIni = "01/" + pI[1] + "/" + pI[0];
        var lastDay = new Date(parseInt(pF[0], 10), parseInt(pF[1], 10), 0).getDate();
        var dFim = String(lastDay).padStart(2, "0") + "/" + pF[1] + "/" + pF[0];
        var key = serie + "|" + dIni + "|" + dFim;
        function show(rows){
          if (!rows || !rows.length) {
            outEl.innerHTML = '<div class="calc-kpi"><small>Sem dados para o período</small><strong style="font-size:1.05rem">O Banco Central ainda não divulgou o índice para esse mês. Tente um mês anterior.</strong></div>';
            noteEl.textContent = "";
            return;
          }
          var fator = 1.0;
          rows.forEach(function(r){
            var t = parseFloat(String(r.valor || "0").replace(",", "."));
            if (!isNaN(t)) fator *= (1 + t / 100);
          });
          var atual = val * fator, diff = atual - val, pct = (fator - 1) * 100;
          outEl.innerHTML =
            '<div class="calc-kpi"><small>Valor Atualizado</small><strong style="color:var(--accent)">' + brl(atual) + '</strong></div>' +
            '<div class="calc-kpi"><small>Correção Acumulada</small><strong>' + (pct >= 0 ? "+" : "") + pct.toFixed(2) + '%</strong></div>' +
            '<div class="calc-kpi"><small>Diferença (Correção)</small><strong>' + (diff >= 0 ? "+" : "") + brl(diff) + '</strong></div>' +
            '<div class="calc-kpi"><small>Índice Aplicado</small><strong style="font-size:1rem">' + idxLabel + '</strong></div>';
          noteEl.textContent = "Fonte oficial: Banco Central do Brasil (SGS série " + serie + ") · Período apurado: " + rows[0].data.slice(3) + " até " + rows[rows.length - 1].data.slice(3) + " (" + rows.length + (rows.length === 1 ? " mês" : " meses") + ").";
        }
        if (cache[key]) { show(cache[key]); return; }
        outEl.innerHTML = '<div class="calc-kpi"><small>Consultando Banco Central...</small><strong style="font-size:1.05rem">Calculando ' + idxLabel + '...</strong></div>';
        noteEl.textContent = "";
        fetch("https://api.bcb.gov.br/dados/serie/bcdata.sgs." + serie + "/dados?formato=json&dataInicial=" + dIni + "&dataFinal=" + dFim)
          .then(function(r){ if (!r.ok) throw new Error(); return r.json(); })
          .then(function(rows){ cache[key] = rows; show(rows); })
          .catch(function(){ outEl.innerHTML = '<div class="calc-kpi"><small>Banco Central indisponível no momento</small><strong style="font-size:1rem">Tente novamente em instantes.</strong></div>'; });
      }
      document.getElementById("cmBtn").addEventListener("click", run);
      ["cmValor","cmIdx","cmIni","cmFim"].forEach(function(id){ document.getElementById(id).addEventListener("change", run); });
      run();
    })();
  </script>"""

    return page_fn(
        "Atualização de Valores e Correção Monetária (Selic, IPCA, IGP-M e CDI)",
        "Faça atualização de valores e correção monetária pela Taxa Selic, IPCA, IGP-M ou CDI com período inicial e final usando dados oficiais do Banco Central no Jornal De Boas.",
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
