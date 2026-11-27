(function(){
  var h=document.querySelector('[data-header]'), b=document.querySelector('[data-menu]');
  if(!h||!b) return;
  b.addEventListener('click',function(){var o=!h.hasAttribute('data-open');if(o)h.setAttribute('data-open','');else h.removeAttribute('data-open');b.setAttribute('aria-expanded',o?'true':'false');});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'){h.removeAttribute('data-open');b.setAttribute('aria-expanded','false');}});
})();

// Links to other websites (Instagram, YouTube, forms…) open in a new tab.
(function () {
  var here = location.hostname.replace(/^www\./, '');
  document.querySelectorAll('a[href]').forEach(function (link) {
    if (!/^https?:$/i.test(link.protocol)) return;
    var host = link.hostname.replace(/^www\./, '');
    if (!host || host === here) return;
    link.target = '_blank';
    var rel = (link.getAttribute('rel') || '').split(/\s+/).filter(Boolean);
    if (rel.indexOf('noopener') < 0) rel.push('noopener');
    link.setAttribute('rel', rel.join(' '));
  });
})();
