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
