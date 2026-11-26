/* Bora — comportamento comum a todas as páginas (27/11/2026) */
{
const reduz = matchMedia('(prefers-reduced-motion: reduce)').matches;
const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
window.BORA = {reduz, $, $$};

/* cabeçalho: transparente sobre o herói, sólido ao descer (nas páginas sem herói já nasce sólido) */
const topo = $('#topo');
const marco = $('[data-marco-topo]');
if (topo && marco) {
  const vigia = new IntersectionObserver(([e]) => topo.classList.toggle('solido', !e.isIntersecting), {rootMargin: '-70px 0px 0px 0px'});
  vigia.observe(marco);
}

/* gaveta do telemóvel */
const menuBtn = $('#menuBtn'), gaveta = $('#gaveta');
if (menuBtn && gaveta) {
  menuBtn.addEventListener('click', () => {
    const abre = !gaveta.classList.contains('aberta');
    gaveta.classList.toggle('aberta', abre);
    menuBtn.setAttribute('aria-expanded', abre);
    if (abre) topo.classList.add('solido');
  });
  gaveta.addEventListener('click', e => { if (e.target.closest('a')) { gaveta.classList.remove('aberta'); menuBtn.setAttribute('aria-expanded', false); } });
}

/* barra das duas portas no telemóvel: aparece depois das portas do topo e some no fim */
const barra = $('#barra'), portas = $('[data-portas-topo]'), fim = $('[data-portas-fim]');
if (barra && portas) {
  let fora = false, noFim = false;
  const pinta = () => barra.classList.toggle('ve', fora && !noFim);
  new IntersectionObserver(([e]) => { fora = !e.isIntersecting && e.boundingClientRect.top < 0; pinta(); }).observe(portas);
  if (fim) new IntersectionObserver(([e]) => { noFim = e.isIntersecting; pinta(); }, {threshold: .2}).observe(fim);
}

/* revelação: uma entrada por grupo */
const vigiaGrupos = new IntersectionObserver(es => es.forEach(e => {
  if (e.isIntersecting) { e.target.classList.add('in'); vigiaGrupos.unobserve(e.target); }
}), {rootMargin: '0px 0px -10% 0px'});
$$('[data-reveal]').forEach(g => vigiaGrupos.observe(g));

/* som feito por código (Web Audio): só toca depois de um toque e pode desligar-se */
let somLigado = true, audio = null;
try { somLigado = localStorage.getItem('bora-som') !== 'off'; } catch (e) {}
function tom(notas, vol) {
  if (!somLigado) return;
  try {
    audio = audio || new (window.AudioContext || window.webkitAudioContext)();
    const t0 = audio.currentTime + .02;
    notas.forEach(([f, d, dur]) => {
      const o = audio.createOscillator(), g = audio.createGain();
      o.type = 'sine'; o.frequency.value = f;
      g.gain.setValueAtTime(0, t0 + d);
      g.gain.linearRampToValueAtTime(vol, t0 + d + .01);
      g.gain.exponentialRampToValueAtTime(.0001, t0 + d + dur);
      o.connect(g).connect(audio.destination); o.start(t0 + d); o.stop(t0 + d + dur + .05);
    });
  } catch (e) {}
}
window.BORA.campainha = () => tom([[880, 0, .7], [1318.5, .11, .7]], .13);
window.BORA.bolha = () => tom([[740, 0, .18], [988, .05, .2]], .05);
window.BORA.som = () => somLigado;
$$('[data-som]').forEach(b => {
  const pinta = () => { b.setAttribute('aria-pressed', somLigado); const t = b.querySelector('[data-som-txt]'); if (t) t.textContent = somLigado ? 'Som ligado' : 'Som desligado'; };
  pinta();
  b.addEventListener('click', () => {
    somLigado = !somLigado;
    try { localStorage.setItem('bora-som', somLigado ? 'on' : 'off'); } catch (e) {}
    $$('[data-som]').forEach(x => { x.setAttribute('aria-pressed', somLigado); const t = x.querySelector('[data-som-txt]'); if (t) t.textContent = somLigado ? 'Som ligado' : 'Som desligado'; });
  });
});

/* vídeos: só tocam à vista; com "Reduzir movimento" ficam parados com botão */
$$('[data-video]').forEach(caixa => {
  const v = caixa.querySelector('video');
  if (!v) return;
  if (reduz) { v.removeAttribute('autoplay'); v.pause(); caixa.classList.add('reduz'); }
  const btn = caixa.querySelector('.ver-video');
  if (btn) btn.addEventListener('click', () => { caixa.classList.remove('reduz'); v.play().catch(() => {}); });
  new IntersectionObserver(([e]) => {
    if (caixa.classList.contains('reduz')) return;
    if (e.isIntersecting) v.play().catch(() => {}); else v.pause();
  }, {threshold: .25}).observe(caixa);
});
}
