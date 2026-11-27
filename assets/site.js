(function(){
  var h=document.querySelector('[data-header]'), b=document.querySelector('[data-menu]');
  if(!h||!b) return;
  b.addEventListener('click',function(){var o=!h.hasAttribute('data-open');if(o)h.setAttribute('data-open','');else h.removeAttribute('data-open');b.setAttribute('aria-expanded',o?'true':'false');});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'){h.removeAttribute('data-open');b.setAttribute('aria-expanded','false');}});
})();
