"""
Jornal De Boas — Guias & Análises 100% Originais (Conteúdo Autoral Profundo)
============================================================================
Gera:
  - /guias.html (hub editorial de guias práticos originais)
  - 8 artigos longos, autorais, aprofundados e educativos em /guias/<slug>.html
    (900 a 1.300 palavras cada, tabelas comparativas, exemplos numéricos reais,
    dicas práticas, schema Article + BreadcrumbList + FAQPage e avisos legais).

Objetivo: elevar o valor editorial autoral do Jornal De Boas ao padrão exigido
pelo Google AdSense e oferecer utilidade real e duradoura ao leitor brasileiro.
"""

from __future__ import annotations

import html
import json
from datetime import date
from pathlib import Path
from typing import Callable


def _esc(text: str) -> str:
    return html.escape(str(text or ""), quote=True)


GUIDES: list[dict] = [
    {
        "slug": "tabela-sac-ou-price-qual-escolher",
        "kicker": "Finanças Pessoais · Guia Completo 2027",
        "category": "Finanças & Crédito",
        "read_min": 7,
        "title": "Tabela SAC ou Tabela Price em 2027: Guia Completo com Comparação Real e Como Pagar Menos Juros",
        "description": "Entenda na prática a diferença entre Tabela SAC e Tabela Price em financiamentos de imóveis, veículos e empréstimos, veja uma simulação numérica completa e aprenda a descobrir a taxa real de juros.",
        "keywords": "tabela sac ou price, diferenca sac e price, qual melhor sac ou price, simulador financiamento 2027, como pagar menos juros financiamento, amortizacao extraordinaria, taxa de juros real, Jornal De Boas",
        "cta_href": "/emprestimos.html",
        "cta_label": "🏦 Abrir Simulador SAC × Price e Descobrir Taxa de Juros",
        "faq": [
            ("Qual tabela gera menos juros no final do financiamento?",
             "A Tabela SAC quase sempre gera menos juros totais porque a amortização do saldo devedor é maior desde a primeira parcela, fazendo os juros mensais caírem mais rápido."),
            ("Quando a Tabela Price pode ser a melhor escolha?",
             "Quando a parcela inicial do SAC não cabe no limite de comprometimento de renda (geralmente 30% da renda familiar) ou quando o comprador pretende quitar ou amortizar o saldo em poucos anos."),
            ("Como saber se o banco embutiu juros maiores do que o anunciado?",
             "Use o valor efetivamente liberado na conta, o prazo em meses e o valor real da parcela na calculadora de taxa de juros reversa para verificar o Custo Efetivo Total (CET) mensal e anual."),
        ],
        "body_html": """
<p>Escolher entre o <strong>Sistema de Amortização Constante (SAC)</strong> e a <strong>Tabela Price</strong> é uma das decisões financeiras de maior impacto na vida de quem vai financiar um imóvel, comprar um veículo ou contratar um empréstimo parcelado. Embora os dois sistemas utilizem a mesma taxa de juros contratada, a forma como cada parcela reduz a dívida muda completamente o valor da prestação inicial e o total de juros pagos ao longo do contrato.</p>

<p>Neste guia prático e independente do Jornal De Boas, explicamos sem juridiquês como cada tabela funciona, apresentamos uma comparação numérica passo a passo e mostramos estratégias concretas — como a amortização extraordinária e a conferência da taxa real — para proteger seu orçamento em 2027.</p>

<h2>1. Como funciona cada parcela de um financiamento</h2>
<p>Toda prestação mensal de financiamento é formada pela soma de dois componentes principais (além de eventuais seguros obrigatórios e tarifas administrativas, no caso de crédito imobiliário):</p>
<ul>
  <li><strong>Amortização:</strong> é a fatia da parcela que realmente abate o valor principal que você pegou emprestado (o saldo devedor).</li>
  <li><strong>Juros:</strong> é a remuneração cobrada pelo banco sobre o saldo devedor que ainda falta pagar naquele mês.</li>
</ul>
<p>A diferença central entre SAC e Price está justamente na proporção entre amortização e juros a cada mês. Quanto mais rápido o saldo devedor diminui, menor será a base sobre a qual os juros incidem nos meses seguintes.</p>

<h2>2. Tabela SAC: parcelas decrescentes e menos juros totais</h2>
<p>No <strong>Sistema de Amortização Constante (SAC)</strong>, o valor principal da dívida é dividido igualmente pelo número total de meses. Se você financia R$ 120.000 em 120 meses, amortiza exatamente R$ 1.000 todos os meses — do primeiro ao último.</p>
<p>Como no início o saldo devedor está cheio, os juros da primeira parcela são maiores e, por consequência, a <strong>primeira prestação começa mais alta</strong>. A cada mês pago, o saldo cai R$ 1.000, os juros diminuem e a parcela vai ficando progressivamente mais leve. Em contratos longos de 20 a 30 anos, essa queda contínua traz alívio relevante no orçamento familiar e uma economia expressiva no total pago.</p>

<h2>3. Tabela Price: parcelas fixas e entrada mais acessível</h2>
<p>Na <strong>Tabela Price</strong> (também chamada de Sistema Francês de Amortização), o cálculo matemático garante que todas as parcelas tenham o <strong>mesmo valor nominal do início ao fim</strong> (desconsiderando correções monetárias como TR ou IPCA em contratos pós-fixados).</p>
<p>Para que a prestação comece menor que no SAC, a Tabela Price destina uma fatia maior da parcela inicial para pagar juros e uma fatia menor para amortizar o saldo principal. Conforme o tempo passa, essa proporção se inverte: os juros encolhem e a amortização cresce. Por demorar mais para reduzir o saldo devedor no começo, o total acumulado de juros na Price é superior ao do SAC para o mesmo prazo e a mesma taxa.</p>

<h2>4. Simulação real lado a lado: R$ 100.000 em 60 meses a 1,25% ao mês</h2>
<p>Para visualizar a diferença sem abstrações, considere um empréstimo ou financiamento de <strong>R$ 100.000,00</strong>, prazo de <strong>60 meses (5 anos)</strong> e taxa de juros de <strong>1,25% ao mês</strong> (equivalente a 16,08% ao ano):</p>
<div class="guide-tbl-wrap"><table class="guide-tbl">
  <thead><tr><th>Indicador</th><th>Tabela SAC</th><th>Tabela Price</th></tr></thead>
  <tbody>
    <tr><td><strong>1ª Parcela</strong></td><td>R$ 2.916,67</td><td>R$ 2.378,99</td></tr>
    <tr><td><strong>30ª Parcela (metade)</strong></td><td>R$ 2.312,50</td><td>R$ 2.378,99</td></tr>
    <tr><td><strong>Última Parcela (60ª)</strong></td><td>R$ 1.687,50</td><td>R$ 2.378,99</td></tr>
    <tr><td><strong>Total de Juros Pagos</strong></td><td>R$ 38.125,00</td><td>R$ 42.739,58</td></tr>
    <tr><td><strong>Total Geral Pago</strong></td><td>R$ 138.125,00</td><td>R$ 142.739,58</td></tr>
  </tbody>
</table></div>
<p>Observe o efeito prático: na Tabela Price, a parcela inicial é <strong>R$ 537,68 menor</strong> que no SAC, facilitando a aprovação de crédito. Por outro lado, quem escolhe o SAC economiza <strong>R$ 4.614,58 em juros</strong> no período — e em financiamentos imobiliários de 240 ou 360 meses, essa economia facilmente ultrapassa dezenas de milhares de reais.</p>

<h2>5. O detalhe que muita gente ignora: CET e Taxa Real da Parcela</h2>
<p>Ao receber uma proposta de banco, financeira ou concessionária, nunca olhe apenas para a chamada "taxa nominal". Peça sempre o <strong>CET (Custo Efetivo Total)</strong>, que inclui IOF, seguros, taxa de cadastro e avaliação. Além disso, existe uma conferência simples que evita armadilhas: pegue o valor líquido que vai cair na sua conta, o número de meses e o valor final da prestação oferecida e rode o cálculo reverso.</p>
<p>No <a href="/emprestimos.html">Simulador de Empréstimos do Jornal De Boas</a>, a aba <strong>Descobrir Taxa de Juros</strong> faz exatamente esse cálculo inverso em segundos, mostrando a taxa mensal (% a.m.) e anual (% a.a.) embutidas na parcela proposta.</p>

<h2>6. Três estratégias práticas para pagar menos juros em 2027</h2>
<ul>
  <li><strong>Amortize pelo prazo, não pela parcela:</strong> sempre que receber 13º salário, bônus ou restituição do Imposto de Renda, solicite amortização extraordinária reduzindo o <em>prazo</em> restante. Você elimina parcelas futuras cheias de juros de uma só vez.</li>
  <li><strong>Compare pelo menos três instituições:</strong> uma diferença de apenas 0,20% ao mês em um contrato de 60 meses pode representar milhares de reais de economia.</li>
  <li><strong>Avalie a portabilidade de crédito:</strong> se as taxas de mercado caírem depois que você assinou o contrato, você tem direito legal de levar o saldo devedor para outro banco que ofereça juros menores.</li>
</ul>

<div class="box"><strong>Aviso informativo:</strong> este guia tem finalidade exclusivamente educativa e não constitui recomendação de crédito, consultoria financeira individual ou oferta bancária. Antes de assinar qualquer contrato, confira a planilha oficial de CET emitida pela instituição financeira.</div>
""",
    },
    {
        "slug": "correcao-monetaria-selic-ipca-igpm-cdi",
        "kicker": "Economia & Direito · Guia Prático",
        "category": "Economia & Indicadores",
        "read_min": 7,
        "title": "Correção Monetária no Brasil: Guia Definitivo de Quando Usar Selic, IPCA, IGP-M ou CDI",
        "description": "Saiba exatamente a diferença entre Selic, IPCA, IGP-M e CDI, quando cada índice deve ser usado na atualização de valores, aluguéis e processos judiciais e como interpretar resultados do Banco Central.",
        "keywords": "correcao monetaria selic ipca igpm cdi, qual indice usar para corrigir valor, diferenca ipca e igpm, taxa selic correcao monetaria, atualizar valor antigo banco central, reajuste aluguel, Jornal De Boas",
        "cta_href": "/correcao-monetaria.html",
        "cta_label": "📊 Abrir Calculadora Oficial de Correção Monetária (Banco Central)",
        "faq": [
            ("Qual a diferença entre corrigir um valor pelo IPCA e pela Selic?",
             "O IPCA repõe apenas a inflação oficial medida pelo IBGE (poder de compra). Já a Taxa Selic representa juros básicos da economia, incorporando inflação mais juro real — por isso, normalmente resulta em valor atualizado maior."),
            ("Posso trocar o IGP-M pelo IPCA no contrato de aluguel?",
             "A troca depende de acordo entre locador e inquilino (aditivo contratual). Desde 2021, muitos contratos novos no Brasil passaram a adotar o IPCA por ser menos volátil às altas do dólar."),
        ],
        "body_html": """
<p>Quem já precisou atualizar o valor de uma dívida antiga, conferir o reajuste de um aluguel, estimar o valor presente de uma quantia paga anos atrás ou entender um cálculo judicial provavelmente se deparou com uma sopa de siglas: <strong>Selic, IPCA, IGP-M e CDI</strong>. Escolher o índice errado pode distorcer drasticamente o resultado final — às vezes em mais de 40% em períodos de poucos anos.</p>

<p>Neste guia editorial do Jornal De Boas, detalhamos o que mede cada um dos quatro principais indicadores econômicos do Brasil, quem calcula cada série oficial e em qual situação prática faz sentido aplicar cada um deles.</p>

<h2>1. Por que dinheiro parado perde valor ao longo do tempo</h2>
<p>A correção monetária não serve para "lucrar", e sim para <strong>preservar o poder de compra</strong> de uma quantia diante da inflação — ou, no caso da Selic e do CDI, refletir o custo do dinheiro no tempo (juros). Cem reais em janeiro de 2015 compravam muito mais itens de supermercado do que cem reais em 2027. Atualizar o valor significa trazer aquela quantia do passado para a realidade econômica atual usando uma série histórica oficial mês a mês.</p>

<h2>2. IPCA: o termômetro oficial da inflação no Brasil</h2>
<p>Calculado mensalmente pelo <strong>IBGE</strong>, o <strong>Índice Nacional de Preços ao Consumidor Amplo (IPCA)</strong> acompanha a variação de preços de uma cesta de bens e serviços (alimentação, habitação, transporte, saúde, educação) consumida por famílias com renda entre 1 e 40 salários mínimos nas principais regiões metropolitanas.</p>
<ul>
  <li><strong>Quando usar:</strong> para saber quanto um salário antigo, uma compra passada ou uma reserva financeira equivale hoje em poder de compra; também é hoje o índice mais adotado em contratos recentes de aluguel residencial e títulos do Tesouro IPCA+.</li>
  <li><strong>Série oficial no Banco Central (SGS):</strong> código <code>433</code> (variação mensal %).</li>
</ul>

<h2>3. Taxa Selic: juros básicos, tributos e atualizações judiciais</h2>
<p>A <strong>Taxa Selic</strong> é definida pelo Comitê de Política Monetária (Copom) do Banco Central e funciona como a taxa básica de juros da economia brasileira. Diferente do IPCA, a Selic <strong>já embute juros reais além da inflação</strong>.</p>
<ul>
  <li><strong>Quando usar:</strong> na atualização de tributos federais (Receita Federal), restituições do Imposto de Renda, precatórios federais e diversas condenações judiciais (inclusive após a Lei nº 14.905/2024, que consolidou parâmetros claros de correção e juros legais no Código Civil).</li>
  <li><strong>Atenção importante:</strong> como a Selic já contempla juros + correção monetária, na prática jurídica não se costuma somar juros de mora adicionais por cima da Selic para evitar cobrança em duplicidade.</li>
  <li><strong>Série oficial no Banco Central (SGS):</strong> código <code>4390</code> (Selic acumulada no mês %).</li>
</ul>

<h2>4. IGP-M (FGV): o "índice do aluguel" e contratos empresariais</h2>
<p>Calculado pela <strong>Fundação Getulio Vargas (FGV)</strong>, o <strong>Índice Geral de Preços – Mercado (IGP-M)</strong> tem composição bem diferente do IPCA: 60% corresponde a preços no atacado (IPA), 30% ao consumidor (IPC) e 10% à construção civil (INCC).</p>
<p>Por ter peso elevado de matérias-primas e commodities cotadas em dólar, o IGP-M costuma oscilar muito mais do que o IPCA — pode disparar em períodos de alta cambial e até registrar deflação (variação negativa) quando commodities recuam.</p>
<ul>
  <li><strong>Quando usar:</strong> quando o contrato de locação, prestação de serviços ou financiamento estipula expressamente o IGP-M como indexador de reajuste anual.</li>
  <li><strong>Série oficial no Banco Central (SGS):</strong> código <code>189</code>.</li>
</ul>

<h2>5. CDI: a régua da renda fixa e aplicações bancárias</h2>
<p>O <strong>Certificado de Depósito Interbancário (CDI)</strong> acompanha de perto a Taxa Selic (normalmente cerca de 0,10 ponto percentual abaixo dela). Ele mede o juro das operações diárias entre bancos e serve como referência para CDBs, LCIs, LCAs, fundos DI e contas remuneradas.</p>
<ul>
  <li><strong>Quando usar:</strong> para descobrir quanto um valor teria rendido se estivesse aplicado a 100% do CDI no período escolhido e comparar com a inflação ou com a poupança.</li>
  <li><strong>Série oficial no Banco Central (SGS):</strong> código <code>4391</code>.</li>
</ul>

<h2>6. Quadro comparativo rápido para não errar na escolha</h2>
<div class="guide-tbl-wrap"><table class="guide-tbl">
  <thead><tr><th>Objetivo do Cálculo</th><th>Índice Mais Indicado</th><th>Órgão Responsável</th></tr></thead>
  <tbody>
    <tr><td>Medir perda do poder de compra / inflação</td><td><strong>IPCA</strong></td><td>IBGE</td></tr>
    <tr><td>Atualizar tributos federais / ações judiciais</td><td><strong>Taxa Selic</strong></td><td>Banco Central</td></tr>
    <tr><td>Conferir reajuste de contrato de aluguel antigo</td><td><strong>IGP-M</strong> (ou IPCA se previsto)</td><td>FGV</td></tr>
    <tr><td>Estimar rendimento de CDB / conta remunerada</td><td><strong>CDI</strong></td><td>B3 / Banco Central</td></tr>
  </tbody>
</table></div>

<h2>7. Cuidado com o mês final ainda não divulgado</h2>
<p>Os índices mensais como IPCA e IGP-M são divulgados apenas após o fechamento do mês de referência (por exemplo, o IPCA de um mês costuma sair por volta do dia 10 do mês seguinte). Por isso, ao usar a <a href="/correcao-monetaria.html">Calculadora de Atualização de Valores do Jornal De Boas</a>, sempre confira a linha de rodapé gerada junto ao resultado: ela mostra exatamente qual foi o primeiro e o último mês efetivamente divulgado pelo Banco Central e aplicado na conta.</p>

<div class="box"><strong>Nota legal:</strong> os resultados exibidos em nossas calculadoras utilizam diretamente as séries públicas oficiais do Banco Central do Brasil (SGS) com capitalização composta mensal para fins informativos. Em processos judiciais ou liquidações contábeis formais, confirme sempre os critérios específicos da sentença ou do contrato com um advogado ou contador.</div>
""",
    },
    {
        "slug": "como-passar-em-concursos-publicos-2027",
        "kicker": "Carreira Pública · Estratégia 2027",
        "category": "Concursos & Estudos",
        "read_min": 8,
        "title": "Como Passar em Concursos Públicos em 2027: Estratégia, Perfil das Bancas e Ciclo de Estudos",
        "description": "Guia prático e realista para quem quer conquistar uma vaga pública em 2027: como escolher área, entender o estilo de Cebraspe, FGV, FCC e Vunesp e montar um ciclo sustentável.",
        "keywords": "como passar em concurso publico 2027, ciclo de estudos concurso, perfil bancas cebraspe fgv fcc vunesp, estrategia concurso publico, planejamento de estudos, concursos 2027, Jornal De Boas",
        "cta_href": "/concursos.html",
        "cta_label": "🏛️ Acessar o Radar de Concursos Atualizado a Cada Hora",
        "faq": [
            ("Quantas horas por dia preciso estudar para passar em concurso?",
             "Mais importante do que estudar 10 horas em um dia e abandonar na semana seguinte é a constância: 2 a 4 horas líquidas por dia com revisão e questões diárias geram resultados muito mais sólidos em médio prazo."),
            ("Devo esperar o edital sair para começar a estudar?",
             "Para concursos concorridos (carreiras fiscal, jurídica, policial, tribunais e diplomacia), o ideal é construir a base no pré-edital. O pós-edital serve principalmente para lapidar disciplinas específicas, revisar e resolver provas da banca."),
        ],
        "body_html": """
<p>O calendário de concursos públicos em 2027 segue aquecido nas esferas federal, estadual e municipal, com oportunidades que vão do nível médio a carreiras de Estado com remuneração inicial acima de R$ 20 mil e R$ 30 mil. No entanto, quem já tentou estudar sem método sabe que abrir editais aleatórios e assistir a dezenas de horas de aula sem revisão raramente leva à aprovação.</p>

<p>Neste guia direto ao ponto do Jornal De Boas, reunimos os pilares práticos adotados pelos candidatos mais consistentes: definição clara de área, leitura estratégica do estilo das principais bancas brasileiras, organização por ciclo de estudos e controle de desempenho por questões.</p>

<h2>1. Pare de "atirar para todo lado": escolha uma área de estudo</h2>
<p>Um dos erros mais comuns do iniciante é migrar de um edital de Polícia Militar para um de Tribunal de Contas e, no mês seguinte, para a Receita Federal. Embora existam matérias comuns (Português, Direito Constitucional, Direito Administrativo e Raciocínio Lógico), cada grande carreira tem um núcleo duro específico:</p>
<ul>
  <li><strong>Área Fiscal e Controle (Receita, Sefaz, ISS, TCU, TCE, CGU):</strong> Contabilidade Geral e Avançada, Direito Tributário, Auditoria e Tecnologia da Informação.</li>
  <li><strong>Carreira Policial (PF, PRF, Polícias Civis e Penais):</strong> Direito Penal, Processual Penal, Legislação Penal Especial, Informática e Teste de Aptidão Física (TAF).</li>
  <li><strong>Tribunais e Área Administrativa (TRTs, TRFs, TREs, TJs):</strong> Regimento Interno, Direito do Trabalho/Eleitoral/Civil conforme o ramo e forte peso de redação ou estudo de caso.</li>
  <li><strong>Diplomacia, Comércio Exterior e Pesquisa (CACD, MDIC, IPEA, Banco Central):</strong> Economia, Política Internacional, Idiomas e provas discursivas de alto rigor analítico.</li>
</ul>
<p>Escolher uma área permite reaproveitar de 70% a 85% do estudo de um concurso para o próximo, encurtando drasticamente o tempo até a nomeação.</p>

<h2>2. Conheça o DNA das 4 maiores bancas organizadoras do Brasil</h2>
<p>Não basta dominar a teoria: você precisa treinar exatamente como a banca cobra o conteúdo. Cada organizadora possui um estilo próprio bem reconhecível:</p>
<div class="guide-tbl-wrap"><table class="guide-tbl">
  <thead><tr><th>Banca</th><th>Estilo de Prova</th><th>Ponto de Atenção</th></tr></thead>
  <tbody>
    <tr><td><strong>Cebraspe (antigo CESPE)</strong></td><td>Famosa pelo formato Certo/Errado (uma errada pode anular uma certa), mas também aplica múltipla escolha.</td><td>Cobra jurisprudência atualizada (STF/STJ) e exige disciplina para deixar em branco o que realmente não sabe.</td></tr>
    <tr><td><strong>FGV</strong></td><td>Enunciados longos, casos práticos e interpretação de texto exigente em Português.</td><td>Treine muito com provas anteriores da própria FGV — o estilo de Português é muito diferente das demais bancas.</td></tr>
    <tr><td><strong>FCC</strong></td><td>Objetiva, direta e muito fiel à letra da lei seca em concursos de tribunais.</td><td>A nota de corte costuma ser alta; pequenos detalhes literais de artigos e prazos decidem a classificação.</td></tr>
    <tr><td><strong>Vunesp</strong></td><td>Tradicional em São Paulo (TJ-SP, prefeituras e estaduais), com boa clareza textual.</td><td>Forte cobrança de gramática clássica, matemática prática e leitura atenta da legislação estadual/municipal.</td></tr>
  </tbody>
</table></div>

<h2>3. Por que o Ciclo de Estudos vence a grade fixa de dias da semana</h2>
<p>Planilhas rígidas do tipo "segunda-feira: Constitucional das 19h às 21h" costumam quebrar na primeira hora extra no trabalho ou imprevisto familiar, gerando culpa e abandono. O <strong>ciclo de estudos</strong> resolve isso: você define uma fila ordenada de blocos de 50 a 60 minutos (por exemplo: 2 blocos de Português, 2 de Administrativo, 2 de Constitucional, 2 da matéria específica) e simplesmente continua do bloco onde parou no dia seguinte.</p>
<p>Se hoje você só conseguiu estudar 1 hora, tudo bem — amanhã você retoma exatamente o próximo bloco da fila, mantendo todas as disciplinas girando em equilíbrio.</p>

<h2>4. A regra 40 / 40 / 20: teoria, questões e revisão</h2>
<p>Estudar de forma passiva (apenas ler PDF ou assistir a videoaulas) dá a falsa sensação de aprendizado. Para reter conteúdo de longo prazo, divida sua rotina em três pilares:</p>
<ul>
  <li><strong>40% Teoria enxuta:</strong> leia o material grifando apenas conceitos-chave, exceções e prazos.</li>
  <li><strong>40% Resolução de questões comentadas:</strong> resolva blocos de questões da banca logo após terminar cada tópico e anote o motivo de cada erro em um caderno de erros.</li>
  <li><strong>20% Revisão programada:</strong> revise seu caderno de erros e a lei seca periodicamente (24h, 7 dias e 30 dias) — é na revisão que o conteúdo passa para a memória definitiva.</li>
</ul>

<h2>5. Acompanhe o edital certo sem perder tempo com ruído</h2>
<p>No <a href="/concursos.html">Radar de Concursos do Jornal De Boas</a>, você pode filtrar editais abertos, autorizados e previstos por <strong>estado ou abrangência nacional</strong>, <strong>faixa salarial</strong> (de até R$ 10 mil até acima de R$ 30 mil), <strong>carreira</strong>, <strong>escolaridade</strong> e <strong>banca organizadora</strong>, além de simular quanto o cargo rende líquido na conta usando nossa <a href="/ferramentas.html">Central de Cálculos &amp; Finanças</a>.</p>

<div class="box"><strong>Transparência editorial:</strong> todas as dicas deste guia são independentes e gratuitas. Ao decidir por um concurso, consulte sempre o edital oficial publicado pela banca ou no Diário Oficial para confirmar datas, requisitos de formação e conteúdo programático.</div>
""",
    },
    {
        "slug": "rescisao-trabalhista-clt-direitos-fgts",
        "kicker": "Direitos Trabalhistas · Guia CLT 2027",
        "category": "Trabalho & Carreira",
        "read_min": 7,
        "title": "Rescisão Trabalhista CLT em 2027: Guia Completo de Verbas, Prazos, Multa de 40% do FGTS e Seguro-Desemprego",
        "description": "Entenda exatamente o que você tem direito a receber em cada tipo de desligamento (sem justa causa, pedido de demissão, acordo e justa causa), prazos de pagamento e cálculo da multa do FGTS.",
        "keywords": "rescisao trabalhista clt 2027, direitos demissao sem justa causa, pedido de demissao o que recebe, acordo trabalhista multa 20 fgts, prazo pagamento rescisao, seguro desemprego regras, Jornal De Boas",
        "cta_href": "/rescisao.html",
        "cta_label": "📄 Abrir Calculadora de Rescisão Trabalhista & FGTS",
        "faq": [
            ("Qual o prazo que a empresa tem para pagar a rescisão trabalhista?",
             "Pelo art. 477 da CLT, o empregador tem até 10 dias corridos contados a partir do término do contrato para efetuar o pagamento das verbas rescisórias e entregar os documentos para saque do FGTS e seguro-desemprego."),
            ("Quem pede demissão perde as férias vencidas e o 13º proporcional?",
             "Não. Mesmo no pedido de demissão, o trabalhador tem direito ao saldo de salário, 13º salário proporcional, férias vencidas (se houver) e férias proporcionais acrescidas de 1/3 constitucional."),
        ],
        "body_html": """
<p>O momento do encerramento de um contrato de trabalho costuma vir acompanhado de dúvidas urgentes: quanto devo receber, quais descontos são permitidos, em quantos dias o dinheiro precisa cair na conta e quando existe direito à multa do FGTS e ao seguro-desemprego?</p>

<p>Neste guia claro e objetivo do Jornal De Boas, organizamos todas as verbas previstas na Consolidação das Leis do Trabalho (CLT) conforme cada modalidade de desligamento, para que você consiga conferir seu Termo de Rescisão do Contrato de Trabalho (TRCT) com segurança.</p>

<h2>1. O que muda em cada tipo de desligamento</h2>
<p>A legislação brasileira prevê quatro cenários principais de encerramento do vínculo empregatício, e os direitos mudam significativamente entre eles:</p>
<div class="guide-tbl-wrap"><table class="guide-tbl">
  <thead><tr><th>Verba / Direito</th><th>Sem Justa Causa</th><th>Pedido de Demissão</th><th>Acordo (Art. 484-A)</th><th>Justa Causa</th></tr></thead>
  <tbody>
    <tr><td>Saldo de salário (dias trabalhados)</td><td>Sim</td><td>Sim</td><td>Sim</td><td>Sim</td></tr>
    <tr><td>Férias vencidas + 1/3</td><td>Sim</td><td>Sim</td><td>Sim</td><td>Sim</td></tr>
    <tr><td>Férias proporcionais + 1/3</td><td>Sim</td><td>Sim</td><td>Sim</td><td>Não</td></tr>
    <tr><td>13º salário proporcional</td><td>Sim</td><td>Sim</td><td>Sim</td><td>Não</td></tr>
    <tr><td>Aviso prévio indenizado</td><td>Sim (100%)</td><td>Não*</td><td>Sim (50%)</td><td>Não</td></tr>
    <tr><td>Multa sobre o FGTS</td><td>40%</td><td>Não</td><td>20%</td><td>Não</td></tr>
    <tr><td>Saque do saldo do FGTS</td><td>100%</td><td>Não</td><td>Até 80%</td><td>Não</td></tr>
    <tr><td>Seguro-Desemprego</td><td>Sim (se elegível)</td><td>Não</td><td>Não</td><td>Não</td></tr>
  </tbody>
</table></div>
<p><small>*No pedido de demissão, caso o trabalhador não cumpra o aviso prévio trabalhado de 30 dias e a empresa não o dispense do cumprimento, o empregador pode descontar o valor correspondente ao aviso prévio nas verbas rescisórias.</small></p>

<h2>2. Como calcular o aviso prévio proporcional (Lei nº 12.506/2011)</h2>
<p>Na demissão sem justa causa promovida pelo empregador, o aviso prévio começa em <strong>30 dias</strong> para quem tem até 1 ano de empresa e soma <strong>3 dias adicionais por ano completo trabalhado</strong> na mesma empregadora, até o teto de <strong>90 dias</strong> (atingido com 20 anos de casa). Esse período projetado também conta para o cálculo de 13º salário e férias proporcionais.</p>

<h2>3. Como funciona a multa de 40% do FGTS</h2>
<p>Todos os meses durante o contrato CLT, a empresa deposita o equivalente a 8% do salário bruto em uma conta vinculada do FGTS na Caixa (não é descontado do trabalhador). Na demissão sem justa causa, o empregador deve pagar uma multa indenizatória de <strong>40% sobre o total depositado durante todo o vínculo</strong> (mesmo que o trabalhador tenha feito saques anteriores, como saque-aniversário ou uso na casa própria — a base da multa continua sendo o saldo histórico para fins rescisórios).</p>
<p><strong>Atenção ao Saque-Aniversário:</strong> quem optou pela modalidade Saque-Aniversário do FGTS e é demitido sem justa causa continua recebendo normalmente a <strong>multa de 40%</strong>, mas o restante do saldo fica retido para os saques anuais (salvo medidas temporárias específicas editadas pelo governo).</p>

<h2>4. Prazo legal de pagamento e multa por atraso</h2>
<p>Independentemente do tipo de aviso prévio (trabalhado ou indenizado), o prazo legal da empresa para quitar todas as verbas rescisórias e entregar as guias de saque e seguro-desemprego é de <strong>até 10 dias corridos</strong> após o término do contrato. Se a empresa atrasar sem justificativa legal, o art. 477, § 8º, da CLT prevê multa em favor do trabalhador equivalente a um salário mensal.</p>

<h2>5. Regras resumidas do Seguro-Desemprego</h2>
<p>Tem direito ao benefício o trabalhador dispensado sem justa causa que não possua renda própria suficiente e cumpra o tempo mínimo de trabalho com carteira assinada:</p>
<ul>
  <li><strong>1ª solicitação:</strong> pelo menos 12 meses trabalhados nos últimos 18 meses.</li>
  <li><strong>2ª solicitação:</strong> pelo menos 9 meses trabalhados nos últimos 12 meses.</li>
  <li><strong>3ª solicitação em diante:</strong> pelo menos 6 meses trabalhados imediatamente anteriores à dispensa.</li>
</ul>
<p>Você pode simular rapidamente sua estimativa bruta na <a href="/rescisao.html">Calculadora de Rescisão Trabalhista &amp; FGTS do Jornal De Boas</a> e também verificar quanto equivalem seus descontos mensais na <a href="/ferramentas.html">Central de Cálculos &amp; Finanças</a>.</p>

<div class="box"><strong>Aviso legal:</strong> este conteúdo tem caráter estritamente informativo e educativo, não substituindo orientação jurídica trabalhista ou cálculo contábil oficial. Verbas específicas de convenção coletiva (adicionais noturno, insalubridade, horas extras habituais e médias de comissões) devem ser conferidas com o RH, sindicato ou advogado trabalhista.</div>
""",
    },
    {
        "slug": "guia-milhas-passagens-aereas-2027",
        "kicker": "Viagens Inteligentes · Guia 2027",
        "category": "Viagens & Economia",
        "read_min": 7,
        "title": "Milhas e Passagens Aéreas em 2027: Guia Prático para Economizar com Livelo, Esfera, Smiles, Latam Pass e Azul",
        "description": "Aprenda a calcular o valor real do milheiro, aproveitar transferências bonificadas de 80% a 100%, evitar pegadinhas de taxas de embarque e saber quando vale pagar em milhas ou em dinheiro.",
        "keywords": "guia milhas 2027, como acumular milhas, livelo esfera smiles latam pass azul, quanto vale 1000 milhas, transferencia bonificada milhas, passagem aerea barata, vale a pena usar milhas ou dinheiro, Jornal De Boas",
        "cta_href": "/promocoes.html",
        "cta_label": "✈️ Ver Promoções de Milhas & Passagens Confiáveis Hoje",
        "faq": [
            ("Qual é a regra básica para saber se uma emissão com milhas compensa?",
             "Multiplique a quantidade de milheiros (milhas divididas por 1.000) pelo valor de custo ou referência do milheiro, some as taxas de embarque em reais e compare com o preço da passagem pagante no mesmo voo."),
            ("Vale a pena transferir pontos do cartão sem promoção bonificada?",
             "Em geral, não. A maior vantagem do universo de milhas está nas campanhas de transferência bonificada (que oferecem bônus de 30% a 100%), reduzindo drasticamente o custo efetivo de cada passagem."),
        ],
        "body_html": """
<p>Viajar pagando menos — ou até emitindo passagens internacionais pelo preço de um voo nacional — não é privilégio de quem gasta fortunas no cartão de crédito. O segredo de quem realmente economiza com milhas está em entender uma conta matemática simples: <strong>quanto custa cada bloco de 1.000 milhas (o chamado milheiro)</strong> e em qual momento transferir os pontos.</p>

<p>Neste guia prático do Jornal De Boas, organizamos o funcionamento do ecossistema brasileiro de programas de fidelidade em 2027, sem fórmulas milagrosas e com foco total em economia real para o viajante comum.</p>

<h2>1. A diferença entre programas de banco e programas de companhias aéreas</h2>
<p>Muita gente confunde os dois níveis do sistema e acaba perdendo dinheiro ao trocar pontos por produtos em catálogos de loja (que costumam ter o pior retorno financeiro):</p>
<ul>
  <li><strong>Programas de bancos / pontos flexíveis (Livelo, Esfera, Itaú, C6, Caixa):</strong> onde seus pontos nascem a partir dos gastos no cartão ou compras bonificadas em lojas parceiras (como 5 a 10 pontos por real gasto em varejistas online). Os pontos ficam "estacionados" com flexibilidade.</li>
  <li><strong>Programas das companhias aéreas (Smiles, Latam Pass e Azul Fidelidade):</strong> onde as passagens são efetivamente emitidas. A regra de ouro é <strong>só transferir seus pontos do banco para a companhia aérea durante uma promoção de transferência bonificada</strong> ou quando você já encontrou uma emissão excelente disponível.</li>
</ul>

<h2>2. A matemática do milheiro: como nunca mais fazer mau negócio</h2>
<p>Antes de emitir qualquer passagem com milhas, faça a conferência de 30 segundos:</p>
<p><strong>Custo real em milhas = (Milhas pedidas ÷ 1.000) × Valor de referência do milheiro + Taxas de embarque.</strong></p>
<p>Veja um exemplo prático: imagine um trecho São Paulo – Salvador custando <strong>R$ 890 em dinheiro</strong> (já com taxas) ou <strong>24.000 milhas + R$ 65 de taxa de embarque</strong>. Se o custo médio do seu milheiro naquele programa for de R$ 20,00:</p>
<ul>
  <li>Custo das milhas: 24 × R$ 20,00 = R$ 480,00</li>
  <li>Mais taxas de embarque: R$ 480,00 + R$ 65,00 = <strong>R$ 545,00</strong></li>
  <li><strong>Economia real: R$ 345,00 (38,7% mais barato que em dinheiro!)</strong></li>
</ul>
<p>Por outro lado, se o mesmo voo custasse R$ 420 em dinheiro em uma tarifa promocional, emitir por 24.000 milhas + taxas seria prejuízo — valeria muito mais pagar no cartão e guardar as milhas para uma data cara ou feriado prolongado. Você pode fazer essa conta automaticamente na aba <strong>Milhas × Dinheiro</strong> da nossa <a href="/ferramentas.html?aba=milhas">Central de Cálculos</a>.</p>

<h2>3. Três formas legais e gratuitas de multiplicar pontos sem gastar mais</h2>
<ul>
  <li><strong>Compras bonificadas no dia a dia:</strong> antes de comprar um eletrodoméstico, tênis, livro ou item de farmácia online, confira se Livelo, Esfera ou o shopping do seu banco estão oferecendo de 4 a 10 pontos por real na loja oficial. Você compra o mesmo produto pelo mesmo preço e acumula milhares de pontos extras.</li>
  <li><strong>Planejamento pelos feriados prolongados:</strong> passagens em feriados disparam em dinheiro perto da data, mas com 3 a 6 meses de antecedência surgem ótimas tabelas de resgate. Consulte nosso calendário de <a href="/feriados.html">Próximos Feriados &amp; Pontes</a> para se antecipar.</li>
  <li><strong>Atenção à validade e à taxa de transferência:</strong> verifique sempre a data de expiração dos pontos e lembre que transferir sem bônus desperdiça a maior alavanca do programa.</li>
</ul>

<h2>4. Cuidados essenciais contra golpes de milhas e passagens</h2>
<p>Desconfie sempre de perfis desconhecidos em redes sociais vendendo passagens "pela metade do preço" via Pix adiantado ou pedindo acesso à sua conta bancária. Prefira sempre emitir diretamente nos sites oficiais das companhias aéreas ou agências reconhecidas, e acompanhe apenas alertas verificados de portais confiáveis no nosso <a href="/promocoes.html">Caçador de Promoções &amp; Milhas</a>.</p>

<div class="box"><strong>Nota informativa:</strong> regras de programas de fidelidade, validade de pontos, taxas de embarque e campanhas promocionais podem mudar sem aviso prévio por decisão das companhias aéreas e bancos. Leia sempre o regulamento oficial da campanha antes de transferir pontos.</div>
""",
    },
    {
        "slug": "salario-liquido-inss-irrf-holerite-2027",
        "kicker": "Salário & Impostos · Guia do Holerite",
        "category": "Finanças Pessoais",
        "read_min": 6,
        "title": "Salário Líquido em 2027: Como Entender Cada Desconto do Holerite (INSS, IRRF e Alíquota Efetiva)",
        "description": "Aprenda passo a passo como funcionam as tabelas progressivas de INSS e Imposto de Renda Retido na Fonte (IRRF), por que mudar de faixa não reduz seu salário líquido e como conferir seu contracheque.",
        "keywords": "salario liquido 2027, como calcular inss progressivo, tabela irrf 2027, aliquota efetiva imposto de renda, conferir holerite descontos, deducao dependente irrf, Jornal De Boas",
        "cta_href": "/ferramentas.html",
        "cta_label": "💼 Simular Salário Líquido, INSS e IRRF na Central de Cálculos",
        "faq": [
            ("Se eu ganhar um aumento e mudar de faixa do IRRF, posso passar a receber menos líquido?",
             "Não! Tanto o INSS quanto o IRRF são progressivos: a alíquota mais alta incide apenas sobre a parcela do salário que ultrapassa o limite da faixa anterior, nunca sobre o salário inteiro."),
            ("O desconto do INSS entra antes ou depois do cálculo do Imposto de Renda?",
             "Sempre antes. O valor descontado do INSS (assim como a dedução legal por dependentes ou o desconto simplificado mensal, o que for mais vantajoso) é abatido da base antes de aplicar a tabela do IRRF."),
        ],
        "body_html": """
<p>Receber uma proposta de emprego ou conferir a remuneração de um edital de concurso público gera imediatamente a mesma pergunta: <strong>quanto desse salário bruto realmente cai líquido na conta todo mês?</strong> Muita gente olha apenas para a alíquota máxima da tabela do Imposto de Renda (27,5%) e imagina que vai perder quase um terço do salário — o que não é verdade.</p>

<p>Neste guia prático do Jornal De Boas, explicamos de forma transparente como o cálculo progressivo do INSS e do Imposto de Renda funciona no seu holerite e como conferir se os descontos estão corretos.</p>

<h2>1. O mito da "alíquota cheia": entenda o cálculo progressivo</h2>
<p>No Brasil, tanto a contribuição previdenciária (INSS) quanto o Imposto de Renda Retido na Fonte (IRRF) seguem o modelo <strong>progressivo por faixas</strong>. Isso significa que seu salário é fatiado em degraus:</p>
<ul>
  <li>A primeira fatia (até o primeiro limite) paga a alíquota mais baixa (ou é isenta, no caso do IR).</li>
  <li>A segunda fatia paga apenas sobre o pedaço que está dentro do segundo degrau.</li>
  <li>Apenas a parcela que excede o último degrau sofre a alíquota máxima.</li>
</ul>
<p>Por causa dessa mecânica — e da <em>parcela a deduzir</em> usada na fórmula oficial da Receita Federal — a sua <strong>alíquota efetiva</strong> (o percentual real descontado do total bruto) é sempre consideravelmente menor do que a alíquota nominal da faixa em que você se enquadra.</p>

<h2>2. Passo 1 do contracheque: contribuição ao INSS (com teto!)</h2>
<p>O primeiro desconto obrigatório da folha CLT é o INSS, com alíquotas progressivas de 7,5%, 9%, 12% e 14% até o <strong>teto previdenciário</strong> vigente. Um detalhe importante: quem ganha acima do teto do INSS <strong>não paga 14% sobre o que excede o teto</strong> — o desconto trava no valor máximo da contribuição mensal.</p>

<h2>3. Passo 2 do contracheque: base de cálculo do IRRF</h2>
<p>Depois de apurar o INSS, chega a vez do Imposto de Renda Retido na Fonte. A base de cálculo é obtida subtraindo do salário bruto as deduções legais (INSS + valor fixo por dependente legal + pensão alimentícia judicial) — ou aplicando o <strong>desconto simplificado mensal</strong> automático quando ele resultar em menos imposto para o trabalhador.</p>
<p><strong>Dica prática para dependentes:</strong> cônjuge, filhos ou enteados até 21 anos (ou até 24 se cursando ensino superior ou escola técnica) podem ser incluídos como dependentes na folha, reduzindo o IR retido mês a mês. Apenas verifique com seu cônjuge para não declarar o mesmo dependente nas duas declarações anuais.</p>

<h2>4. Outros descontos comuns no holerite que você deve observar</h2>
<ul>
  <li><strong>Vale-Transporte:</strong> a empresa pode descontar até o limite de 6% do salário básico (nunca acima do valor real das passagens fornecidas).</li>
  <li><strong>Vale-Refeição / Alimentação e Plano de Saúde:</strong> seguem as regras do PAT (Programa de Alimentação do Trabalhador) e da política interna ou convenção coletiva.</li>
  <li><strong>FGTS não é descontado do seu salário:</strong> ele aparece no rodapé do holerite apenas para conferência, pois é pago integralmente pela empresa.</li>
</ul>

<h2>5. Use a simulação ao negociar salário ou escolher concursos</h2>
<p>Ao comparar uma vaga CLT com benefícios e uma proposta PJ, ou ao avaliar dois editais de concursos diferentes, faça sempre a conta pelo valor líquido anual (somando 13º salário, adicional de 1/3 de férias e FGTS). Você pode testar diferentes cenários agora mesmo na nossa <a href="/ferramentas.html">Central de Cálculos &amp; Finanças</a> e ver oportunidades compatíveis no <a href="/concursos.html">Radar de Concursos</a>.</p>

<div class="box"><strong>Aviso informativo:</strong> faixas salariais do INSS e limites de isenção do IRRF passam por atualizações periódicas definidas pelo governo federal e pela Receita Federal. Use nossas calculadoras como referência rápida e consulte sempre seu holerite oficial ou um contador para declarações fiscais.</div>
""",
    },
    {
        "slug": "aposentadoria-inss-e-regras-mei-2027",
        "kicker": "Previdência & Empreendedorismo · 2027",
        "category": "Previdência & MEI",
        "read_min": 7,
        "title": "Aposentadoria pelo INSS e Regras do MEI em 2027: Guia Completo de Contribuição, Teto e Planejamento",
        "description": "Entenda as regras gerais da aposentadoria por idade no INSS, a diferença entre contribuir como MEI (5%) e complementar para 20%, o limite anual do MEI e como consultar o extrato CNIS.",
        "keywords": "aposentadoria inss 2027, regras mei 2027, teto faturamento mei, guia das mei, complementar inss mei, extrato cnis meu inss, planejamento previdenciario, Jornal De Boas",
        "cta_href": "/inss-mei.html",
        "cta_label": "🏛️ Abrir Simulador de Aposentadoria (INSS) & Controle MEI",
        "faq": [
            ("Quem contribui apenas como MEI se aposenta com qual valor?",
             "A contribuição padrão do MEI (5% sobre o salário mínimo incluída na guia DAS) dá direito à aposentadoria por idade no valor de 1 salário mínimo. Para contar tempo para outras regras ou buscar valor maior, é necessário complementar a alíquota."),
            ("O que acontece se o MEI ultrapassar o limite anual de R$ 81 mil?",
             "Se ultrapassar em até 20%, paga um DAS complementar sobre o excedente e migra para Microempresa (ME) no ano seguinte. Se ultrapassar mais de 20%, o desenquadramento pode ser retroativo ao início do ano, gerando impostos e multas."),
        ],
        "body_html": """
<p>Milhões de brasileiros trabalham hoje por conta própria como Microempreendedores Individuais (MEI) ou combinam períodos de carteira assinada (CLT) com contribuições autônomas. Mesmo assim, muitos só olham para o extrato previdenciário quando já estão perto de parar de trabalhar — descobrindo tarde demais contribuições em aberto, vínculos sem registro ou limites de faturamento ultrapassados.</p>

<p>Neste guia direto do Jornal De Boas, explicamos as regras essenciais da aposentadoria por idade no INSS, os direitos incluídos na guia DAS do MEI e os cuidados indispensáveis para não ter surpresas com a Receita Federal.</p>

<h2>1. Regra geral da aposentadoria por idade no INSS</h2>
<p>Após a reforma da Previdência (Emenda Constitucional nº 103/2019), a regra permanente para quem começou a contribuir depois de novembro de 2019 estabelece dois requisitos cumulativos:</p>
<ul>
  <li><strong>Mulheres:</strong> 62 anos de idade + mínimo de 15 anos de contribuição.</li>
  <li><strong>Homens:</strong> 65 anos de idade + mínimo de 20 anos de contribuição (para quem já contribuía antes da reforma de 2019, o tempo mínimo permanece em 15 anos na regra de transição por idade).</li>
</ul>
<p>Quem já contribuía antes de 2019 também pode se enquadrar nas regras de transição (pontos, idade mínima progressiva ou pedágios de 50% e 100%). Por isso, o primeiro passo de qualquer planejamento é baixar o extrato <strong>CNIS</strong> gratuitamente no portal ou aplicativo oficial <em>Meu INSS</em>.</p>

<h2>2. O que está incluído na guia mensal DAS do MEI</h2>
<p>O MEI paga uma guia mensal simplificada (DAS) com vencimento todo dia 20, composta por 5% do salário mínimo para o INSS mais uma pequena taxa fixa de ICMS (comércio/indústria) e/ou ISS (serviços). Mantendo a guia em dia e cumprindo a carência exigida em lei, o empreendedor garante cobertura previdenciária:</p>
<ul>
  <li>Aposentadoria por idade (no valor de 1 salário mínimo);</li>
  <li>Auxílio por incapacidade temporária (antigo auxílio-doença);</li>
  <li>Salário-maternidade;</li>
  <li>Pensão por morte e auxílio-reclusão para os dependentes.</li>
</ul>

<h2>3. Como funciona o limite de faturamento do MEI (cuidado com a proporcionalidade!)</h2>
<p>O teto vigente do MEI é de <strong>R$ 81.000,00 por ano</strong> — mas atenção a um erro muito frequente: <strong>para quem abriu o CNPJ no meio do ano, o limite é proporcional</strong> aos meses de atividade (R$ 6.750,00 por mês ativo). Se você abriu o MEI em julho (6 meses no ano), seu limite naquele primeiro ano é de R$ 40.500,00, e não R$ 81 mil.</p>
<p>Lembre também que o limite considera o <strong>faturamento bruto</strong> (tudo o que entrou de vendas ou serviços, via Pix, cartão ou nota fiscal), e não o lucro líquido após pagar fornecedores.</p>

<h2>4. Três hábitos simples que protegem seu futuro financeiro</h2>
<ul>
  <li><strong>Confira seu CNIS uma vez por ano:</strong> verifique se todos os empregos anteriores e guias DAS aparecem sem pendências ("indicadores") no Meu INSS.</li>
  <li><strong>Separe conta PF e conta PJ:</strong> misturar gastos pessoais com o faturamento do MEI dificulta o controle do teto anual e a declaração anual obrigatória (DASN-SIMEI).</li>
  <li><strong>Monte uma reserva própria complementar:</strong> mesmo contribuindo para o INSS, acumular uma reserva mensal em renda fixa segura (como Tesouro Selic ou CDB com liquidez) multiplica sua tranquilidade. Simule o efeito dos juros no tempo na aba <strong>Juros Compostos / CDB</strong> da nossa <a href="/ferramentas.html?aba=juros">Central de Cálculos</a> e acompanhe seu enquadramento no <a href="/inss-mei.html">Simulador INSS &amp; MEI</a>.</li>
</ul>

<div class="box"><strong>Aviso informativo:</strong> regras previdenciárias e valores de teto do MEI estão sujeitos a alterações legislativas. Este guia não substitui análise individualizada no portal oficial Meu INSS nem consultoria de contador ou advogado previdenciário.</div>
""",
    },
    {
        "slug": "jornalismo-construtivo-saude-mental-noticias",
        "kicker": "Editorial & Bem-Estar · Jornal De Boas",
        "category": "Jornalismo Construtivo",
        "read_min": 6,
        "title": "Jornalismo Construtivo na Prática: Por Que Consumir Notícias Positivas Verificadas Reduz a Ansiedade e Melhora Decisões",
        "description": "Entenda o movimento global de jornalismo construtivo e de soluções, por que o excesso de manchetes alarmistas (doomscrolling) afeta o foco e como o Jornal De Boas faz sua curadoria independente.",
        "keywords": "jornalismo construtivo, jornalismo de solucoes, noticias positivas saude mental, evitar doomscrolling, noticias boas verificadas, linha editorial Jornal De Boas",
        "cta_href": "/",
        "cta_label": "📰 Ler as Notícias que Fazem Bem de Hoje na Capa",
        "faq": [
            ("Jornalismo construtivo significa ignorar os problemas do mundo?",
             "Não. O jornalismo construtivo reconhece a importância do noticiário tradicional, mas escolhe iluminar soluções comprovadas, avanços científicos, políticas públicas eficazes e progresso humano verificável, evitando sensacionalismo e violência gratuita."),
            ("Como o Jornal De Boas verifica as notícias publicadas?",
             "A curadoria combina fontes públicas e instituições científicas reconhecidas (como Agência Brasil, Fiocruz, ONU News, NASA, MIT News e veículos jornalísticos tradicionais), sempre com crédito visível e link direto para a fonte original."),
        ],
        "body_html": """
<p>Você já fechou o celular depois de dez minutos lendo manchetes e sentiu um aperto no peito, cansaço mental ou a impressão de que nada está dando certo no mundo? Esse fenômeno ganhou até nome entre pesquisadores de comunicação e psicologia: <strong>doomscrolling</strong> — o hábito de rolar continuamente por feeds dominados por crises, violência e polarização.</p>

<p>O problema não é estar informado. Estar bem informado é fundamental para a cidadania. O desequilíbrio acontece porque o cérebro humano evoluiu para prestar atenção imediata a ameaças (o chamado <em>viés da negatividade</em>), e algoritmos de redes sociais amplificam aquilo que gera indignação ou medo instantâneo. Como resultado, avanços reais e silenciosos — novas vacinas, descobertas médicas, energia limpa batendo recordes, cooperação internacional e iniciativas locais que funcionam — acabam enterrados no rodapé.</p>

<h2>1. O que é o Jornalismo Construtivo (e o que ele NÃO é)</h2>
<p>O <strong>jornalismo construtivo</strong> (ou jornalismo de soluções) é uma abordagem editorial estudada em universidades e adotada por redações premiadas na Europa e nas Américas. Ele parte de três princípios claros:</p>
<ul>
  <li><strong>Rigor factual acima de tudo:</strong> não se trata de "positividade tóxica", frases motivacionais vazias ou ficção. Cada fato precisa ser real, verificável e publicado por instituições ou veículos sérios.</li>
  <li><strong>Foco em soluções e avanços mensuráveis:</strong> além de noticiar o que aconteceu, destaca descobertas científicas, políticas públicas com resultado concreto, conservação ambiental e avanços na saúde.</li>
  <li><strong>Complementaridade, não negação:</strong> o jornalismo investigativo tradicional continua indispensável para fiscalizar o poder e denunciar problemas. O jornalismo construtivo existe como <em>contraponto saudável</em> para que o leitor enxergue o retrato completo do mundo — e não apenas metade dele.</li>
</ul>

<h2>2. Três benefícios práticos de equilibrar sua dieta de informação</h2>
<ul>
  <li><strong>Menos fadiga mental logo cedo:</strong> começar o dia lendo avanços em ciência, educação, saúde e utilidades práticas (em vez de violência policial ou brigas partidárias) preserva clareza mental e reduz níveis de estresse percebido.</li>
  <li><strong>Visão mais realista do progresso humano:</strong> nas últimas décadas, a medicina, a energia renovável, o acesso à educação e a expectativa de vida deram saltos históricos que raramente viram manchete escandalosa justamente porque acontecem de forma gradual.</li>
  <li><strong>Decisões mais racionais na vida prática:</strong> quem consome informação equilibrada e ferramentas objetivas (como simuladores financeiros, calendário e acompanhamento de oportunidades de carreira) toma decisões baseadas em dados, e não em pânico.</li>
</ul>

<h2>3. Como funciona a curadoria do Jornal De Boas</h2>
<p>O <strong>Jornal De Boas</strong> nasceu exatamente com essa missão: ser um respiro confiável, rápido e agradável de ler. Nossa arquitetura combina:</p>
<ul>
  <li><strong>Produção editorial própria:</strong> guias práticos aprofundados sobre finanças, carreira pública, direitos trabalhistas e bem-estar, acompanhados por nossa <a href="/ferramentas.html">Central de Cálculos &amp; Finanças</a> 100% gratuita.</li>
  <li><strong>Curadoria rigorosa de fontes verificadas:</strong> monitoramos continuamente agências públicas, institutos de pesquisa e veículos reconhecidos no Brasil e no mundo, descartando automaticamente pautas de violência, sensacionalismo, fofoca ou ataques partidários.</li>
  <li><strong>Respeito total à autoria e à transparência:</strong> toda notícia curada identifica claramente o veículo ou instituição de origem e oferece acesso direto à fonte original, além de leitura acessível em português, inglês e espanhol.</li>
</ul>

<p>Para conhecer em detalhes nossos critérios de independência, política de remoção rápida e conformidade com a LGPD, visite nossa página <a href="/sobre.html">Sobre &amp; Política Editorial</a>.</p>
""",
    },
]


