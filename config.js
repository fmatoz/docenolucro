/* Configure o novo checkout e o pixel desta oferta antes de abrir as vendas. */
window.DOCE_NO_LUCRO_CONFIG = Object.freeze({
  // Plano Completo (app + planilha + bônus). Coloque aqui o checkout de R$ 27.
  checkoutUrl: "https://pay.wiapy.com/36tL7azZY9",
  price: 27,
  originalPrice: 124,
  // Plano Básico (planilha + bônus em PDF).
  plans: {
    basico: { price: 10, checkoutUrl: "https://pay.wiapy.com/ShAhZYwpBE84" }
  },
  supportEmail: "",
  // VSL horizontal: arquivo MP4/WebM local em assets/ ou URL HTTPS direta.
  videoUrl: "assets/doce-no-lucro-vsl3v-88180b2565d5.mp4",
  // Mesma VSL toca sem som ao abrir; o toque reinicia com som.
  videoPreviewUrl: "assets/doce-no-lucro-vsl3v-88180b2565d5.mp4",
  videoPosterUrl: "assets/doce-no-lucro-vsl3v-poster-219d08ea2698.webp",
  // Somente relatos reais, com autorização. Campos: name, text, photoUrl (opcional).
  testimonials: [],
  tracking: {
    enabled: true,
    metaPixelId: "1889344935817425",
    endpoint: "https://projetopessoal-n8n.h574he.easypanel.host/webhook/track",
    offerName: "Doce no Lucro — Planilha de Precificação"
  }
});