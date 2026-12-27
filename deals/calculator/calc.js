(()=>{
 const form=document.getElementById('costs'), fields=form.elements;
 const show=(id,value)=>document.getElementById(id).textContent=value;
 const won=v=>v.toLocaleString('ko-KR')+'원';
 function compute(){
  const points=fields.kind.value==='points';
  fields.worth.disabled=!points;
  document.getElementById('conversion').hidden=!points;
  show('unit',points?'포인트':'원');
  if(!form.checkValidity()){
   for(const id of ['bill','deduct','points','gross','net','saving'])show(id,'—');
   show('explain','입력 범위를 확인하세요. 금액은 0 이상, 비율은 0~100%, 적용 기간은 0~12개월입니다.');
   return;
  }
  const n=name=>Number(fields[name].value);
  const price=n('price'), months=n('months'), cap=fields.cap.value===''?Infinity:n('cap');
  const credit=fields.eligible.checked&&months?Math.min(cap,Math.floor(price*Math.round(n('rate')*100)/10000)):0;
  const discount=points?0:credit;
  const annual=Math.round(credit*months*(points?n('worth'):1));
  const saved=annual-n('fee');
  show('bill',won(price-discount));
  show('deduct',won(discount));
  show('points',(points?credit:0).toLocaleString('ko-KR')+' P');
  show('gross',won(annual));
  show('net',won(price*12-saved));
  show('netLabel',saved<0?'연간 추가 부담':'연간 순절약액');
  show('saving',won(Math.abs(saved)));
  show('explain',!fields.eligible.checked||!months?'적용되는 혜택 없이 연회비만 반영했습니다.':points?'포인트는 청구 금액과 별개로 적립됩니다.':months+'개월간 청구 할인을 적용하고 연회비를 반영했습니다.');
 }
 form.addEventListener('submit',e=>e.preventDefault());
 form.addEventListener('input',compute);
 form.addEventListener('reset',()=>requestAnimationFrame(compute));
 compute();
})();