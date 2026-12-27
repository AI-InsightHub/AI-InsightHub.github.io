const filters=document.querySelector('#filters');
const products=[...document.querySelectorAll('#products article')];
function update(){
 const {ai,bank,kind,spend}=Object.fromEntries(new FormData(filters));
 let count=0;
 for(const product of products){
  const d=product.dataset;
  product.hidden=!!((ai&&!d.ai.split(', ').includes(ai))||(bank&&bank!==d.bank)||
    (kind&&kind!==d.kind)||(spend&&Number(spend)<Number(d.spend)));
  if(!product.hidden)count++;
 }
 document.querySelector('#count').textContent='카드 '+count+'개';
 document.querySelector('#empty').hidden=count!==0;
}
filters.addEventListener('change',update);
filters.addEventListener('reset',()=>requestAnimationFrame(update));
update();