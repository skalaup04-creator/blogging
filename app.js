(()=>{'use strict';
document.documentElement.dataset.theme='dark';
document.querySelector('meta[name="theme-color"]')?.setAttribute('content','#101112');
const cards=[...document.querySelectorAll('#posts .post-card')],filters=[...document.querySelectorAll('.filter')],search=document.getElementById('search'),count=document.getElementById('resultcount'),empty=document.getElementById('empty');
if(cards.length){let cat=new URLSearchParams(location.search).get('category')||'All';if(!filters.some(b=>b.dataset.filter===cat))cat='All';const update=()=>{const q=search.value.trim().toLowerCase();let n=0;cards.forEach(c=>{c.hidden=!( (cat==='All'||c.dataset.category===cat)&&c.dataset.search.includes(q));if(!c.hidden)n++});filters.forEach(b=>{const a=b.dataset.filter===cat;b.classList.toggle('active',a);b.setAttribute('aria-pressed',String(a))});empty.hidden=n!==0;count.textContent=n+' article'+(n===1?'':'s')};filters.forEach(b=>b.addEventListener('click',()=>{cat=b.dataset.filter;update()}));search.addEventListener('input',update);update()}
async function copy(text,button,original){try{await navigator.clipboard.writeText(text)}catch{const el=document.createElement('textarea');el.value=text;el.style.position='fixed';el.style.opacity='0';document.body.append(el);el.select();const ok=document.execCommand('copy');el.remove();if(!ok){button.textContent='Select and copy manually';return}}button.textContent='Copied!';setTimeout(()=>button.textContent=original,1700)}
document.querySelectorAll('.copy').forEach(b=>b.addEventListener('click',()=>copy(b.closest('.prompt').querySelector('pre').textContent,b,'Copy')));
document.querySelectorAll('.share').forEach(b=>b.addEventListener('click',()=>copy(location.href,b,'Copy article link')));
})();