GUIDE_CSS = """
  <style>
    .guide-meta{display:flex;flex-wrap:wrap;gap:8px 16px;font-size:.82rem;color:var(--ink-3);font-weight:600;margin-bottom:20px;padding-bottom:14px;border-bottom:1px solid var(--border)}
    .guide-article h2{font-family:var(--font-masthead);font-size:1.38rem;font-weight:800;margin:28px 0 10px;color:var(--ink);line-height:1.25}
    .guide-article p,.guide-article li{font-family:var(--font-serif);font-size:1.08rem;line-height:1.82;color:var(--ink-2)}
    .guide-article p:first-of-type::first-letter{font-family:var(--font-masthead);font-size:3.1rem;font-weight:900;float:left;line-height:.85;padding-right:10px;padding-top:4px;color:var(--accent)}
    .guide-article ul{margin:10px 0 18px 22px}
    .guide-article li{margin-bottom:8px}
    .guide-tbl-wrap{overflow-x:auto;margin:18px 0;border:1px solid var(--border);border-radius:14px}
    .guide-tbl{width:100%;border-collapse:collapse;font-family:var(--font-sans);font-size:.88rem}
    .guide-tbl th{background:var(--bg);padding:11px 14px;text-align:left;font-weight:800;color:var(--ink);border-bottom:1px solid var(--border)}
    .guide-tbl td{padding:10px 14px;border-bottom:1px solid var(--border);color:var(--ink-2)}
    .guide-tbl tr:last-child td{border-bottom:0}
    .guide-cta{margin:24px 0;padding:18px 22px;border-radius:16px;background:linear-gradient(125deg,rgba(5,150,105,.09),rgba(2,132,199,.08));border:1px solid rgba(5,150,105,.25);display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap}
    .guides-hub-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:18px}
    .g-card{position:relative;overflow:hidden;display:flex;flex-direction:column;gap:10px;padding:22px;border-radius:18px;background:var(--surface);border:1px solid var(--border);text-decoration:none;color:var(--ink);box-shadow:0 10px 28px -16px rgba(14,31,27,.12);transition:transform .24s ease,border-color .24s ease,box-shadow .24s ease}
    .g-card::after{content:"";position:absolute;inset:0;background:linear-gradient(115deg,transparent 30%,rgba(255,255,255,.32) 50%,transparent 70%);transform:translateX(-125%);transition:transform .7s cubic-bezier(.22,1,.36,1);pointer-events:none}
    .g-card:hover{transform:translateY(-4px);border-color:var(--accent);box-shadow:0 18px 36px -18px rgba(5,150,105,.22)}
    .g-card:hover::after{transform:translateX(125%)}
    .g-card .g-cat{font-size:.72rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--accent)}
    .g-card h3{font-family:var(--font-serif);font-size:1.2rem;font-weight:700;line-height:1.28;color:var(--ink);margin:0}
    .g-card p{font-size:.88rem;line-height:1.55;color:var(--ink-2);margin:0}
    .g-card .g-foot{margin-top:auto;padding-top:10px;border-top:1px solid var(--border);display:flex;justify-content:space-between;font-size:.76rem;color:var(--ink-3);font-weight:700}
  </style>"""


