import { useEffect, useState } from 'react';
import { serviceMessage } from './presentation';
const API=process.env.REACT_APP_API_URL || 'http://127.0.0.1:8000/api/v1';
async function api(path,body){const r=await fetch(API+path,body?{method:'POST',headers:{'Content-Type':'application/json','Idempotency-Key':crypto.randomUUID()},body:JSON.stringify(body)}:{});const d=await r.json();if(!r.ok)throw new Error(typeof d.detail==='string'?d.detail:'Check the plan details and try again.');return d;}
const today=()=>new Date().toLocaleDateString('en-CA',{timeZone:'Asia/Kolkata'});
const isOverdue=task=>task.status!=='done'&&task.due_date<today();
function Task({task,planId,onSave}){
  const [notes,setNotes]=useState(task.notes),[status,setStatus]=useState(task.status),[busy,setBusy]=useState(false),[error,setError]=useState('');
  const changed=notes!==task.notes||status!==task.status;
  async function save(){
    setBusy(true);setError('');
    try{
      const savedPlan=await api(`/launches/${planId}/tasks/${task.id}`,{status,notes});
      const savedTask=savedPlan.tasks.find(item=>item.id===task.id);
      if(savedTask){
        // Apply server normalization only if the operator has not edited again during the save.
        setNotes(current=>current===notes?savedTask.notes:current);
        setStatus(current=>current===status?savedTask.status:current);
      }
      onSave(savedPlan);
    }catch(e){setError(serviceMessage(e.message));}finally{setBusy(false);}
  }
  return <article className={`launch-task task-${task.status}`}><div className="task-date"><span>{task.category}</span><time dateTime={task.due_date}>{new Date(task.due_date+'T12:00:00').toLocaleDateString('en-IN',{day:'numeric',month:'short',year:'numeric'})}</time>{isOverdue(task)&&<small>Overdue</small>}</div><div className="task-content"><h3>{task.title}</h3><p>{task.detail}</p><details><summary>Notes & blockers{task.notes?' · Notes saved':''}</summary><textarea aria-label={`Notes for ${task.title}`} value={notes} maxLength={2000} rows={3} onChange={e=>setNotes(e.target.value)} placeholder="Supplier contact, next step, or reason this is blocked…"/></details>{error&&<p role="alert">{error}</p>}</div><div className="task-actions"><select aria-label={`Status for ${task.title}`} value={status} onChange={e=>setStatus(e.target.value)}><option value="todo">To do</option><option value="blocked">Blocked</option><option value="done">Done</option></select><button className="button secondary small" disabled={busy||!changed} onClick={save}>{busy?'Saving…':changed?'Save changes':'Saved'}</button></div></article>;
}
export default function LaunchPlanner(){
  const [plans,setPlans]=useState([]),[selected,setSelected]=useState(''),[creating,setCreating]=useState(false),[product,setProduct]=useState(''),[date,setDate]=useState(''),[filter,setFilter]=useState('all'),[search,setSearch]=useState(''),[error,setError]=useState(''),[busy,setBusy]=useState(false),[loading,setLoading]=useState(true);
  useEffect(()=>{let alive=true;api('/launches').then(d=>{if(alive){setPlans(d);setSelected(d[0]?.id||'');}}).catch(e=>{if(alive)setError(serviceMessage(e.message));}).finally(()=>{if(alive)setLoading(false);});return()=>{alive=false;};},[]);
  const plan=plans.find(p=>p.id===selected),done=plan?.tasks.filter(t=>t.status==='done').length||0,blocked=plan?.tasks.filter(t=>t.status==='blocked').length||0;
  const query=search.trim().toLowerCase();
  const visibleTasks=plan?.tasks.filter(task=>
    (filter==='all'||(filter==='overdue'?isOverdue(task):task.status===filter))&&
    (!query||[task.title,task.detail,task.category,task.notes].some(value=>String(value||'').toLowerCase().includes(query)))
  )||[];
  function update(item){setPlans(old=>old.map(p=>p.id===item.id?item:p));}
  async function create(e){e.preventDefault();setBusy(true);setError('');try{const p=await api('/launches',{product,launch_date:date});setPlans(old=>[p,...old]);setSelected(p.id);setCreating(false);setProduct('');setDate('');setFilter('all');setSearch('');}catch(e){setError(serviceMessage(e.message));}finally{setBusy(false);}}
  return <div className="launch-planner"><div className="india-heading"><span className="eyebrow">LAUNCH PLANNER</span><h1>A clear path to launch day.</h1><p>Samples, storefront, shipping. Give every last detail a date and a next step.</p></div>{error&&<div className="banner error" role="alert">{error}</div>}{loading?<p role="status">Loading your launch plans…</p>:<>
    <div className="studio-toolbar"><label className="launch-selector">Your launch<select aria-label="Choose launch plan" value={selected} onChange={e=>{setSelected(e.target.value);setFilter('all');setSearch('');}}>{!plans.length&&<option value="">No plans yet</option>}{plans.map(p=><option value={p.id} key={p.id}>{p.input.product} · {p.input.launch_date}</option>)}</select></label><button className="button primary" onClick={()=>setCreating(v=>!v)}>{creating?'Close':'New launch'}</button></div>
    {(creating||!plans.length)&&<form className="panel studio-panel launch-create" onSubmit={create}><div><span className="eyebrow">START WITH A DATE</span><h2>Prepare your first order.</h2><p>We’ll work backwards from launch day to build a nine-step operational checklist.</p></div><label>Product name<input required minLength={3} maxLength={150} value={product} onChange={e=>setProduct(e.target.value)} placeholder="Everyday cotton tote"/></label><label>Launch date<input required type="date" min={today()} value={date} onChange={e=>setDate(e.target.value)}/></label><button className="button primary" disabled={busy}>{busy?'Creating…':'Create launch plan'}</button></form>}
    {!plan&&<section className="launch-start" aria-label="Launch preparation stages"><div className="section-title"><h2>Your launch, step by step.</h2><span>Dates appear after you create a plan</span></div><div className="launch-preview-grid">{[['01','Sourcing','Start with the product','Inspect a sample and confirm stock, dispatch times and replacement terms.'],['02','Storefront','Build buyer confidence','Prepare original photos, accurate product details and a tested checkout.'],['03','Fulfilment','Prepare the first delivery','Check delivery coverage, returns handling and your packing process.']].map(([n,label,title,description])=><article className="panel studio-panel" key={n}><span className="eyebrow">{n} / {label}</span><h2>{title}</h2><p>{description}</p></article>)}</div><p className="studio-note">Create a plan above to receive dated tasks. You can then mark tasks done, flag blockers and save supplier notes.</p></section>}
    {plan&&<><div className="launch-summary"><div><span className="eyebrow">{plan.input.launch_date} / TARGET DATE</span><h2>{plan.input.product}</h2><p>{done===plan.tasks.length?'All checklist tasks complete. Review your plan before going live.':`${plan.tasks.length-done} tasks remain before your checklist is complete.`}</p></div><div className="launch-progress"><strong>{done}<span> / {plan.tasks.length}</span></strong><label htmlFor="readiness">Tasks complete</label><progress id="readiness" max={plan.tasks.length} value={done}/></div><div className="launch-blockers"><strong>{blocked}</strong><span>Open blockers</span></div></div>
    <div className="launch-filters" aria-label="Filter tasks">{[['all','All tasks'],['todo','To do'],['overdue','Overdue'],['blocked','Blocked'],['done','Done']].map(([key,label])=><button key={key} aria-pressed={filter===key} onClick={()=>setFilter(key)}>{label}</button>)}</div>
    <div className="studio-toolbar"><label className="launch-selector">Search tasks<input type="search" value={search} onChange={e=>setSearch(e.target.value)} placeholder="Title, category or saved notes"/></label><button className="button secondary small" disabled={!search} onClick={()=>setSearch('')}>Clear search</button></div>
    <p className="studio-note" role="status">{visibleTasks.length} of {plan.tasks.length} tasks shown</p>
    <div className="panel launch-task-list">{visibleTasks.map(task=><Task key={`${plan.id}/${task.id}`} task={task} planId={plan.id} onSave={update}/>)}{!visibleTasks.length&&<p className="studio-panel">{query?'No tasks match your search in this view.':'No tasks in this view.'}</p>}</div><p className="studio-note">Dates are planning suggestions, not supplier commitments. An overdue task is a prompt to review your timeline. Changes are stored when you select Save changes.</p></>}
  </>}</div>;
}
