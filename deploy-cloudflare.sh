#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# Deploy do bora-site para Cloudflare Pages (projeto: bora-site).
#
# O projeto Pages "bora-site" é de UPLOAD DIRETO (wrangler) — NÃO está ligado
# ao GitHub — por isso `git push` NÃO publica. É preciso correr este deploy.
#
# Requer um Cloudflare API Token com permissão "Account > Cloudflare Pages: Edit"
# (conta Nilofulfarotuga@gmail.com). NUNCA committar o valor do token.
# Formas de o fornecer (escolhe UMA):
#   1) export CLOUDFLARE_API_TOKEN=xxxxxxxx        # nesta shell, antes de correr
#   2) criar um ficheiro .env (ja no .gitignore) com a linha:
#        CLOUDFLARE_API_TOKEN=xxxxxxxx
#
# SEGURANCA: publica a partir de uma COPIA FILTRADA (so os ficheiros publicos
# do site), para NUNCA expor o .env/token, relatorios, backups nem os PNG
# originais em assets/cinema/src.
#
# Uso:  bash deploy-cloudflare.sh
# ---------------------------------------------------------------------------
set -euo pipefail
cd "$(dirname "$0")"

# Carrega .env local se existir (o .env esta no .gitignore — nunca vai para o git).
if [ -f .env ]; then set -a; . ./.env; set +a; fi

if [ -z "${CLOUDFLARE_API_TOKEN:-}" ]; then
  echo "ERRO: falta CLOUDFLARE_API_TOKEN. Ve as instrucoes no topo deste ficheiro." >&2
  exit 1
fi

# ---- copia filtrada (whitelist do que e publico) ----
STAGE_ROOT="$(mktemp -d)"
STAGE="$STAGE_ROOT/site"
mkdir -p "$STAGE"

for f in index.html app.html estafetas.html faq.html parceiros.html privacidade.html termos.html \
         entregas.html beleza.html festas.html mais.html ser-parceiro.html \
         trabalhos.html orcamento.html 404.html \
         bora-mais.html anunciar.html trabalhar.html \
         baixar-pagina.html secretario.html apagar-conta.html regras-checkin.html \
         manifest.json robots.txt sitemap.xml; do
  [ -f "$f" ] && cp "$f" "$STAGE"/
done
# Uma pagina por parceiro (geradas por gerar_paginas.py) + o JSON de origem.
# /verificar/<token> (motorista TVDE, 2026-09-23): a pagina e a regra que
# manda qualquer token para ela.
[ -d verificar ] && cp -r verificar "$STAGE"/verificar
# /c/<código> — página do convite (08/12/2026): index.html + convite.js + config.js
# (config.js = endereço e chave PUBLICÁVEL do servidor; nenhuma chave secreta).
[ -d c ] && cp -r c "$STAGE"/c
# functions/ (Cloudflare Pages Functions): /baixar conta a visita no servidor e manda
# o iPhone para a App Store e o Android para a Google Play (30/09/2026). Sem esta
# linha a funcao nao e publicada e a contagem morre em silencio (foi o que aconteceu
# de 23/09 a 30/09: a copia filtrada deixou a pagina de fora).
[ -d functions ] && cp -r functions "$STAGE"/functions
# /avenca/<token>/ (amostras da avenca Presenca Digital, 2026-09-24): paginas privadas,
# uma por negocio, com link unico e noindex na meta. Nao estao ligadas de lado nenhum do
# site: so chega la quem tiver o link.
[ -d avenca ] && cp -r avenca "$STAGE"/avenca
# _redirects e _headers vao SEM fim de linha do Windows. O Cloudflare Pages le o
# _redirects linha a linha: com CRLF o estado fica "200\r", a regra e descartada em
# silencio, e /verificar/<token> respondia 404 enquanto /verificar/?t=<token> dava 200
# (apanhado a 24/09/2026). Tirar o \r aqui garante isto mesmo que o checkout seja Windows.
[ -f _redirects ] && tr -d '\r' < _redirects > "$STAGE"/_redirects
# _headers (Cache-Control das /provas, 2026-09-05): sem esta linha a copia
# filtrada publicava o site SEM as regras de cache — o Danilo via a versao de
# ontem depois de um deploy novo. (fecho-manha-2026-09-24)
[ -f _headers ] && tr -d '\r' < _headers > "$STAGE"/_headers
[ -d loja ]  && cp -r loja  "$STAGE"/loja
# B40 (06/12/2026): centro de ajuda e versao inglesa (geradas por tools/site-novo/gerar_b40.py)
[ -d ajuda ] && cp -r ajuda "$STAGE"/ajuda
[ -d en ]    && cp -r en    "$STAGE"/en
[ -d dados ] && cp -r dados "$STAGE"/dados
# provas/ — capturas do trabalho para a Claude.ai ver (noindex na meta,
# PERMITIDA no robots; regra do Bloco A3, 2026-08-31)
[ -d provas ] && cp -r provas "$STAGE"/provas
# assets/ vai INTEIRO: e onde vivem os videos (assets/video/*.mp4) e os
# posters. Video nunca em base64, e nunca fora desta copia — se ficar
# de fora nao e publicado e ninguem da por isso. (site-premio 2026-08-29)
cp -r assets "$STAGE"/assets
rm -rf "$STAGE"/assets/cinema/src   # PNG originais nao sao servidos (~7MB)

# rede de seguranca: garante que nenhum segredo/relatorio entrou na copia
rm -f "$STAGE"/.env "$STAGE"/*.md 2>/dev/null || true

echo "A publicar a partir de: $STAGE"
if npx --yes wrangler@latest pages deploy "$STAGE" \
     --project-name=bora-site --branch=main --commit-dirty=true; then
  rc=0
else
  rc=$?
fi

rm -rf "$STAGE_ROOT"
exit $rc