def build_original_guides(cfg: dict, page_fn: Callable, out_dir: Path) -> list[dict]:
    """Gera /guias.html e os 8 artigos originais longos em /guias/<slug>.html."""
    base = cfg["siteUrl"]
    today = date.today().isoformat()
    today_br = date.today().strftime("%d/%m/%Y")
    guias_dir = out_dir / "guias"
    guias_dir.mkdir(parents=True, exist_ok=True)

    generated: list[dict] = []

    for g in GUIDES:
        rel_path = f"/guias/{g['slug']}.html"
        full_url = f"{base}{rel_path}"

        schema = [
            {
                "@context": "https://schema.org",
                "@type": "Article",
                "headline": g["title"],
                "description": g["description"],
                "image": [f"{base}/og-image.jpg"],
                "datePublished": today,
                "dateModified": today,
                "inLanguage": "pt-BR",
                "author": {"@type": "Organization", "name": "Redação Jornal De Boas", "url": f"{base}/sobre.html"},
                "publisher": {
                    "@type": "Organization",
                    "name": "Jornal De Boas",
                    "logo": {"@type": "ImageObject", "url": f"{base}/icon-512.png"},
                },
                "mainEntityOfPage": {"@type": "WebPage", "@id": full_url},
            },
            {
                "@context": "https://schema.org",
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Jornal De Boas", "item": f"{base}/"},
                    {"@type": "ListItem", "position": 2, "name": "Guias Originais", "item": f"{base}/guias.html"},
                    {"@type": "ListItem", "position": 3, "name": g["title"], "item": full_url},
                ],
            },
            {
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                    for q, a in g["faq"]
                ],
            },
        ]

        other_cards = "".join(
            f'<a class="g-card" href="/guias/{o["slug"]}.html">'
            f'<span class="g-cat">{_esc(o["category"])}</span>'
            f'<h3>{_esc(o["title"])}</h3>'
            f'<div class="g-foot"><span>Leitura: {o["read_min"]} min</span><span style="color:var(--accent)">Ler guia →</span></div>'
            f'</a>'
            for o in [item for item in GUIDES if item["slug"] != g["slug"]][:4]
        )

        faq_html = "".join(
            f'<p><strong>{_esc(q)}</strong><br />{_esc(a)}</p>'
            for q, a in g["faq"]
        )

        extra_head = f"""
  <meta name="keywords" content="{_esc(g['keywords'])}" />
  <link rel="canonical" href="{_esc(full_url)}" />
  <meta property="og:type" content="article" />
  <meta property="og:title" content="{_esc(g['title'])} — Jornal De Boas" />
  <meta property="og:description" content="{_esc(g['description'])}" />
  <meta property="og:url" content="{_esc(full_url)}" />
  <meta property="og:image" content="{base}/og-image.jpg" />
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>{GUIDE_CSS}"""

        body = f"""<article class="card guide-article">
    <div class="kicker"><a href="/guias.html" style="color:var(--accent);text-decoration:none">← Todos os Guias Originais</a> · {_esc(g['kicker'])}</div>
    <h1>{_esc(g['title'])}</h1>
    <p class="lead">{_esc(g['description'])}</p>
    <div class="guide-meta">
      <span>✍️ Por <strong>Redação Jornal De Boas</strong> (Conteúdo 100% Original)</span>
      <span>📅 Atualizado em {today_br}</span>
      <span>⏱️ Leitura de {g['read_min']} min</span>
    </div>

    <div class="guide-cta">
      <div style="font-size:.92rem;color:var(--ink)"><strong>Ferramenta prática gratuita relacionada a este guia:</strong> simule seu cenário em segundos.</div>
      <a class="btn" href="{_esc(g['cta_href'])}">{_esc(g['cta_label'])}</a>
    </div>

    <div class="ad-slot" data-slot="top" aria-hidden="true"></div>
    {g['body_html']}

    <h2>Perguntas Frequentes</h2>
    {faq_html}

    <div class="guide-cta" style="margin-bottom:0">
      <div style="font-size:.92rem;color:var(--ink)"><strong>Coloque este guia em prática agora:</strong></div>
      <a class="btn" href="{_esc(g['cta_href'])}">{_esc(g['cta_label'])}</a>
    </div>
  </article>

  <div class="ad-slot" data-slot="middle" aria-hidden="true"></div>

  <section class="related">
    <h2>Outros Guias Originais do Jornal De Boas</h2>
    <div class="guides-hub-grid">{other_cards}</div>
  </section>"""

        html_out = page_fn(g["title"], g["description"], body, extra_head=extra_head)
        (guias_dir / f"{g['slug']}.html").write_text(html_out, encoding="utf-8")
        generated.append({"path": rel_path, "lastmod": today, "url": full_url, "title": g["title"]})

    # Página Hub /guias.html
    hub_schema = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Guias Completos & Análises Originais — Jornal De Boas",
        "url": f"{base}/guias.html",
        "description": "Artigos aprofundados e 100% originais sobre finanças pessoais, financiamentos SAC/Price, correção monetária, concursos públicos, direitos CLT, INSS/MEI, milhas e jornalismo construtivo.",
        "inLanguage": "pt-BR",
    }
    hub_cards = "".join(
        f'<a class="g-card" href="/guias/{g["slug"]}.html">'
        f'<span class="g-cat">{_esc(g["category"])} · {g["read_min"]} min</span>'
        f'<h3>{_esc(g["title"])}</h3>'
        f'<p>{_esc(g["description"])}</p>'
        f'<div class="g-foot"><span>Redação Jornal De Boas</span><span style="color:var(--accent)">Ler guia completo →</span></div>'
        f'</a>'
        for g in GUIDES
    )
    hub_head = f"""
  <meta name="keywords" content="guias praticos financas, guias concursos 2027, tabela sac price guia, correcao monetaria selic ipca, direitos clt rescisao, guia milhas 2027, salario liquido holerite, inss mei 2027, jornalismo construtivo, Jornal De Boas" />
  <link rel="canonical" href="{base}/guias.html" />
  <meta property="og:title" content="Guias Completos &amp; Análises Originais — Jornal De Boas" />
  <meta property="og:description" content="Conteúdo 100% autoral, claro e aprofundado sobre finanças, concursos, carreira, viagens e bem-estar." />
  <meta property="og:image" content="{base}/og-image.jpg" />
  <script type="application/ld+json">{json.dumps(hub_schema, ensure_ascii=False)}</script>{GUIDE_CSS}"""

    hub_body = f"""<section class="card" style="margin-bottom:24px">
    <div class="kicker">● Produção Editorial 100% Original · Jornal De Boas</div>
    <h1>Guias Completos &amp; Análises Práticas (2027)</h1>
    <p class="lead" style="margin-bottom:0">Artigos profundos, claros e sem enrolação escritos pela equipe editorial do <strong>Jornal De Boas</strong> para ajudar você a tomar melhores decisões em finanças, carreira pública, trabalho, viagens e bem-estar.</p>
  </section>
  <div class="ad-slot" data-slot="top" aria-hidden="true"></div>
  <section class="guides-hub-grid">{hub_cards}</section>
  <div class="ad-slot" data-slot="middle" aria-hidden="true"></div>"""

    hub_html = page_fn(
        "Guias Completos & Análises Originais",
        "Artigos aprofundados e 100% originais do Jornal De Boas sobre finanças, SAC e Price, correção monetária, concursos públicos, direitos CLT, INSS/MEI e milhas.",
        hub_body,
        extra_head=hub_head,
    )
    (out_dir / "guias.html").write_text(hub_html, encoding="utf-8")
    return generated
