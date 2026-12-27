// Read the same product conditions as the comparison pages, without importing their markup.
(async()=>{
 const name=document.querySelector('main').dataset.product;
 for(const section of document.querySelectorAll('[data-source]')){
  const group=section.dataset.source;
  const box=section.querySelector('.offers7');
  const cards=group==='cards';
  try{
   const path='/deals/'+group+'/';
   const res=await fetch(path,{cache:'no-cache'});
   if(!res.ok)throw Error();
   const doc=new DOMParser().parseFromString(await res.text(),'text/html');
   const items=doc.querySelectorAll(cards?'article[data-ai]':'article.offer');
   if(!items.length)throw Error();
   box.replaceChildren();
   for(const item of items){
    if(cards&&!item.dataset.ai.split(', ').includes(name))continue;
    if(!cards&&!item.querySelector('h2').textContent.includes(name==='Gemini'?'Google AI':name==='Perplexity'?'Education Pro':name))continue;
    if(item.dataset.end&&item.dataset.end<day())continue;
    const node=add(box,'article','');
    window.dealSaves?.local(node,item);
    const titles=item.querySelectorAll('.row>div');
    if(item.dataset.end)node.dataset.end=item.dataset.end;
    add(node,'small',cards?item.dataset.bank:item.querySelector('header b').textContent);
    add(node,'h3',item.querySelector('h2').textContent);
    add(node,'strong',cards?titles[1].textContent:item.querySelector('strong').textContent);
    if(cards){
     add(node,'p',Array.from(titles).slice(2).map(el=>Array.from(el.childNodes).map(x=>x.textContent.trim()).filter(Boolean).join(' ')).join(' · '));
    }else{
     add(node,'p',item.querySelector('dd').textContent);
     if(item.dataset.end)add(node,'small','기한 '+item.dataset.end);
    }
    const detail=add(node,'details','');
    add(detail,'summary',cards?'결제 조건과 제외 항목':'신청 및 갱신 조건');
    for(const part of item.querySelectorAll(cards?'details p':'dd:not(:first-of-type)'))add(detail,'p',part.textContent);
    const links=add(node,'div','','links7');
    for(const src of item.querySelectorAll('a[href^="https://"]')){
     const a=add(links,'a',src.textContent);
     a.href=src.href;a.target='_blank';a.rel='noopener noreferrer';
    }
   }
   if(!box.children.length)box.textContent='현재 조건에 맞는 혜택이 없습니다.';
  }catch{box.textContent='목록을 불러오지 못했습니다. 전체 비교에서 확인하세요.'}
 }
 function removeExpired(){
  for(const item of document.querySelectorAll('.offers7 article[data-end]')){
   if(item.dataset.end<day()){
    const parent=item.parentElement;
    item.remove();
    if(!parent.children.length)parent.textContent='현재 조건에 맞는 혜택이 없습니다.';
   }
  }
 }
 document.addEventListener('visibilitychange',removeExpired);
 setInterval(removeExpired,60000);
})();