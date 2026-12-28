(async()=>{
 const panel=document.querySelector('#new-apps'), list=document.querySelector('#new-app-list');
 try{
  const response=await fetch('/data/deals/spaces.json',{cache:'no-cache'});
  if(!response.ok)return;
  const seen=new Set();
  for(const {id,created,likes} of (await response.json()).offers){
   if(!/^[\w-]+\/[\w-]+$/.test(id)||seen.has(id.toLowerCase())||!(Date.now()-Date.parse(created)<31*86400000))continue;
   seen.add(id.toLowerCase());
   const [author,name]=id.split('/');
   const card=document.createElement('article'),link=document.createElement('a'),meta=document.createElement('small');
   card.className='tool-card';card.style.overflowWrap='anywhere';
   link.href='https://huggingface.co/spaces/'+id;link.rel='noopener noreferrer nofollow';link.target='_blank';
   link.textContent=name.replace(/[-_]/g,' ')+' ↗';
   meta.textContent=author+' · '+created+' · 좋아요 '+likes;
   card.append(link,meta);list.append(card);
  }
  panel.hidden=!list.childElementCount;
 }catch{panel.hidden=true}
})();