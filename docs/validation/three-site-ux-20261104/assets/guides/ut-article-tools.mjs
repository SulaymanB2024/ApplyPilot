export const gradePoints=Object.freeze({A:4,'A-':3.67,'B+':3.33,B:3,'B-':2.67,'C+':2.33,C:2,'C-':1.67,'D+':1.33,D:1,'D-':0.67,F:0});
export const excludedGrades=['I','Q','W','X','S','U','CR'];
export const attendanceBudgets={resident:{tuition:[10858,13576],housingFood:[15420,15580],other:6230},parents:{tuition:[10858,13576],housingFood:[7910,7910],other:6230},nonresident:{tuition:[42554,51106],housingFood:[15420,15580],other:6230}};
export function calculateGpa(courses,previous={hours:'',gpa:''}){
  let hours=0,points=0,excludedHours=0;
  for(const [index,course] of courses.entries()){
    const creditText=course.credits.trim(),grade=course.grade.trim();if(!creditText&&!grade)continue;
    const credits=creditText?Number(creditText):NaN;
    if(!Number.isFinite(credits)||credits<=0)return {error:`Enter positive credit hours for course ${index+1}.`};
    if(excludedGrades.includes(grade)){excludedHours+=credits;continue;}
    if(!Object.hasOwn(gradePoints,grade))return {error:`Choose a grade for course ${index+1}.`};
    hours+=credits;points+=credits*gradePoints[grade];
  }
  const hasPrevious=Boolean(previous.hours.trim()||previous.gpa.trim());let priorHours=0,priorPoints=0;
  if(hasPrevious){
    priorHours=previous.hours.trim()?Number(previous.hours):NaN;const gpa=previous.gpa.trim()?Number(previous.gpa):NaN;
    if(!Number.isFinite(priorHours)||priorHours<=0)return {error:'Enter more than zero credit hours for your earlier GPA, or clear both earlier fields.'};
    if(!Number.isFinite(gpa)||gpa<0||gpa>4)return {error:'Enter a previous GPA from 0 to 4, or clear both previous fields.'};
    priorPoints=priorHours*gpa;
  }
  if(![hours,points,excludedHours,priorHours+hours,priorPoints+points].every(Number.isFinite))return {error:'The entered totals are too large to calculate.'};
  return {error:null,hours,points,excludedHours,semester:hours?points/hours:null,cumulative:hasPrevious?(priorPoints+points)/(priorHours+hours):null};
}
export function admissionRates(input){
  const parse=value=>value.trim()===''?null:Number(value);
  const applicants=parse(input.applicants),admitted=parse(input.admitted),enrolled=parse(input.enrolled);
  if([applicants,admitted,enrolled].some(value=>value!==null&&(!Number.isSafeInteger(value)||value<0)))return {error:'Use whole numbers of people, zero or more.'};
  if(applicants===null||applicants===0)return {error:'Enter at least one applicant.'};
  if(admitted===null)return {error:'Enter the number of offers. The number who enrolled can’t replace it.'};
  if(admitted>applicants||(enrolled!==null&&enrolled>admitted))return {error:'Offers can’t exceed applications, and enrollment can’t exceed offers. Use the same entering class.'};
  return {error:null,acceptance:100*admitted/applicants,yield:enrolled===null||admitted===0?null:100*enrolled/admitted,enrolledApplicants:enrolled===null?null:100*enrolled/applicants};
}
export function admissionSummary(input){
 const result=admissionRates(input);if(result.error)return result.error;
 const enrollment=input.enrolled.trim()===''?'The number who enrolled isn’t entered.':result.yield===null?'With zero offers, there’s no offer-to-enrollment percentage to calculate.':`Of those offered a place, ${result.yield.toFixed(2)}% enrolled.`;
 return `Acceptance rate: ${result.acceptance.toFixed(2)}%. ${enrollment}`;
}

export function housingBudget(input){
  const values=Object.fromEntries(Object.entries(input).map(([key,value])=>[key,value.trim()===''?null:Number(value)]));
  if(Object.values(values).some(value=>value!==null&&(!Number.isFinite(value)||value<0||value>1000000)))return {error:'Use nonnegative numbers for costs and a whole number of payments.'};
  if(values.rent===null||values.payments===null)return {error:'Enter the rent per payment and the number of payments.'};
  if(!Number.isInteger(values.payments)||values.payments<1||values.payments>60)return {error:'Use a whole number of rent payments from 1 to 60.'};
  if(values.fundingMonths!==null&&(values.fundingMonths<=0||values.fundingMonths>60))return {error:'Use a funding period greater than zero and no longer than 60 months.'};
  const missing=['recurring','upfront','food'].filter(key=>values[key]===null);
  const subtotal=values.payments*(values.rent+(values.recurring??0))+(values.upfront??0)+(values.food??0);
  return {error:null,subtotal,missing,funding:values.fundingMonths===null?null:subtotal/values.fundingMonths,deposit:values.deposit};
}

