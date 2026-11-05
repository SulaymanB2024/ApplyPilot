import {createHousingCompletionEmitter,comparablePropertyIds} from './decision-completion.mjs';
import {money,preferredPlan,destinations,walkEstimate,paymentLabel,specialRoom,unavailable} from './model.mjs';
import {loadLiveHousingData} from './live-observations.mjs';
import {FEATURE_LABELS,decisionStorageKey,finiteInput,planKey,publicState,publicLink,safeExplorer,quoteFor,costItem,costDifference,commuteValue,personalValue,applicablePremiums,matchedListingDifference} from './decision-model.mjs';

const $=s=>document.querySelector(s);
const reportHousingCompletion=createHousingCompletionEmitter();
function reportComparison(event){const ids=comparablePropertyIds(items,scenario,$('#decision-quotes').checked?explorer.quotes:{},stay());reportHousingCompletion({event,action:'compare',propertyIds:ids,compatible:ids.length>=2,rendered:!$('#decision-tools').hidden&&!!$('.decision-cost-table tbody tr')});}
const esc=v=>String(v??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;');
const number=v=>Number.isFinite(v)?new Intl.NumberFormat('en-US',{maximumFractionDigits:2}).format(v):'—';
const range=(low,high)=>low==null?'Quote needed':money(low)+(high!=null&&Math.abs(high-low)>.009?'–'+money(high):'');
const read=key=>{try{const v=JSON.parse(localStorage.getItem(key)||'{}');return v&&typeof v==='object'&&!Array.isArray(v)?v:{};}catch{return {};}};
const dateText=value=>String(value??'').slice(0,10);
const privacyNote='Saved on this device. Your inputs are not included in shared links.';
let data,evidence,items=[],baseline='',destination='tower',focus='',storageOK=true;
const explorer=safeExplorer(read('ut-housing-explorer-v1'));
const personal=read(decisionStorageKey);
personal.times=personal.times&&typeof personal.times==='object'?personal.times:{};
personal.values=personal.values&&typeof personal.values==='object'?personal.values:{};
const scenario={...explorer.scenario,...safeExplorer({scenario:personal.scenario??explorer.scenario}).scenario};
function announce(message){$('#decision-status').textContent=message;}
function save(){
 personal.scenario=scenario;
 try{localStorage.setItem(decisionStorageKey,JSON.stringify(personal));}catch{storageOK=false;announce('Browser storage is unavailable. Keep this page open or print your results before leaving.');}
}
function sync(push=false){history[push?'pushState':'replaceState'](null,'',publicLink(items,baseline,destination));}
function restore(){
 const state=publicState(location.href,data.properties);items=state.items;baseline=state.baseline;
 destination=new URL(location.href).searchParams.has('dest')?state.destination:explorer.scenario.destination;
 if(!Object.hasOwn(destinations,destination))destination='tower';
 if(!items.some(i=>i.key===focus)||focus===baseline)focus=items.find(i=>i.key!==baseline)?.key??'';
 $('#decision-destination').value=destination;
}
function costs(){return items.map(i=>costItem(i,scenario,$('#decision-quotes').checked?explorer.quotes:{}));}
function stay(){return {from:$('#decision-from').value,through:$('#decision-through').value};}
function difference(base,item){return costDifference(base,item,stay());}
function activeValues(){const key=baseline+'::'+focus;const v=personal.values[key];return v&&typeof v==='object'?v:{};}
function times(){const v=personal.times[destination];return v&&typeof v==='object'?v:{};}
function timeResult(base,item,delta){return commuteValue({baselineMinutes:times()[base?.key],minutes:times()[item.key],roundTrips:$('#decision-trips').value,weeks:$('#decision-weeks').value,costLow:delta.low,costHigh:delta.high});}
function cash(item,kind=null){
 const fees=(item.q.upfront??item.p.upfront??[]).filter(f=>!/^\d{4}-\d{2}$/.test(f.rateYear??'')||f.rateYear===item.q.year);
 const relevant=kind?fees.filter(f=>f.kind===kind):fees.filter(f=>f.kind!=='annual');
 return relevant.length?money(kind==='deposit'?item.cost.deposits:kind==='prepaid'?item.cost.prepaid:item.cost.signingKnown):'Not itemized';
}
function columnHeading(item){return `<h3>${esc(item.p.name)}</h3><p class="decision-plan-name">${esc(item.q.name)} · ${esc(item.q.year)}${item.key===baseline?' · Starting plan':''}</p>`;}
function warning(item){
 const q=item.q,notices=[];
 if(q.restricted)notices.push('Eligibility required');if(specialRoom(q))notices.push('Windowless / unusual room');if(unavailable(q))notices.push('Advertised as unavailable / waitlist');
 if(q.requiresConfirmation)notices.push('Room occupancy needs confirmation');if(q.priceConflict||q.requiresPriceConfirmation)notices.push('Prices need confirmation');
 if(q.isStartingPrice)notices.push('Starting price');return notices.length?`<p class="decision-warning">${notices.map(esc).join(' · ')}</p>`:'';
}
function renderSelection(){
 $('#decision-selections').innerHTML=items.map(i=>`<div class="decision-selection"><input type="radio" name="decision-baseline" id="base-${esc(i.key)}" value="${esc(i.key)}" ${i.key===baseline?'checked':''}><label for="base-${esc(i.key)}">${esc(i.p.name)}${i.key===baseline?'<b>Starting plan</b>':''}<small>${esc(i.q.name)} · ${esc(i.q.year)} · ${esc(paymentLabel(i.q))}</small></label><button class="text-link" type="button" data-remove="${esc(i.key)}" aria-label="Remove ${esc(i.p.name)} ${esc(i.q.name)}">Remove</button></div>`).join('')||'<p class="decision-fine">Add your first plan above, then another option to compare.</p>';
 $('#decision-add-button').disabled=items.length>=4;
 $('#decision-add-button').textContent=items.length>=4?'Four plans selected':'Add plan';
 $('#decision-share').disabled=!items.length;
 const alternatives=items.filter(i=>i.key!==baseline);
 if(!alternatives.some(i=>i.key===focus))focus=alternatives[0]?.key??'';
 $('#decision-value-plan').innerHTML=alternatives.map(i=>`<option value="${esc(i.key)}">${esc(i.p.name+' · '+i.q.name)}</option>`).join('')||'<option value="">Add a second plan</option>';
 $('#decision-value-plan').value=focus;$('#decision-value-plan').disabled=!alternatives.length;
}
function renderCosts(){
 const entries=costs(),base=entries.find(i=>i.key===baseline);
 const cell=(amount,note='')=>`<strong>${amount}</strong>${note?`<small>${esc(note)}</small>`:''}`;
 const leasePaymentNote=i=>{
  const recurring=quoteFor(i,explorer.quotes)?.recurring;
  const privatePayment=i.cost.quoted&&i.q.contractPrice==null&&typeof recurring==='number';
  return `${i.q.contractPrice!=null?'Published contract':i.q.installments+' payments'} · ${i.budget.split?'for the whole apartment':i.q.basis??'Confirm who this price covers'}${privatePayment?' · uses your enabled private quote':''}. Other charges are listed separately.`;
 };
 const rows=[
  ['Fixed payment',i=>cell(range(i.cost.known,i.cost.knownHigh),i.cost.quoted?'Your enabled private quote':'Advertised; checked '+(i.q.checkedAt??i.p.checkedAt))],
  ['Monthly budget',i=>cell(i.cost.monthlyComparable?range(i.budget.low,i.budget.high):'Not a monthly rate',i.budget.split?`Your equal rent share, ${i.budget.people} people`:paymentLabel(i.q))],
  ['Occupancy dates',i=>cell(esc(i.q.leaseStart??'Confirm start')+' → '+esc(i.q.leaseEnd??'Confirm end'))],
  ['Known lease payments',i=>cell(i.cost.contractKnown==null?'Confirm lease total':range(i.cost.contractKnown,i.cost.contractKnownHigh),i.cost.contractKnown==null?'Ask for the price and payment schedule for this plan.':leasePaymentNote(i))],
  ['Lease spending with extras',i=>cell(i.cost.leaseScenario==null?'Confirm remaining costs':range(i.cost.leaseScenario,i.cost.leaseUpper),i.budget.split?'Whole-unit total; your personal lease total needs itemized fees.':i.cost.leaseScenario==null?'Known lease payments are above. Confirm the remaining costs and payment timing.':i.cost.gaps.length?'Scenario; charges still need confirmation.':'Includes selected allowances and known nonrefundable fees.'),'decision-total'],
  ['Difference from starting plan',i=>{const d=difference(base,i);return i.key===baseline?'Starting plan':esc(d.reason??`${range(d.low,d.high)} across the lease`);},'decision-delta'],
  ['Signing cash, known portion',i=>cell(cash(i),'First-payment timing and other deposits may be additional.')],
  ['Refundable deposit',i=>cell(cash(i,'deposit'),'Kept separate from lease spending.')],
  ['Credited advance rent',i=>cell(cash(i,'prepaid'),'Part of signing cash; not added to lease spending again.')],
  ['Before you sign',i=>`<details><summary>${i.cost.gaps.length?i.cost.gaps.length+' costs / terms to confirm':'Check the lease terms'}</summary><ul>${(i.cost.gaps.length?i.cost.gaps:['Confirm the exact room, availability and written lease.']).map(x=>`<li>${esc(x)}</li>`).join('')}</ul><p>${esc(i.p.eligibility)}</p></details><a href="/housing/${encodeURIComponent(i.p.id)}#plan=${encodeURIComponent(i.q.id)}">Exact plan, sources & private quote ↗</a>`],
 ];
 $('#decision-costs').innerHTML=entries.length?`<div class="decision-table-scroll" role="region" aria-label="Plan cost comparison. Scroll horizontally for all plans." tabindex="0"><p class="decision-table-hint" aria-hidden="true">Scroll sideways to see every plan ↔</p><table class="decision-cost-table" data-plan-count="${entries.length}"><caption class="sr-only">Costs and lease terms for your selected floor plans</caption><thead><tr><th scope="col">Cost & terms</th>${entries.map(i=>`<th scope="col">${columnHeading(i)}${warning(i)}</th>`).join('')}</tr></thead><tbody>${rows.map(([label,render,className])=>`<tr${className?` class="${className}"`:''}><th scope="row">${esc(label)}</th>${entries.map(i=>`<td>${render(i)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`:'<p class="decision-fine">Your cost comparison will appear here after you add a plan.</p>';
 renderCommute();renderValueResult();
}
function renderTimes(){
 $('#decision-times').innerHTML=items.map(i=>{
  const w=walkEstimate(i.p,destination),v=finiteInput(times()[i.key],0,240);
  return `<div class="decision-column">${columnHeading(i)}<p class="decision-fine">${w?'Map estimate: about '+w.low+'–'+w.high+' minutes.':'No map estimate for this residence.'}</p><label class="decision-times-label"><span>Your one-way time to ${esc(destinations[destination].name)} (minutes)</span><input type="number" min="0" max="240" step="0.5" data-time="${esc(i.key)}" value="${v??''}" placeholder="Enter your time"></label></div>`;
 }).join('');
}
function renderCommute(){
 const entries=costs(),base=entries.find(i=>i.key===baseline);
 $('#decision-commute').innerHTML=entries.filter(i=>i.key!==baseline).map(i=>{
  const d=difference(base,i),v=timeResult(base,i,d);
  return `<article class="decision-column">${columnHeading(i)}${v.hours==null?`<p class="decision-fine">${esc(v.reason)}</p>`:`<p class="decision-commute-number">${number(Math.abs(v.weekly))} ${Math.abs(v.weekly)===1?'hour':'hours'} ${v.weekly<0?'extra':'saved'}<small>each active week · ${number(Math.abs(v.hours))} hours across your entered weeks</small></p>${v.low!=null?`<p class="decision-commute-number">${range(v.low,v.high)}<small>extra lease spending per hour saved</small></p>`:''}<p class="decision-fine">${esc(d.reason??v.reason??'Uses the full lease cost difference, including payments during weeks away.')}</p>${i.cost.gaps.length||base?.cost.gaps.length?'<p class="decision-fine">Based on known costs and your allowances; charges without a confirmed amount can change this result.</p>':''}`}</article>`;
 }).join('');
}
function featureRow(record,item,key){
 const f=record?.features.find(f=>f.key===key);
 if(!f||f.state==='unknown')return 'Not confirmed';
 if(f.planIds?.length&&!f.planIds.includes(item.q.id))return 'Not confirmed for this plan';
 const conditions=[];
 if(f.scope==='selected-plans'&&!f.planIds?.length)conditions.push('Advertised for selected rooms; confirm this exact plan.');
 if(f.sourceIds.includes('review-b-quarters-manual'))conditions.push('From the 2026–27 resident guide; confirm the charges and package for your lease.');
 else if(/2026.*(?:operational|move-in)|2026 operational/i.test(f.note))conditions.push('From a 2026 move-in guide; confirm utility charges for your lease.');
 if(/Fall2027 full-term/i.test(f.note))conditions.push('Published for fall 2027 full-term leases; other terms need confirmation.');
 if(record.propertyId==='college-houses-taos'&&key==='windows')conditions.push('Room categories differ between spring 2027 and 2027–28; confirm your assigned room.');
 if(f.state==='conflicting')conditions.push('Sources disagree; confirm with the operator.');
 return esc(f.value)+conditions.map(s=>`<small>${esc(s)}</small>`).join('');
}
function sourceLinks(record,ids){return [...new Set(ids)].map(id=>record.sources.find(s=>s.id===id)).filter(s=>s&&/^https:\/\//.test(s.url)).map(s=>`<a href="${esc(s.url)}" target="_blank" rel="noreferrer">Official source ↗</a>`).join(' · ');}

function renderMarket(){
 const base=items.find(i=>i.key===baseline),item=items.find(i=>i.key===focus);
 $('#decision-personal').hidden=!item;
 if(!base||!item){$('#decision-feature-comparison').innerHTML='';$('#decision-market').innerHTML='<p class="decision-fine">Add another plan to compare its features.</p>';return;}
 const a=evidence.records.find(r=>r.propertyId===base.p.id),b=evidence.records.find(r=>r.propertyId===item.p.id);
 const table=`<table class="decision-features-table"><caption class="sr-only">Features for the starting plan and selected alternative</caption><thead><tr><th>Feature</th><th>${esc(base.p.name)}<small>${esc(base.q.name)} · ${esc(base.q.year)} · Starting plan</small></th><th>${esc(item.p.name)}<small>${esc(item.q.name)} · ${esc(item.q.year)}</small></th></tr></thead><tbody>${Object.entries(FEATURE_LABELS).map(([k,label])=>`<tr><th scope="row">${label}</th><td>${featureRow(a,base,k)}</td><td>${featureRow(b,item,k)}</td></tr>`).join('')}</tbody></table>`;
 const relevant=[...new Set([a,b].filter(Boolean))];
 const premiums=applicablePremiums(relevant,[base,item]).map(({r,p})=>`<div class="decision-premium"><div><strong>${esc(p.label)} · ${esc(data.properties.find(i=>i.id===r.propertyId)?.name)}</strong><small>${p.includedInAdvertisedPayment===true?'Built into the applicable payment.':p.includedInAdvertisedPayment===false?'Separate optional charge.':'Payment inclusion needs confirmation.'} ${p.leaseYear?esc(p.leaseYear)+'.':'Lease year unconfirmed.'} ${!p.planIds?.length?'Confirm eligibility for your exact plan.':''}</small><details><summary>Conditions & source</summary><p>${p.planIds?.length?'For: '+[base,item].filter(i=>i.p.id===r.propertyId&&p.planIds.includes(i.q.id)).map(i=>esc(i.p.name+' · '+i.q.name)).join('; '):'Ask which rooms qualify before paying for this feature.'} ${/fall\s*2026/i.test(p.note)?'This guide was published in fall 2026; ask for the price for your lease.':''}</p><p>${sourceLinks(r,p.sourceIds)} · Checked ${esc(dateText(p.observedAt))}</p></details></div><strong>${range(p.low,p.high)}<small>${esc(p.cadence==='monthly'?'per month':p.cadence==='per-payment'?'per payment':p.cadence==='annual'?'per year':'one time')}</small></strong></div>`).join('');
 const offer=matchedListingDifference(base,item);
 const matched=offer?`<p class="decision-note">These are variants of the same named layout and lease. Listed payments differ by ${range(offer.low,offer.high)} per payment${offer.leaseLow!=null?' ('+range(offer.leaseLow,offer.leaseHigh)+' across '+offer.payments+' payments)':''}. Several features can differ. Personal quotes and budget allowances are separate.</p>`:'';
 $('#decision-feature-comparison').innerHTML=table+matched;
 $('#decision-market').innerHTML='<h3>Operator feature prices</h3><p class="decision-fine">These feature prices keep their own dates and terms. They do not change the selected plan’s dated payment.</p>'+ (premiums||'<p class="decision-fine">No separate feature premium is confirmed for these properties. The price stays unknown.</p>')+`<details class="decision-market-sources"><summary>Research dates & sources</summary>${relevant.map(r=>`<p>${esc(data.properties.find(p=>p.id===r.propertyId)?.name)} · reviewed ${esc(dateText(r.reviewedAt))} · ${r.status==='blocked'?'Official pages could not be read':r.status==='partial'?'Some details still need confirmation':'Official sources checked'}<br>${sourceLinks(r,r.sources.map(s=>s.id))}</p>`).join('')||'<p>Expanded research is limited to the West Campus catalogue. Other properties retain their existing plan evidence.</p>'}</details>`;
}
function renderValues(){
 const values=activeValues();
 $('#decision-values').innerHTML=Object.entries(FEATURE_LABELS).map(([key,label])=>{
  const v=values[key]??{},n=finiteInput(v.amount,-100000,100000),unit=v.unit==='payment'?'payment':'lease';
  return `<div class="decision-value-row"><label for="value-${key}">${label}</label><input id="value-${key}" data-value="${key}" type="number" min="-100000" max="100000" step="1" value="${n??''}" placeholder="Optional $" aria-label="Extra ${label.toLowerCase()} value in dollars"><select data-unit="${key}" aria-label="${label} value period"><option value="lease" ${unit==='lease'?'selected':''}>Whole lease</option><option value="payment" ${unit==='payment'?'selected':''}>Per payment</option></select></div>`;
 }).join('');
 $('#decision-hourly').value=finiteInput(personal.hourly,0,10000)??'';
 renderValueResult();
}
function renderValueResult(){
 const entries=costs(),base=entries.find(i=>i.key===baseline),item=entries.find(i=>i.key===focus);
 if(!item||!base){$('#decision-value-result').innerHTML='';return;}
 const d=difference(base,item),t=timeResult(base,item,d);
 const v=personalValue({values:activeValues(),plan:item.q,hours:t.hours,hourly:$('#decision-hourly').value,costLow:d.low,costHigh:d.high});
 if(v.value==null){$('#decision-value-result').innerHTML=`<p class="decision-fine">${esc(v.reason)}</p>`;return;}
 const verdict=v.netLow==null?'Choose comparable lease terms for a net result.':v.netLow>=0?'Your declared values cover the extra cost.':v.netHigh<0?'The extra cost exceeds your declared values.':'The result depends on the final price within the range.';
 $('#decision-value-result').innerHTML=`<div class="decision-value-answer"><strong>${esc(verdict)}</strong><p>${money(v.features)} in feature value + ${money(v.time)} in time value = ${money(v.value)} over the lease.</p><p>${v.netLow==null?esc(d.reason??v.reason):`${money(v.value)} value − ${range(d.low,d.high)} extra lease spending = ${range(v.netLow,v.netHigh)} net value to you.`}</p>${base.cost.gaps.length||item.cost.gaps.length?'<p>Required charges still need confirmation, so this remains your budget scenario.</p>':''}<p>${privacyNote}</p></div>`;
}
function renderAll(){renderSelection();renderTimes();renderCosts();renderMarket();renderValues();}
function updatePlanDetails(){
 const select=$('#decision-plan'),p=data.properties.find(p=>p.id===$('#decision-property').value),q=p?.plans.find(q=>q.id===select.value);
 let note=$('#decision-plan-details');if(!note){note=document.createElement('span');note.id='decision-plan-details';note.className='decision-plan-details';select.after(note);select.setAttribute('aria-describedby',[select.getAttribute('aria-describedby'),'decision-plan-details'].filter(Boolean).join(' '));}
 note.hidden=!q;note.textContent=q?[q.name,leaseYear(q),paymentLabel(q),q.basis,q.restricted?'Eligibility required':'',specialRoom(q)?'Windowless / unusual room':'',unavailable(q)?'Unavailable / waitlist':''].filter(Boolean).join(' · '):'';
}
function leaseYear(q){const year=String(q.year??'').trim();return !year||/unknown|unverified|not.*(?:listed|posted|confirmed)/i.test(year)?'Lease year not listed':year.replace(/^(\d{4})-(\d{2})$/,'$1–$2');}
function planOption(p,q){
 const cost=costItem({p,q,key:planKey(p,q)},scenario,{}).cost,price=q.contractPrice??cost.known;
 const amount=price==null?'Price not listed':(q.isStartingPrice?'From ':'')+range(price,q.contractPrice!=null?price:cost.knownHigh)+(q.contractPrice!=null?' / contract':q.monthlyComparable?' / month':' / payment');
 return q.name+' · '+leaseYear(q)+' · '+amount;
}
function propertyPlans(){
 const p=data.properties.find(p=>p.id===$('#decision-property').value),select=$('#decision-plan');
 select.disabled=!p;select.innerHTML=p?p.plans.map(q=>`<option value="${esc(q.id)}">${esc(planOption(p,q))}</option>`).join(''):'<option value="">Choose a property first</option>';
 if(p)select.value=preferredPlan(p).id;updatePlanDetails();
}
function openReadingView(){
 if(document.body.classList.contains('gw-workspace'))return;
 const activate=()=>{const button=document.querySelector('.native-city-expand');if(!button)return false;if(button.getAttribute('aria-expanded')==='false')button.click();return true;};
 if(activate())return;
 const observer=new MutationObserver(()=>{if(activate())observer.disconnect();});
 observer.observe(document.body,{childList:true});
 addEventListener('pagehide',()=>observer.disconnect(),{once:true});
}
async function boot(){
 try{
  const responses=await Promise.all([fetch('/housing/data.json'),fetch('/housing/feature-evidence.json')]);
  if(responses.some(r=>!r.ok))throw Error('data request');[data,evidence]=await Promise.all(responses.map(r=>r.json()));
  if(!Array.isArray(data.properties)||!data.properties.length||evidence.schemaVersion!==1||!Array.isArray(evidence.records)||!evidence.records.length||evidence.records.some(r=>!r||typeof r.propertyId!=='string'||!r.propertyId||!Array.isArray(r.features)||!Array.isArray(r.sources))||new Set(evidence.records.map(r=>r.propertyId)).size!==evidence.records.length)throw Error('data format');
  $('#decision-property').insertAdjacentHTML('beforeend',[...data.properties].sort((a,b)=>a.name.localeCompare(b.name)).map(p=>`<option value="${esc(p.id)}">${esc(p.name+' · '+p.neighborhood)}</option>`).join(''));
  for(const key of ['utilities','insurance','furniture'])$('#decision-'+key).value=scenario[key];
  $('#decision-people').value=scenario.householdPeople;$('#decision-parking').checked=scenario.parking;
  $('#decision-quotes').checked=personal.useQuotes!==false;
  for(const k of ['from','through'])$('#decision-'+k).value=typeof personal[k]==='string'?personal[k]:'';
  $('#decision-trips').value=finiteInput(personal.trips,0,50)??5;$('#decision-weeks').value=finiteInput(personal.weeks,1,104)??'';
  restore();sync();renderAll();$('#decision-tools').hidden=false;announce('');openReadingView();
  const blocked=evidence.records.filter(r=>r.status==='blocked').length;
  $('#decision-coverage').textContent=`Housing feature research: ${evidence.records.length} property records. ${blocked?'Official sources could not be read for '+blocked+' places; their details stay unknown.':'Missing or conflicting details remain beside each property.'}`;
  $('#decision-property').addEventListener('change',propertyPlans);
  $('#decision-plan').addEventListener('change',updatePlanDetails);
  $('#decision-add').addEventListener('submit',event=>{
   event.preventDefault();if(items.length>=4)return;
   const p=data.properties.find(p=>p.id===$('#decision-property').value),q=p?.plans.find(q=>q.id===$('#decision-plan').value);if(!q)return;
   const key=planKey(p,q);if(items.some(i=>i.key===key)){announce('That exact plan is already in your comparison.');return;}
   items.push({p,q,key});if(!baseline)baseline=key;else focus=key;sync(true);renderAll();$('#decision-add').closest('details')?.removeAttribute('open');document.getElementById('base-'+key)?.focus({preventScroll:true});announce('Plan added.');reportComparison(event);
  });
  $('#decision-selections').addEventListener('click',event=>{
   const button=event.target.closest('[data-remove]');if(!button)return;
   items=items.filter(i=>i.key!==button.dataset.remove);if(!items.some(i=>i.key===baseline))baseline=items[0]?.key??'';sync(true);renderAll();$('#decision-property').closest('details')?.setAttribute('open','');$('#decision-property').focus();announce('Plan removed.');
  });
  $('#decision-selections').addEventListener('change',event=>{if(event.target.name!=='decision-baseline')return;baseline=event.target.value;sync(true);renderAll();document.getElementById('base-'+baseline)?.focus();announce('Starting plan updated.');reportComparison(event);});
  $('#decision-destination').addEventListener('change',()=>{destination=$('#decision-destination').value;sync(true);renderTimes();renderCommute();renderValueResult();});
  $('#decision-times').addEventListener('input',event=>{
   const key=event.target.dataset.time;if(!key)return;
   if(!personal.times[destination]||typeof personal.times[destination]!=='object')personal.times[destination]={};
   personal.times[destination][key]=event.target.value;save();renderCommute();renderValueResult();
  });
  for(const key of ['trips','weeks','hourly'])$('#decision-'+key).addEventListener('input',()=>{personal[key]=$('#decision-'+key).value;save();renderCommute();renderValueResult();});
  for(const key of ['from','through'])$('#decision-'+key).addEventListener('change',()=>{personal[key]=$('#decision-'+key).value;save();renderCosts();renderMarket();});
  for(const key of ['utilities','insurance','furniture'])$('#decision-'+key).addEventListener('input',()=>{const n=finiteInput($('#decision-'+key).value,0,key==='furniture'?10000:1000);if(n===null){announce('Enter a valid nonnegative budget amount.');return;}scenario[key]=n;save();renderCosts();});
  $('#decision-people').addEventListener('change',()=>{scenario.householdPeople=Number($('#decision-people').value);save();renderCosts();});
  $('#decision-parking').addEventListener('change',()=>{scenario.parking=$('#decision-parking').checked;save();renderCosts();});
  $('#decision-quotes').addEventListener('change',()=>{personal.useQuotes=$('#decision-quotes').checked;save();renderCosts();});
  $('#decision-value-plan').addEventListener('change',()=>{focus=$('#decision-value-plan').value;renderMarket();renderValues();});
  $('#decision-values').addEventListener('input',event=>{
   const k=event.target.dataset.value??event.target.dataset.unit;if(!Object.hasOwn(FEATURE_LABELS,k))return;
   const key=baseline+'::'+focus;if(!personal.values[key]||typeof personal.values[key]!=='object')personal.values[key]={};
   personal.values[key][k]={amount:$('#value-'+k).value,unit:document.querySelector(`[data-unit="${k}"]`).value};save();renderValueResult();
  });
  $('#decision-share').addEventListener('click',async()=>{const link=new URL(publicLink(items,baseline,destination),location.origin).href;try{await navigator.clipboard.writeText(link);announce('Link copied. Personal inputs are left out.');}catch{announce('Copy this public link: '+link);}});
  $('#decision-print').addEventListener('click',()=>window.print());
  addEventListener('popstate',()=>{restore();renderAll();});
  addEventListener('storage',event=>{if(event.key==='ut-housing-explorer-v1'){const fresh=safeExplorer(read(event.key));explorer.quotes=fresh.quotes;renderCosts();}});
  void loadLiveHousingData(data).then(next=>{if(next===data)return;data=next;items=items.map(item=>{const p=data.properties.find(p=>p.id===item.p.id),q=p?.plans.find(q=>q.id===item.q.id);return p&&q?{...item,p,q}:item;});const selected=$('#decision-plan').value;propertyPlans();if([...$('#decision-plan').options].some(option=>option.value===selected))$('#decision-plan').value=selected;updatePlanDetails();renderAll();});
 }catch{announce('The housing data could not load. Try again, or use the housing directory and downloadable research below.');}
}
void boot();
