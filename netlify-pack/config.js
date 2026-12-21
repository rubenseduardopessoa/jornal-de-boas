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
     Cole o ID "G-XXXXXXXXXX" quando criar a propriedade. Vazio = desligado. */
  ga4Id: "",

  /* Verificação do Google Search Console (opcional, método "tag HTML").
     Cole só o código do content="...". */
  googleSiteVerification: "",

  /* Canal do WhatsApp ou Newsletter (opcional).
     Quando criar seu canal no WhatsApp, cole o link aqui para aparecer na capa. */
  whatsappChannelUrl: "",

  /* ---------------- AFILIADOS (AMAZON & MERCADO LIVRE) ---------------- */
  amazonTag: "jornaldeboas-20",
  mlBestSellersUrl: ""
};
