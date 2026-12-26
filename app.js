(()=>{'use strict';
document.documentElement.dataset.theme='dark';
document.querySelector('meta[name="theme-color"]')?.setAttribute('content','#101112');
const cards=[...document.querySelectorAll('#posts .post-card')],filters=[...document.querySelectorAll('.filter')],search=document.getElementById('search'),count=document.getElementById('resultcount'),empty=document.getElementById('empty');
if(cards.length){let cat=new URLSearchParams(location.search).get('category')||'All';if(!filters.some(b=>b.dataset.filter===cat))cat='All';const update=()=>{const q=search.value.trim().toLowerCase();let n=0;cards.forEach(c=>{c.hidden=!( (cat==='All'||c.dataset.category===cat)&&c.dataset.search.includes(q));if(!c.hidden)n++});filters.forEach(b=>{const a=b.dataset.filter===cat;b.classList.toggle('active',a);b.setAttribute('aria-pressed',String(a))});empty.hidden=n!==0;count.textContent=n+' article'+(n===1?'':'s')};filters.forEach(b=>b.addEventListener('click',()=>{cat=b.dataset.filter;update()}));search.addEventListener('input',update);update()}
async function copy(text,button,original){try{await navigator.clipboard.writeText(text)}catch{const el=document.createElement('textarea');el.value=text;el.style.position='fixed';el.style.opacity='0';document.body.append(el);el.select();const ok=document.execCommand('copy');el.remove();if(!ok){button.textContent='Select and copy manually';return}}button.textContent='Copied!';setTimeout(()=>button.textContent=original,1700)}
document.querySelectorAll('.copy').forEach(b=>b.addEventListener('click',()=>copy(b.closest('.prompt').querySelector('pre').textContent,b,'Copy')));
document.querySelectorAll('.share').forEach(b=>b.addEventListener('click',()=>copy(location.href,b,'Copy article link')));
})();


// Local article sharing, no social trackers or third-party SDKs.
(()=>{'use strict';
async function copyToClipboard(value,group,success){
  const status=group.querySelector('.share-feedback'),manual=group.querySelector('.share-manual');
  let copied=false;
  try{if(navigator.clipboard&&navigator.clipboard.writeText){await navigator.clipboard.writeText(value);copied=true}}catch{}
  if(!copied){
    const temp=document.createElement('textarea');temp.value=value;temp.setAttribute('readonly','');temp.style.cssText='position:fixed;left:0;top:0;opacity:0';document.body.append(temp);temp.select();
    try{copied=document.execCommand('copy')}catch{}finally{temp.remove()}
  }
  status.hidden=false;
  if(copied){status.textContent=success;manual.hidden=true}
  else{manual.value=group.dataset.shareUrl;manual.hidden=false;status.textContent='Copy the article link below, then paste it into the social app.';manual.focus();manual.select()}
  return copied;
}
function canNative(data){try{return typeof navigator.share==='function'&&(!navigator.canShare||navigator.canShare(data))}catch{return false}}
document.querySelectorAll('.article-sharing').forEach(group=>{
  const url=group.dataset.shareUrl,title=group.dataset.shareTitle,data={title,url},caption=title+'\n'+url;
  const status=group.querySelector('.share-feedback');
  function say(message){status.hidden=false;status.textContent=message}
  group.addEventListener('click',async event=>{
    const action=event.target.closest('[data-share-action]'),platform=event.target.closest('[data-native-platform]');
    if(action){
      if(action.dataset.shareAction==='copy'){await copyToClipboard(url,group,'Article link copied.');return}
      if(action.dataset.shareAction==='native'){
        if(canNative(data)){try{await navigator.share(data);say('Share options opened.');return}catch(err){if(err?.name==='AbortError')return}}
        await copyToClipboard(url,group,'Link copied. Open any app and paste it.');return
      }
    }
    if(platform){
      const name=platform.dataset.nativePlatform;
      if(canNative(data)&&platform.dataset.nativeUnavailable!=='true'){
        event.preventDefault();
        try{await navigator.share(data);say('Choose '+name+' in the share menu, if available.');return}
        catch(err){if(err?.name==='AbortError')return;platform.dataset.nativeUnavailable='true';await copyToClipboard(caption,group,'Caption and link copied. Click '+name+' again to open it.');return}
      }
      // The normal anchor opens the platform; start the clipboard write within the click.
      void copyToClipboard(caption,group,'Caption and link copied for '+name+'. Paste when composing your post.');
    }
  });
});
})();