if(typeof document!=='undefined'){
  for(const tool of document.querySelectorAll('[data-path-tool]')){
    const select=tool.querySelector('[data-path-choice]');
    select.addEventListener('change',()=>{for(const result of tool.querySelectorAll('[data-path-result]'))result.hidden=result.dataset.pathResult!==select.value;});
  }
  const money=value=>value.toLocaleString('en-US',{style:'currency',currency:'USD',maximumFractionDigits:0});
  const showResult=(form,metrics,notes=[])=>{
    const output=form.querySelector('[data-tool-result]');output.replaceChildren();output.classList.add('ut-tool-result');output.setAttribute('aria-atomic','true');
    for(const [label,value] of metrics){
      const metric=document.createElement('span'),name=document.createElement('span'),amount=document.createElement('strong');
      metric.className='ut-tool-metric';name.className='ut-tool-metric-label';name.textContent=label;amount.textContent=value;metric.append(name,amount);output.append(metric);
    }
    for(const text of notes){const note=document.createElement('span');note.className='ut-tool-result-note';note.textContent=text;output.append(note);}
  };
  const showError=(form,message)=>{const output=form.querySelector('[data-tool-result]');output.classList.remove('ut-tool-result');output.textContent=message;};
  for(const form of document.querySelectorAll('[data-admission-tool]')){
    const update=()=>{form.querySelector('[data-tool-result]').textContent=admissionSummary(Object.fromEntries(new FormData(form)));};
    form.addEventListener('submit',event=>{event.preventDefault();update();});form.addEventListener('input',update);update();
  }
  for(const form of document.querySelectorAll('[data-budget-tool]')){
    const attendance=form.querySelector('[data-attendance-choice]');
    const updateAttendance=()=>{const b=attendanceBudgets[attendance.value];form.querySelector('[data-attendance-result]').textContent=`Tuition: ${money(b.tuition[0])}–${money(b.tuition[1])} · Total estimated cost: ${money(b.tuition[0]+b.housingFood[0]+b.other)}–${money(b.tuition[1]+b.housingFood[1]+b.other)}`;};
    attendance.addEventListener('change',updateAttendance);updateAttendance();
    const update=()=>{
      const input=Object.fromEntries(new FormData(form)),result=housingBudget(input);if(result.error){showError(form,result.error);return;}
      const metrics=[['Costs entered',money(result.subtotal)]];
      if(result.funding!==null)metrics.push(['Set aside each month',money(result.funding)]);
      const notes=[`${Number(input.payments)} rent payments of ${money(Number(input.rent))}.`];
      if(result.missing.length)notes.push('Still to add: '+result.missing.map(key=>({recurring:'fees per payment',upfront:'sign-up fees',food:'food'}[key])).join(', ')+'.');
      notes.push(result.deposit===null?'Deposit not entered.':`Refundable deposit: ${money(result.deposit)}, held separately from these costs.`);
      if(result.funding!==null)notes.push('Your lease sets the payment due dates. The monthly reserve spreads these costs over your chosen budget period.');
      showResult(form,metrics,notes);
    };
    form.addEventListener('submit',event=>{event.preventDefault();update();});form.addEventListener('input',update);
  }
  for(const form of document.querySelectorAll('[data-gpa-tool]')){
    const container=form.querySelector('[data-gpa-courses]');let next=0;
    const update=()=>{
      const courses=[...container.querySelectorAll('fieldset')].map(field=>({credits:field.querySelector('input').value,grade:field.querySelector('select').value}));
      const result=calculateGpa(courses,{gpa:form.elements.previousGpa.value,hours:form.elements.previousHours.value});
      if(result.error){showError(form,result.error);return;}
      const metrics=[['Semester GPA',result.semester===null?'—':result.semester.toFixed(3)]];
      if(result.cumulative!==null)metrics.push(['Overall GPA',result.cumulative.toFixed(3)]);
      const notes=[`Hours used: ${result.hours.toFixed(2)} · Grade points: ${result.points.toFixed(2)}.`];
      if(result.excludedHours)notes.push(`Hours left out: ${result.excludedHours.toFixed(2)}.`);
      notes.push('UT calculates your official GPA.');showResult(form,metrics,notes);
    };
    const add=(credits='',grade='')=>{
      const field=document.createElement('fieldset');const id=++next;
      field.innerHTML=`<legend>Course ${id}</legend><div class="query-tool-fields"><label>Credit hours<input type="number" min="0" step="any"></label><label>Grade<select><option value="">Choose a grade</option><optgroup label="Letter grades">${Object.entries(gradePoints).map(([name,points])=>`<option value="${name}">${name} · ${points.toFixed(2)}</option>`).join('')}</optgroup><optgroup label="Grades outside your GPA">${excludedGrades.map(name=>`<option value="${name}">${name} · not in GPA</option>`).join('')}</optgroup></select></label><button type="button">Remove</button></div>`;
      field.querySelector('input').value=credits;field.querySelector('select').value=grade;
      field.querySelector('button').addEventListener('click',()=>{field.remove();update();});container.append(field);
    };
    const example=()=>{container.replaceChildren();next=0;add('3','A');add('3','B+');add('1','B');form.elements.previousGpa.value='';form.elements.previousHours.value='';update();};
    form.querySelector('[data-gpa-add]').addEventListener('click',()=>{add();update();});form.addEventListener('input',update);form.addEventListener('change',update);form.addEventListener('submit',event=>event.preventDefault());form.addEventListener('reset',event=>{event.preventDefault();example();});example();
  }
}
