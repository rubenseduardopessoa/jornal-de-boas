/* =============================================================================
   JORNAL DE BOAS — CONFIGURAÇÃO CENTRAL DO SITE
   =============================================================================
   Este é o ÚNICO arquivo que você precisa editar para ativar anúncios,
   estatísticas e ajustar o endereço oficial do site.

   Depois de editar, gere o pacote de novo (python pipeline/build_netlify.py)
   ou edite direto no pacote e arraste no Netlify.
   ============================================================================= */
window.SITE_CONFIG = {
  /* Endereço oficial do site (sem barra no final).
     Troque quando tiver domínio próprio, ex.: "https://jornaldeboas.com.br" */
  siteUrl: "https://jornaldeboas.com.br",

  /* E-mail público de contato e pedidos de remoção (direitos autorais / LGPD) */
  contactEmail: "projectsrubens@gmail.com",

  /* ---------------- GOOGLE ADSENSE ----------------
     Deixe vazio ("") até sua conta AdSense ser aprovada.
     Quando aprovar, cole aqui o seu código "ca-pub-XXXXXXXXXXXXXXXX".
     Os espaços de anúncio aparecem automaticamente só depois disso. */
  adsenseClient: "ca-pub-8710315114355854",

  /* IDs dos blocos de anúncio criados no painel do AdSense (opcional).
     Se ficarem vazios, o site usa apenas os Anúncios Automáticos do Google. */
  adSlots: {
    top: "",      /* faixa logo abaixo do cabeçalho */
    middle: "",   /* entre os destaques e as seções por continente */
    bottom: ""    /* antes do rodapé */
  },

  /* ---------------- GOOGLE ANALYTICS 4 ----------------
     ID ativo do Jornal De Boas (LGPD + Google Consent Mode v2). */
  ga4Id: "G-DJV1LMSXPS",

  /* Verificação do Google Search Console (opcional, método "tag HTML").
     Cole só o código do content="...". */
  googleSiteVerification: "",

  /* Canal do WhatsApp ou Newsletter (opcional).
     Quando criar seu canal no WhatsApp, cole o link aqui para aparecer na capa. */
  whatsappChannelUrl: "",

  /* ---------------- AFILIADOS (AMAZON, MERCADO LIVRE & GRAN CURSOS) ---------------- */
  amazonTag: "jornaldeboas-20",
  granAffiliateUrl: "https://afiliado.grancursosonline.com.br/?utm_source=mais&utm_medium=jornaldeboas&m_token=e2a7b22bc35dd665b7c370cab77acf4f",
  mlTrendingLinks: [
    { name: "Destaque em Alta #1 · Mercado Livre", desc: "Produto de alto valor entre os mais desejados do Brasil agora.", url: "https://meli.la/2osJUGW" },
    { name: "Destaque em Alta #2 · Mercado Livre", desc: "Campeão de buscas em tecnologia e inovação com entrega rápida.", url: "https://meli.la/2DXdMsD" },
    { name: "Destaque em Alta #3 · Mercado Livre", desc: "Um dos itens mais procurados da semana em loja confiável.", url: "https://meli.la/2CzGUkF" },
    { name: "Destaque em Alta #4 · Mercado Livre", desc: "Tendência de alto desempenho em destaque no Mercado Livre.", url: "https://meli.la/2un8sbG" },
    { name: "Destaque em Alta #5 · Mercado Livre", desc: "Escolha popular em alta nas buscas brasileiras de hoje.", url: "https://meli.la/33kBPhX" }
  ]
};
