// esconde o endereço de e-mail até a pessoa passar o dedo por cima
(function(){
  var link=document.getElementById("mail"),texto=document.getElementById("addr");
  if(!link||!texto)return;
  var real=texto.textContent,destino=link.getAttribute("href"),antes=null,andou=0;
  texto.textContent="Passe o dedo para ver";
  link.removeAttribute("href");link.tabIndex=0;
  link.style.touchAction="pan-y";link.style.userSelect="none";link.style.cursor="pointer";
  function mostrar(){texto.textContent=real;link.href=destino;link.style.userSelect=""}
  link.addEventListener("pointermove",function(e){
    if(link.hasAttribute("href"))return;
    if(antes!==null)andou+=Math.abs(e.clientX-antes);
    antes=e.clientX;
    if(andou>60)setTimeout(mostrar,250);
  });
  link.addEventListener("pointerleave",function(){antes=null});
  link.addEventListener("keydown",function(e){if(e.key==="Enter"&&!link.hasAttribute("href")){e.preventDefault();mostrar()}});
  var p=document.getElementById("texto");
  if(p)p.textContent=p.textContent
    .replace("- E-mail montado por script para dificultar spam","- E-mail escondido, que aparece quando a pessoa passa o dedo por cima (avise que isso não impede robôs que leem o código)")
    .replace("publicar no GitHub Pages","publicar no GitHub Pages, com um nome de usuário que não revele meu e-mail");
})();
;document.querySelectorAll('a[href*="github.com/lipenunezmarinho/"]').forEach(function (a) {
  a.href = a.href.replace('/lipenunezmarinho/', '/linkpagefelipe-nunez25/');
});
;document.querySelectorAll('a[href*="google.com/maps"]').forEach(function (a) {
  var s = document.createElement('span');
  s.className = a.className;
  s.textContent = a.textContent.trim();
  s.style.cssText = 'text-decoration:none;border:0;cursor:default';
  a.replaceWith(s);
});

;(function(){
  var css=document.createElement('style');
  css.textContent='.saud{text-align:center;font-size:.95rem;opacity:.75;margin:0 0 12px;padding-top:16px}'
   +'.comp{position:absolute;top:14px;right:14px;z-index:5;display:flex;align-items:center;gap:6px;height:40px;min-width:40px;justify-content:center;padding:0 11px;border-radius:20px;border:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.06);color:inherit;font:inherit;font-size:.8rem;cursor:pointer}';
  document.head.appendChild(css);

  var h1=document.querySelector('h1');
  if(h1){var h=new Date().getHours(),o=document.createElement('p');o.className='saud';
    o.textContent=(h>=5&&h<12?'Bom dia':h>=12&&h<18?'Boa tarde':'Boa noite')+' \ud83d\udc4b';
    var topo=h1.closest('main')||document.body;topo.insertBefore(o,topo.firstChild)}

  var mail=document.getElementById('mail');
  if(mail&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
    var t=document.createElement('canvas'),g=t.getContext('2d'),pts=[],rodando=false;
    if(getComputedStyle(mail).position==='static')mail.style.position='relative';
    t.setAttribute('aria-hidden','true');
    t.style.cssText='position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none';
    mail.appendChild(t);
    var desenha=function(){
      var agora=Date.now();g.clearRect(0,0,t.width,t.height);
      pts=pts.filter(function(p){return agora-p.t<600});
      g.lineWidth=5;g.lineCap='round';
      for(var i=1;i<pts.length;i++){var a=pts[i-1],b=pts[i];
        g.strokeStyle='hsla('+(b.x*1.3%360)+',85%,65%,'+(.4*(1-(agora-b.t)/600))+')';
        g.beginPath();g.moveTo(a.x,a.y);g.lineTo(b.x,b.y);g.stroke()}
      if(pts.length)requestAnimationFrame(desenha);else rodando=false;
    };
    mail.addEventListener('pointermove',function(e){
      var r=t.getBoundingClientRect();
      if(t.width!==Math.round(r.width)){t.width=r.width;t.height=r.height}
      pts.push({x:e.clientX-r.left,y:e.clientY-r.top,t:Date.now()});
      if(!rodando){rodando=true;requestAnimationFrame(desenha)}
    });
  }

  var URLP='https://linkpagefelipe-nunez25.github.io';
  var icone='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 15V3M7 8l5-5 5 5M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/></svg>';
  var bt=document.createElement('button');bt.type='button';bt.className='comp';
  bt.setAttribute('aria-label','Compartilhar esta p\u00e1gina');bt.innerHTML=icone;
  document.body.appendChild(bt);
  function aviso(t){bt.textContent=t;setTimeout(function(){bt.innerHTML=icone},2000)}
  function copiar(){
    if(navigator.clipboard)navigator.clipboard.writeText(URLP).then(function(){aviso('Link copiado!')},function(){prompt('Copie o link:',URLP)});
    else prompt('Copie o link:',URLP);
  }
  bt.addEventListener('click',function(){
    if(navigator.share)navigator.share({title:document.title,url:URLP}).catch(function(e){if(e.name!=='AbortError')copiar()});
    else copiar();
  });

  var p=document.getElementById('texto');
  if(p)p.textContent=p.textContent.replace('- Pedir aos buscadores',
    '- Saudação no topo da página (bom dia, boa tarde ou boa noite) conforme o horário de quem visita\n'
   +'- Rastro de cor bem leve quando a pessoa passa o dedo no e-mail\n'
   +'- Botão de compartilhar no canto superior (menu do celular; se não houver, copia o link)\n'
   +'- Pedir aos buscadores');
})();
