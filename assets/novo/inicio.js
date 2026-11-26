/* Bora — página inicial: o telemóvel com o início da app e o Amigo (27/11/2026) */
{
const {reduz, $, $$} = window.BORA;
const D = JSON.parse($('#dados-demo').textContent);
const euro = n => n.toFixed(2).replace('.', ',') + ' €';

/* ---------- o telemóvel ---------- */
const vistas = {}; $$('.v').forEach(v => vistas[v.dataset.v] = v);
let atual = 'inicio', timers = [], anim = null, tocou = false;
const espera = (ms, f) => timers.push(setTimeout(f, reduz ? ms * .6 : ms));
function mostra(nome) {
  if (nome === atual) return;
  const velha = vistas[atual]; velha.classList.add('sai'); velha.classList.remove('on');
  setTimeout(() => velha.classList.remove('sai'), 220);
  vistas[nome].classList.add('on'); atual = nome;
}
const rota = $('#rotaFeita'), estafeta = $('#estafeta'), L = rota.getTotalLength();
function poeEstafeta(p) {
  const pt = rota.getPointAtLength(L * p);
  estafeta.setAttribute('transform', `translate(${pt.x} ${pt.y})`);
  rota.style.strokeDasharray = L; rota.style.strokeDashoffset = L * (1 - p);
}
function anda(ms) {
  const t0 = performance.now(), ease = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
  const passo = t => { const x = Math.min(1, (t - t0) / ms); poeEstafeta(ease(x)); if (x < 1) anim = requestAnimationFrame(passo); };
  anim = requestAnimationFrame(passo);
}
function para() { timers.forEach(clearTimeout); timers = []; cancelAnimationFrame(anim); }
const fichas = $$('.ficha');
function marcaFicha(k) { fichas.forEach(f => f.setAttribute('aria-pressed', f.dataset.c === k)); }
function tocaLadrilho(k) {
  const t = document.querySelector(`.app-t[data-k="${k}"]`);
  if (!t) return;
  t.classList.add('toque'); setTimeout(() => t.classList.remove('toque'), 170);
}

function pedido(chave, comSom, viaLadrilho) {
  para();
  const c = D.cenarios[chave];
  marcaFicha(chave);
  let t0 = 0;
  if (atual !== 'inicio') { mostra('inicio'); t0 = 380; }
  if (!viaLadrilho) espera(t0 + 120, () => tocaLadrilho(c.ladrilho));
  espera(t0 + (viaLadrilho ? 160 : 420), () => corre(c, comSom));
}
function corre(c, comSom) {
  $('#lojaLogo').src = c.logo; $('#lojaNome').textContent = c.nome; $('#lojaSub').textContent = c.sub;
  $('#pagarLoja').textContent = c.nome; $('#mapaLogo').setAttribute('href', c.logo);
  $('#entregaLinha').textContent = c.linha;
  const itens = $('#itens'); itens.textContent = '';
  c.itens.forEach(([n, p]) => {
    const d = document.createElement('div'); d.className = 'item';
    const t = document.createElement('div'); t.className = 'item-txt';
    const b = document.createElement('b'); b.textContent = n;
    const s = document.createElement('span'); s.textContent = euro(p);
    const m = document.createElement('i'); m.className = 'mais'; m.textContent = '+';
    t.append(b, s); d.append(t, m); itens.append(d);
  });
  const carrinho = $('#carrinho'), cn = $('#carrinhoN');
  carrinho.classList.remove('ve', 'carrega');
  $$('.opcao').forEach(o => o.classList.remove('sel'));
  $('#confirmar').classList.remove('carrega');
  poeEstafeta(0);
  const est = $('#estado'); est.textContent = '';
  const passos = c.passos.map(t => { const p = document.createElement('div'); p.className = 'passo'; const i = document.createElement('i'); p.append(i, document.createTextNode(t)); est.append(p); return p; });
  $('#fimTitulo').textContent = c.fim; $('#fimLink').href = c.link;
  mostra('loja');
  let soma = 0, t = 650;
  c.itens.forEach(([, p], k) => {
    espera(t, () => {
      const it = itens.children[k]; it.classList.add('carrega');
      setTimeout(() => { it.classList.remove('carrega'); it.classList.add('posto'); it.querySelector('.mais').textContent = '✓'; }, 140);
      soma += p; cn.classList.add('troca');
      setTimeout(() => { cn.textContent = `${k + 1} ${k ? 'artigos' : 'artigo'} · ${euro(soma)}`; cn.classList.remove('troca'); }, 120);
      carrinho.classList.add('ve');
    });
    t += 620;
  });
  espera(t + 350, () => { carrinho.classList.add('carrega'); setTimeout(() => carrinho.classList.remove('carrega'), 150); });
  espera(t + 600, () => mostra('pagar'));
  espera(t + 1150, () => document.querySelector(`.opcao[data-op="${c.pag}"]`).classList.add('sel'));
  espera(t + 1650, () => $('#confirmar').classList.add('carrega'));
  espera(t + 1850, () => { mostra('mapa'); passos[0].classList.add('feito'); });
  espera(t + 2700, () => { passos[1].classList.add('feito'); if (reduz) poeEstafeta(.5); else anda(2600); });
  espera(t + 3300, () => passos[2].classList.add('feito'));
  espera(t + 5400, () => { poeEstafeta(1); mostra('fim'); if (comSom) window.BORA.campainha(); });
}
function ficha(k) {
  para();
  const f = D.fichas[k];
  if (!f) return;
  $('#infoImg').src = f.img; $('#infoNome').textContent = f.nome;
  $('#infoTxt').textContent = f.txt; $('#infoPreco').textContent = f.preco;
  const a = $('#infoLink'); a.href = f.link; a.textContent = f.botao;
  marcaFicha('');
  mostra('info');
}
$('#infoVoltar').addEventListener('click', () => { para(); mostra('inicio'); });
$('#appFab').addEventListener('click', () => document.getElementById('ajuda').scrollIntoView({behavior: reduz ? 'auto' : 'smooth'}));
$('#appAmigo').addEventListener('click', () => document.getElementById('amigo').scrollIntoView({behavior: reduz ? 'auto' : 'smooth'}));

$('#vistas').addEventListener('click', e => {
  const t = e.target.closest('.app-t'); if (!t) return;
  tocou = true;
  const k = t.dataset.k;
  if (k === 'amigo') { document.getElementById('amigo').scrollIntoView({behavior: reduz ? 'auto' : 'smooth'}); return; }
  if (D.cenarios[k]) pedido(k, true, true); else ficha(k);
});
$('#fichas').addEventListener('click', e => {
  const f = e.target.closest('.ficha'); if (!f) return;
  tocou = true; pedido(f.dataset.c, true, false);
});

/* convite: os ladrilhos da app e as fichas dão um pequeno salto, até alguém tocar */
let voltas = 0;
function convida() {
  if (tocou || reduz || voltas > 3 || document.hidden) return;
  const salto = [{transform: 'translateY(0)'}, {transform: 'translateY(-5px)'}, {transform: 'translateY(0)'}];
  if (atual === 'inicio') {
    $$('.app-t').forEach((t, i) => t.animate([{transform: 'scale(1)'}, {transform: 'scale(1.06)'}, {transform: 'scale(1)'}], {duration: 460, delay: (i % 4) * 45 + Math.floor(i / 4) * 70, easing: 'cubic-bezier(.77,0,.175,1)'}));
  }
  const atrasos = [420, 480, 525, 560, 585];
  fichas.forEach((f, i) => f.animate(salto, {duration: 560, delay: atrasos[i] || 600, easing: 'cubic-bezier(.77,0,.175,1)'}));
  voltas++; setTimeout(convida, 7000);
}
if (!reduz) {
  setTimeout(convida, 2600);
  setTimeout(() => { if (!tocou) { voltas = 99; pedido('boom', false, false); } }, 11000);
  setTimeout(() => { if (voltas === 99 && !tocou) { voltas = 1; setTimeout(convida, 1000); } }, 21000);
}

/* ---------- o Amigo ---------- */
const chat = $('#chat'), rostos = $$('.rosto img');
let tAmigo = [];
function rosto(nome) { rostos.forEach(i => i.style.opacity = i.dataset.r === nome ? 1 : 0); }
function bolha(txt, quem) {
  const m = document.createElement('div'); m.className = 'msg ' + quem; m.textContent = txt;
  chat.append(m); requestAnimationFrame(() => requestAnimationFrame(() => m.classList.add('on')));
  return m;
}
function conversa(k, comSom) {
  tAmigo.forEach(clearTimeout); tAmigo = [];
  const c = D.amigo[k];
  $$('.pergunta').forEach(p => p.setAttribute('aria-pressed', p.dataset.p === k));
  chat.textContent = '';
  rosto('surpreso');
  bolha(c.p, 'eu');
  const at = (ms, f) => tAmigo.push(setTimeout(f, reduz ? ms * .5 : ms));
  let escreve;
  at(500, () => { rosto('pensativo'); escreve = document.createElement('div'); escreve.className = 'msg ele escreve on'; escreve.setAttribute('aria-label', 'O Amigo está a escrever'); escreve.innerHTML = '<i></i><i></i><i></i>'; chat.append(escreve); });
  let t = 1500;
  c.r.forEach((r, i) => {
    at(t, () => { if (escreve) escreve.remove(); rosto('a-falar'); bolha(r, 'ele'); if (comSom) window.BORA.bolha(); });
    if (i < c.r.length - 1) at(t + 400, () => { escreve = document.createElement('div'); escreve.className = 'msg ele escreve on'; escreve.innerHTML = '<i></i><i></i><i></i>'; chat.append(escreve); rosto('pensativo'); });
    t += 1700;
  });
  at(t - 600, () => rosto('alegre'));
}
$('#perguntas').addEventListener('click', e => {
  const p = e.target.closest('.pergunta'); if (!p) return;
  conversa(p.dataset.p, true);
});
rosto('alegre');
let amigoVisto = false;
new IntersectionObserver(([e]) => {
  if (e.isIntersecting && !amigoVisto) { amigoVisto = true; conversa(Object.keys(D.amigo)[0], false); }
}, {threshold: .45}).observe($('#amigo'));
}
