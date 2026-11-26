# Prompt longo: página principal do boraguarda.com (27/11/2026)

Método `site-premio` (passos 1 a 6) com as skills do Emil Kowalski (emil-design-eng,
choreograph, find-animation-opportunities, apple-design, mobile-native).
Origem: vídeo "Essa SKILL transforma qualquer site genérico" (Gustavo Campelo, 25/11/2026),
pedido do Danilo a 27/11 00:08.

## Classificador

```
NÍVEL: 3 (prémio). Página principal de uma app com 27 lojas e 60 mil produtos.
BLOCOS OBRIGATÓRIOS: duas portas (app e site) com o mesmo peso, lojas verdadeiras,
  preços verdadeiros, vídeo real, ecrãs reais da app, pagamentos, código BEMVINDO,
  parceiro e estafeta, rodapé completo com Livro de Reclamações.
FICA DE FORA: TVDE, motorista de carro, viagens e boleias (fechado a 04/11);
  barbearias e beleza (Ouro e Prata e Mister Navalha estão "em breve");
  BeUnique e Mr Kebab; contadores a contar; números inventados; testemunhos inventados;
  logos de marcas que não são parceiras; o nome do dono.
ELEMENTO ASSINATURA: o telemóvel no herói onde o visitante escolhe "o que te apetece?"
  e vê o pedido acontecer (loja, carrinho, pagamento, mapa, chegada), com som opcional.
```

## Referências (passo 1)

- Nº 1: o site atual (referencias/bora-atual-1..4.jpg). O que tem de bom e fica: verde e
  laranja do Bora, foto da Guarda ao amanhecer, ecrãs reais da app, duas portas.
  O que perde: comprido e repetido (duas grelhas de categorias, dois "como funciona",
  três zonas de descarregar), palavras sem acento, "em Guarda", contadores a mostrar 0,
  "boleia da noite", nenhuma loja verdadeira, "sem robôs" contra o atendente virtual 24h,
  blocos que ficam vazios enquanto não animam.
- Padrão do mundo: Glovo, Uber Eats, Wolt (páginas de entrada). O que se tira: comida e
  lojas verdadeiras em primeiro plano, uma ação clara, provas concretas (lojas, preços).

## Design system (passo 2)

1. Cores: --verde #16A34A (marca, botões de pedir), --verde-fundo #0B3D22 (faixas fundas),
   --laranja #F97316 (descarregar, único acento forte), --tinta #10201A (texto),
   --tinta-2 #4A5A52 (texto secundário), --granito #F2F4F0 (faixas claras, a pedra da
   Guarda), branco. Mesmas cores da app: o cliente vê no site o que vai ver no telemóvel.
2. Tipografia: Inter (regra da marca). Títulos 800 com letter-spacing negativo
   (-0.035em nos grandes, -0.02em nos médios), corpo 400/500 a 17px, etiquetas 600 a 14px
   em minúsculas (nada de maiúsculas espaçadas).
3. Espaços: 4/8/12/16/24/32/48/72/96.
4. Cantos: 14px nos cartões, 999px nos botões e fichas, 34px na moldura do telemóvel.
5. Sombras: uma só família, semitransparente, nunca borda dura.
6. Botões: pílula cheia. Carregar = scale(.97) em 160ms. Hover só em aparelhos com rato.
7. Grelha: máximo 1200px; 12 colunas no computador, 1 coluna abaixo de 720px.
8. Fotos: reais (Boom, logos dos parceiros, ecrãs da app, ícones 3D da própria app).
9. Movimento: pouco e com razão. Uma entrada no herói (uma vez por visita), o pedido no
   telemóvel (explica o produto), a faixa de lojas a correr (para ao passar o rato),
   um convite discreto nas fichas do herói (onda curta a cada 7 s, para ao primeiro toque).
   Tudo desligado ou só em opacidade com "Reduzir movimento".

## Secções, por ordem

1. Cabeçalho: logo, Lojas, Serviços, Como funciona, Parceiros, Estafetas, Ajuda;
   "Pedir pelo site" e "Descarregar". Transparente sobre a foto, branco ao descer.
2. Herói: foto da Guarda a sangrar. "A Guarda inteira, à tua porta." Duas portas com
   o mesmo peso. BEMVINDO. Telemóvel com 5 pedidos verdadeiros:
   Boom (Bombástico 13,65 € + Batata gulosa 6,83 €), Goola (Big Bowl 11,55 €),
   Continente (leite 1 L 0,86 €, ovos 12 un 3,49 €, azeite 75 cl 4,29 €),
   Farmácia da Sé (Halibut muda-fraldas 150 g 15,40 €), Limpeza T2 (45 €).
   Som da chegada feito por código (Web Audio), só depois de o visitante tocar, e com botão
   para desligar.
3. Faixa de factos: 27 lojas, mais de 60 mil produtos, entrega desde 2,50 € até 4 km,
   cartão, MB Way ou dinheiro.
4. Lojas: os 6 parceiros com logo e ligação direta à loja na app; faixa em texto das
   outras 22 lojas, com a linha "serviço de entrega independente".
5. Boom: vídeo real "na chapa" (do dono) + 4 hambúrgueres com foto e preço da app.
6. Serviços: limpeza (T0/T1 desde 35 €), lavagem do carro (exterior 12 €, completa 20 €),
   favores (desde 6 €), farmácia, casa e manutenção, festas por encomenda.
7. A app por dentro: 2 ecrãs reais (mercado e favores).
8. Confiança: pagamentos, mapa, ajuda 24h (atendente virtual + equipa da Guarda por
   escrito), tokens.
9. Descarregar: QR para /baixar, App Store, Google Play, pedir pelo site, BEMVINDO.
10. Parceiro e estafeta.
11. Rodapé completo com Livro de Reclamações e "este site foi feito por nós".

## Proibido neste site

Emoji como imagem, "lorem", números que não vêm da base de dados, palavras sem acento,
português do Brasil (o site é PT-PT), ease-in, transition: all, animar a partir de scale(0),
hover sem @media (hover:hover), vídeo sem muted/playsinline/poster, som a tocar sozinho.

## Segunda ronda (passo 6)

Perguntar: onde falha a hierarquia, que secção está fina, o que um estranho não percebe
em 5 segundos. Testar a 360, 390, 768 e 1440, com "Reduzir movimento" ligado e desligado.
