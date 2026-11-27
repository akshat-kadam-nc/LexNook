const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const state={subject:"all",priority:"all",query:"",read:new Set(JSON.parse(localStorage.getItem("lexprep-read")||"[]"))};
const subjects=$("#subjects"),grid=$("#questionGrid"),tpl=$("#cardTemplate"),reader=$("#reader");

function initSubjects(){
  const all=document.createElement("button"); all.className="subject-btn active"; all.dataset.subject="all"; all.innerHTML=`All subjects <small>${ANSWERS.length}</small>`; subjects.append(all);
  Object.entries(SUBJECTS).forEach(([key,s])=>{const b=document.createElement("button");b.className="subject-btn";b.dataset.subject=key;b.innerHTML=`${s.name} <small>${ANSWERS.filter(a=>a.subject===key).length}</small>`;subjects.append(b)});
  subjects.addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;state.subject=b.dataset.subject;$$('.subject-btn').forEach(x=>x.classList.toggle('active',x===b));render()});
}
function filtered(){return ANSWERS.filter(a=>(state.subject==='all'||a.subject===state.subject)&&(state.priority==='all'||String(a.priority)===state.priority)&&(!state.query||`${a.title} ${a.short} ${a.body.map(x=>x.text).join(' ')} ${a.cases.map(x=>x.name).join(' ')}`.toLowerCase().includes(state.query)))}
function render(){
  grid.innerHTML=""; const list=filtered().sort((a,b)=>a.priority-b.priority||parseInt(b.frequency)-parseInt(a.frequency));
  $("#sectionTitle").textContent=state.subject==='all'?"High-yield first":SUBJECTS[state.subject].name;
  $("#empty").hidden=!!list.length;
  list.forEach(a=>{const n=tpl.content.firstElementChild.cloneNode(true);n.dataset.id=a.id;n.querySelector('.priority').textContent=`Priority ${a.priority}`;n.querySelector('.frequency').textContent=`${a.frequency} papers`;n.querySelector('h3').textContent=a.short;n.querySelector('p').textContent=a.title;n.querySelector('.read-time').textContent=state.read.has(a.id)?'Studied ✓':'12–15 min';n.addEventListener('click',()=>openAnswer(a));n.addEventListener('keydown',e=>{if(e.key==='Enter')openAnswer(a)});grid.append(n)});updateProgress();
}
function openAnswer(a){
  $("#readerSubject").textContent=SUBJECTS[a.subject].name+` · Priority ${a.priority} · ${a.frequency}`;$("#readerShort").textContent=a.short;
  const sections=["Question","Synopsis","Introduction",...a.body.map(x=>x.heading),"Leading authorities","Illustration","Conclusion"];
  $("#readerNav").innerHTML=sections.map((x,i)=>`<a href="#s${i}">${x}</a>`).join('');
  let idx=0;$("#answer").innerHTML=`<p class="eyebrow">15-MARK ELABORATIVE ANSWER</p><h1>${a.short}</h1><p class="question" id="s${idx++}">${a.title}</p><section class="synopsis" id="s${idx++}"><h2>Synopsis</h2><ol>${a.synopsis.map(x=>`<li>${x}</li>`).join('')}</ol></section><section id="s${idx++}"><h2>Introduction</h2><p>${a.intro}</p></section>${a.body.map(x=>`<section id="s${idx++}"><h2>${x.heading}</h2><p>${x.text}</p></section>`).join('')}<section id="s${idx++}"><h2>Leading authorities</h2><div class="case-grid">${a.cases.map(c=>`<div class="case"><b>${c.name}</b><p>${c.note}</p></div>`).join('')}</div></section><section id="s${idx++}"><h2>Illustration</h2><p class="illustration"><b>Apply it:</b> ${a.illustration}</p></section><section id="s${idx++}"><h2>Conclusion</h2><p>${a.conclusion}</p></section><div class="exam-tip"><b>How to present:</b> Reproduce the synopsis first. Underline statutory sections, case names and the final distinction. Use the illustration only after stating the rule. These are study drafts—check your university’s prescribed text and the latest bare Act before the exam.</div>`;
  const mark=$("#markRead");mark.dataset.id=a.id;mark.classList.toggle('done',state.read.has(a.id));mark.textContent=state.read.has(a.id)?'Studied ✓':'Mark as studied';reader.showModal();reader.scrollTop=0;
}
function updateProgress(){const n=state.read.size;$("#progressLabel").textContent=`${n} / ${ANSWERS.length}`;$("#progressBar").style.width=`${n/ANSWERS.length*100}%`}
$("#closeReader").onclick=()=>reader.close();reader.addEventListener('click',e=>{if(e.target===reader)reader.close()});
$("#markRead").onclick=e=>{const id=+e.currentTarget.dataset.id;state.read.has(id)?state.read.delete(id):state.read.add(id);localStorage.setItem('lexprep-read',JSON.stringify([...state.read]));e.currentTarget.classList.toggle('done',state.read.has(id));e.currentTarget.textContent=state.read.has(id)?'Studied ✓':'Mark as studied';render()};
$("#search").oninput=e=>{state.query=e.target.value.trim().toLowerCase();render()};
$$('.chip').forEach(c=>c.onclick=()=>{state.priority=c.dataset.priority;$$('.chip').forEach(x=>x.classList.toggle('active',x===c));render()});
$("#themeBtn").onclick=()=>{document.body.classList.toggle('dark');localStorage.setItem('lexprep-theme',document.body.classList.contains('dark')?'dark':'light')};
if(localStorage.getItem('lexprep-theme')==='dark')document.body.classList.add('dark');
$("#focusBtn").onclick=e=>{document.body.classList.toggle('focus');e.currentTarget.setAttribute('aria-pressed',document.body.classList.contains('focus'))};
$("#startBtn").onclick=()=>openAnswer(ANSWERS.find(a=>a.priority===1));$("#randomBtn").onclick=()=>openAnswer(ANSWERS[Math.floor(Math.random()*ANSWERS.length)]);
initSubjects();render();
