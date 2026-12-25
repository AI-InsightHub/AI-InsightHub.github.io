(()=>{"use strict";const byId=id=>document.getElementById(id);
if(byId("guide-controls")){
 const search=byId("guide-search"),category=byId("guide-category"),cards=Array.from(document.querySelectorAll("#guide-list .guide-card"));
 const refresh=()=>{const q=search.value.trim().toLowerCase(),c=category.value;let count=0;
 cards.forEach(card=>{const ok=(!q||card.dataset.guideSearch.toLowerCase().includes(q))&&(!c||card.dataset.guideCategory===c);card.hidden=!ok;if(ok)count++;});
 byId("guide-count").textContent=count+"개 가이드";byId("guide-empty").hidden=count!==0;};
 search.addEventListener("input",refresh);category.addEventListener("change",refresh);byId("guide-reset").addEventListener("click",()=>{search.value="";category.value="";refresh();});byId("guide-controls").hidden=false;refresh();
}
for(const button of document.querySelectorAll(".copy-prompt")){
 const pre=byId(button.dataset.copy),status=button.closest(".prompt-box").querySelector(".copy-status");if(!pre||!status)continue;button.hidden=false;
 button.addEventListener("click",async()=>{try{await navigator.clipboard.writeText(pre.textContent);status.textContent="프롬프트를 복사했습니다.";}catch{const range=document.createRange();range.selectNodeContents(pre);const selection=window.getSelection();selection.removeAllRanges();selection.addRange(range);status.textContent="텍스트를 선택했습니다. 복사 단축키를 사용하세요.";}});}
})();