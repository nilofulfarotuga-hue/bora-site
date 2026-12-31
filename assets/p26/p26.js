/* Bora 31/12/2026: filme de abertura que também toca no iPhone (peça filme.js da skill site-premio) e cinema com som */
{
const v=document.getElementById('vd'),b=document.getElementById('vp'),pl=document.getElementById('pl');
if(v){
  const nome=innerWidth<=980?v.dataset.p:v.dataset.g;let quer=true,ok=false,vista=true;
  v.muted=v.defaultMuted=true;v.playsInline=true;v.loop=true;v.setAttribute('muted','');
  const pinta=()=>{const a=(ok&&!v.paused)||pl.classList.contains('on');b.classList.toggle('a',a);b.setAttribute('aria-label',a?'Parar o filme':'Pôr o filme a andar')};
  v.onplaying=()=>{ok=true;v.classList.add('on');pl.classList.remove('on');pinta()};v.onpause=pinta;
  const reserva=()=>{if(!quer||ok)return;if(!pl.src)pl.src=pl.dataset.src;pl.classList.add('on');pinta()};
  const toca=()=>{const p=v.play();if(p)p.catch(reserva)};
  fetch(nome).then(r=>{if(!r.ok)throw 0;return r.blob()}).then(x=>{v.src=URL.createObjectURL(new Blob([x],{type:'video/mp4'}));if(quer&&vista)toca()}).catch(()=>{v.src=nome;toca()});
  setTimeout(()=>{if(!ok)reserva()},4000);
  ['touchend','click'].forEach(e=>addEventListener(e,()=>{if(quer&&!ok&&v.src&&vista)toca()},{passive:true}));
  b.onclick=e=>{e.stopPropagation();if((ok&&!v.paused)||pl.classList.contains('on')){quer=false;v.pause();pl.classList.remove('on')}else{quer=true;toca()}pinta()};
  new IntersectionObserver(r=>{vista=r[0].isIntersecting;if(!ok)return;vista?quer&&toca():v.pause()}).observe(v);
  const d=document.getElementById('cinema'),f=d.querySelector('video');
  document.getElementById('verFilme').onclick=()=>{if(!f.src)f.src=f.dataset.src;d.showModal();v.pause();f.play().catch(()=>{})};
  const fecha=()=>{f.pause();if(quer&&ok&&vista)toca()};
  d.addEventListener('close',fecha);
  d.addEventListener('click',e=>{if(e.target===d||e.target.closest('button'))d.close()});
}
/* cozinhas: tocam à vista, em silêncio, também com "Reduzir movimento" (não há texto a mexer) */
document.querySelectorAll('.coz video').forEach(c=>{c.muted=true;
  new IntersectionObserver(([e])=>{if(e.isIntersecting){if(!c.src)c.src=c.dataset.src;c.play().catch(()=>{})}else c.pause()},{threshold:.2}).observe(c)});
}
