(()=>{"use strict";
const $=id=>document.getElementById(id), fmt=v=>Number.isFinite(v)?String(v):"미확인";
const node=(tag,text,cls)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e;};
if($("rank-controls")){
 const search=$("rank-search"),provider=$("rank-provider"),sort=$("rank-sort"),tbody=document.querySelector(".benchmark-table tbody"),rows=Array.from(tbody.rows);
 const value=(r,k)=>r.dataset[k]===""||r.dataset[k]===undefined?null:Number(r.dataset[k]);
 function refresh(){const q=search.value.trim().toLowerCase(),selected=provider.value,key=sort.value,desc=key==="score"||key==="speed";let count=0;
 rows.sort((a,b)=>{const x=value(a,key),y=value(b,key);if(x===null)return y===null?Number(b.dataset.score)-Number(a.dataset.score):1;if(y===null)return -1;return (desc?y-x:x-y)||Number(b.dataset.score)-Number(a.dataset.score);});
 const f=document.createDocumentFragment();for(const row of rows){const visible=(!q||row.dataset.name.toLowerCase().includes(q))&&(!selected||row.dataset.provider===selected);row.hidden=!visible;f.appendChild(row);if(visible)count++;}tbody.append(f);
 $("rank-count").textContent=count+"개 모델 · "+sort.options[sort.selectedIndex].text;$("rank-empty").hidden=count!==0;
 }
 search.addEventListener("input",refresh);provider.addEventListener("change",refresh);sort.addEventListener("change",refresh);
 $("rank-reset").addEventListener("click",()=>{search.value="";provider.value="";sort.value="score";refresh();});$("rank-controls").hidden=false;refresh();
}
if($("compare-controls")){
 const models=JSON.parse($("model-snapshot").textContent),byId=new Map(models.map(m=>[m.id,m])),selects=[1,2,3].map(i=>$("compare-"+i)),defaults=selects.map(s=>s.dataset.default),table=$("model-comparison-table");
 selects.forEach((s,i)=>{const f=document.createDocumentFragment();if(i===2){const o=node("option","선택 안 함");o.value="";f.append(o);}for(const m of models){const o=node("option",m.name+" · "+m.provider);o.value=m.id;f.append(o);}s.replaceChildren(f);s.value=defaults[i];});
 const addLink=(td,url,label)=>{if(!url)return;if(td.childNodes.length)td.append(node("br"));const a=node("a",label);a.href=url;if(url.startsWith("https://")){a.target="_blank";a.rel="noopener noreferrer";}td.append(a);};
 function refresh(){
 const ms=selects.map(s=>byId.get(s.value)).filter(Boolean);
 selects.forEach(s=>Array.from(s.options).forEach(o=>{o.disabled=o.value!==""&&selects.some(t=>t!==s&&t.value===o.value);}));
 const head=node("thead"),hr=node("tr"),label=node("th","비교 기준");label.scope="col";hr.append(label);
 for(const m of ms){const th=node("th",m.name);th.scope="col";th.append(node("small",m.provider));hr.append(th);}head.append(hr);
 const body=node("tbody"),metric=(label,render)=>{const row=node("tr"),th=node("th",label);th.scope="row";row.append(th);for(const m of ms){const td=node("td");render(td,m);row.append(td);}body.append(row);};
 metric("ECI 성능 점수",(td,m)=>td.textContent=fmt(m.score));
 metric("ECI 추정 구간",(td,m)=>td.textContent=m.low===null?"미공개":fmt(m.low)+"–"+fmt(m.high));
 const price=(td,m,key)=>{if(!m.price){td.textContent="미확인";return;}td.textContent="$"+m.price[key].toFixed(2);td.append(node("small",m.price.conditions+" · "+m.price.verified_on));};
 metric("입력 가격 (USD/100만 토큰)",(td,m)=>price(td,m,"input"));metric("출력 가격 (USD/100만 토큰)",(td,m)=>price(td,m,"output"));
 metric("출력 속도 (토큰/초)",(td,m)=>{td.textContent=m.speed?fmt(m.speed.tokens_per_second):"미확인";if(m.speed)td.append(node("small",m.speed.conditions+" · "+m.speed.verified_on));});
 metric("모델 공개일",(td,m)=>td.textContent=m.release);metric("접근 방식 (출처 기준)",(td,m)=>td.textContent=m.access);
 metric("출처 및 관련 서비스",(td,m)=>{addLink(td,"https://epoch.ai/eci","성능 원문 ↗");addLink(td,m.price?.url,"가격 원문 ↗");addLink(td,m.speed?.url,"속도 원문 ↗");addLink(td,m.service,"서비스 안내 →");});
 table.replaceChildren(table.caption,head,body);$("compare-status").textContent=ms.length+"개 모델 비교";
 }
 selects.forEach(s=>s.addEventListener("change",refresh));$("compare-reset").addEventListener("click",()=>{selects.forEach((s,i)=>s.value=defaults[i]);refresh();});$("compare-controls").hidden=false;refresh();
}
})();
