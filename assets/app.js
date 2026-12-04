(function(){
var b=document.querySelector('.burger'),n=document.getElementById('nav');
if(b&&n){b.addEventListener('click',function(){var o=n.classList.toggle('open');b.setAttribute('aria-expanded',o)})}
document.querySelectorAll('.tab').forEach(function(t){t.addEventListener('click',function(){
 document.querySelectorAll('.tab').forEach(function(x){x.classList.remove('on')});t.classList.add('on');
 document.querySelectorAll('.panel').forEach(function(p){p.hidden=true});
 document.getElementById('p'+t.dataset.tab).hidden=false;})});
document.querySelectorAll('[data-more]').forEach(function(btn){btn.addEventListener('click',function(){
 var g=document.getElementById(btn.dataset.more),h=g.querySelectorAll('.extra'),i;
 for(i=0;i<24&&i<h.length;i++){h[i].classList.remove('extra')}
 if(g.querySelectorAll('.extra').length===0){btn.parentNode.removeChild(btn)}})});
})();
