(()=>{"use strict";
const $=id=>document.getElementById(id);
if($("rank-controls")){
 const search=$("rank-search"),provider=$("rank-provider"),sort=$("rank-sort"),tbody=document.querySelector(".benchmark-table tbody"),rows=Array.from(tbody.rows);
 function refresh(){const q=search.value.trim().toLowerCase(),selected=provider.value,key=sort.value==="cost"?"cost":sort.value==="time"?"time":"score";let count=0;
 rows.sort((a,b)=>key==="score"?Number(b.dataset[key])-Number(a.dataset[key]):Number(a.dataset[key])-Number(b.dataset[key]));
 for(const row of rows){const visible=(!q||row.dataset.name.toLowerCase().includes(q))&&(!selected||row.dataset.provider===selected);row.hidden=!visible;tbody.appendChild(row);if(visible)count++;}
 $("rank-count").textContent=count+"개 구성 · "+sort.options[sort.selectedIndex].text;$("rank-empty").hidden=count!==0;
 }
 search.addEventListener("input",refresh);provider.addEventListener("change",refresh);sort.addEventListener("change",refresh);
 $("rank-reset").addEventListener("click",()=>{search.value="";provider.value="";sort.value="score";refresh();});$("rank-controls").hidden=false;refresh();
}
if($("compare-controls")){
 const models=JSON.parse($("model-snapshot").textContent),byId=new Map(models.map(m=>[m.id,m])),selects=[1,2,3].map(i=>$("compare-"+i)),defaults=["opus-xhigh","astra-xhigh","helium-xhigh"],table=$("model-comparison-table");
 const node=(tag,text,cls)=>{const element=document.createElement(tag);if(text!==undefined)element.textContent=text;if(cls)element.className=cls;return element;};
 function refresh(){
 const ms=selects.map(s=>byId.get(s.value)).filter(Boolean);
 selects.forEach(s=>Array.from(s.options).forEach(o=>{o.disabled=o.value!==""&&selects.some(t=>t!==s&&t.value===o.value);}));
 const thead=node("thead"),hr=node("tr"),label=node("th","비교 기준");label.scope="col";hr.append(label);
 for(const m of ms){const th=node("th",m.name);th.scope="col";th.append(node("small",m.provider+" · "+m.effort));hr.append(th);}thead.append(hr);
 const body=node("tbody");
 const metric=(name,sub,key,best,format,badge)=>{const row=node("tr"),th=node("th",name);th.scope="row";th.append(node("small",sub));row.append(th);const v=best(...ms.map(m=>m[key]));for(const m of ms){const td=node("td",format(m[key]),"metric-num");if(m[key]===v)td.append(node("span",badge,"best-metric"));row.append(td);}body.append(row);};
 metric("Intelligence Index","높을수록 좋음","score",Math.max,v=>String(v),"선택 내 최고");
 metric("Cost per Task (USD)","낮을수록 좋음","cost",Math.min,v=>"$"+v.toFixed(2),"선택 내 최저");
 metric("Time per Task (분)","낮을수록 좋음","time",Math.min,v=>v.toFixed(1),"선택 내 최저");
 const row=node("tr"),th=node("th","출처 및 관련 서비스");th.scope="row";row.append(th);for(const m of ms){const td=node("td"),a=node("a","모델 평가 원문 ↗"),b=node("a","서비스 상세 안내 →");a.href=m.source;a.target="_blank";a.rel="noopener noreferrer";b.href=m.service;td.append(a,node("br"),b);row.append(td);}body.append(row);
 table.replaceChildren(table.caption,thead,body);$("compare-status").textContent=ms.length+"개 모델 구성 비교";
 }
 selects.forEach(s=>s.addEventListener("change",refresh));$("compare-reset").addEventListener("click",()=>{selects.forEach((s,i)=>s.value=defaults[i]);refresh();});$("compare-controls").hidden=false;refresh();
}
})();