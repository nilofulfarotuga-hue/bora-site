⚠️ MODO PROTECÇÃO TOTAL ⚠️
MOTOR: Opus 5.5 · PORTA: Claude Code no PC do Danilo (ambiente bora-app-cloud · Danilo), sessão nova.
Invoca o orquestrador CEO-AI em .claude/skills/ceo-ai/.

MISSÃO: publicar o site novo do Bora no boraguarda.com. Fluxo e2e_log: site-novo-2026-11-27. Autorização do Danilo a 26/11/2026 23:43, nas palavras dele: "Pronto, gostei, pode publicar esse novo site."

O QUE VAIS MEXER E PORQUÊ
- O repositório bora-site do PC, a cópia que publica o boraguarda.com (a que tem o .env com o token da Cloudflare e o deploy-cloudflare.sh). Porquê: a Claude.ai fez o site novo no ramo site-novo-2026-11-27 do GitHub (nilofulfarotuga-hue/bora-site, último envio 514090a) e o Danilo aprovou.
- Só estes ficheiros vêm desse ramo: index.html, entregas.html, mais.html, festas.html, parceiros.html, ser-parceiro.html, estafetas.html, faq.html, beleza.html, termos.html, privacidade.html, 404.html, viagens.html, a pasta assets/novo inteira, a pasta tools/site-novo e prompt-bora-home-2026-11-27.md. Do _redirects vêm só as 3 linhas novas do fim (/viagens para / com 301).
- Mais nada muda: /baixar, /pedir/boom, /verificar, functions/, sites-parceiros/, loja/, trabalhos.html, orcamento.html, apagar-conta.html, _headers e o resto ficam exatamente como estão no PC. Se o ramo e o PC tiverem diferenças noutros ficheiros, o PC ganha.

PASSOS
0. Acha a pasta certa do bora-site (C:\BoraLocal\projetosflutter\bora-site ou C:\Users\danil\Desktop\projetosflutter\bora-site): é a que tem o .env com o token e de onde saiu a última publicação. Regista no e2e_log qual é e o git status.
1. Guarda o que está no ar para voltar atrás num minuto se for preciso (id da publicação atual na Cloudflare, ou cópia da pasta fora do que se publica).
2. git fetch origin site-novo-2026-11-27 e git checkout origin/site-novo-2026-11-27 -- com a lista acima. No _redirects junta só as linhas novas, sem apagar as que já lá estão.
3. Confirma que o deploy-cloudflare.sh publica a pasta assets/novo inteira (webp, svg, css, js e um mp4 de 0,7 MB). Se tiver lista branca, acrescenta.
4. Publica no projeto Pages do boraguarda.com pelo caminho de sempre.
5. Prova no endereço público, uns segundos depois de publicar:
   a) as 12 páginas abrem com o desenho novo (o início tem "A Guarda inteira, à tua porta.", o entregas tem "Tudo o que a Guarda vende");
   b) assets/novo/bora.css, bora.js, inicio.js, guarda.webp e boom-na-chapa.mp4 respondem 200 com o tipo certo;
   c) /baixar, /pedir/boom e /verificar/ continuam iguais ao que estava antes;
   d) /viagens leva ao início;
   e) no navegador a 390 e a 1440: o telemóvel do início mostra as 16 categorias da app, tocar em "Hambúrguer" faz o pedido até "Chegou", tocar em "Favores" dentro do telemóvel abre a ficha, a secção do Amigo conversa, a consola fica sem erros, e com "Reduzir movimento" ligado nada fica escondido;
   f) 5 ligações a lojas abrem a loja certa na app: Boom, Goola, Continente, Farmácia da Sé e Worten.
6. Junta o código no bora-site do PC com a mensagem "site novo publicado 27/11" e envia para o servidor (push) no ramo que o PC usa.
7. Regista cada passo no e2e_log (fluxo site-novo-2026-11-27) e no fim manda o resumo ao Telegram.

REGRAS
- Outro erro que encontres pelo caminho: REPORTA no e2e_log, não corrijas calado.
- Não falas com o Danilo nem lhe dás passos; o que precisar dele vai ao e2e_log com estado precisa-danilo.
- Nunca acabes o turno à espera; se algo travar, salta e segue.
- Não apagues nada de produção.

/ctx doctor
/ctx stats
