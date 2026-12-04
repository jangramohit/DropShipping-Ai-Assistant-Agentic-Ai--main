import { useEffect, useState } from 'react';
import { serviceMessage } from './presentation';
const API = process.env.REACT_APP_API_URL || 'http://127.0.0.1:8000/api/v1';
const money = n => n === null ? '—' : new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:2}).format(Number(n));
const today = new Date().toLocaleDateString('en-CA',{timeZone:'Asia/Kolkata'});
const initial = {name:'',platform:'Instagram',start_date:today,end_date:today,spend:'',clicks:'',orders:'',returns:'0',price:'',cost:'',return_loss:'0'};
export default function PerformanceTracker() {
  const [form,setForm]=useState(initial), [records,setRecords]=useState([]), [error,setError]=useState(''), [busy,setBusy]=useState(false), [loading,setLoading]=useState(true), [notice,setNotice]=useState('');
  useEffect(()=>{let active=true;fetch(API+'/performance').then(async r=>{if(!r.ok)throw new Error('Could not load saved results. Refresh to try again.');return r.json();}).then(data=>{if(active)setRecords(data);}).catch(e=>{if(active)setError(serviceMessage(e.message));}).finally(()=>{if(active)setLoading(false);});return()=>{active=false;};},[]);
  const update=e=>setForm({...form,[e.target.name]:e.target.value});
  async function submit(e){
    e.preventDefault();setError('');setNotice('');
    if(Number(form.returns)>Number(form.orders)){setError('Returned orders cannot exceed total orders.');return;}
    if(form.end_date<form.start_date){setError('End date must follow start date.');return;}
    setBusy(true);
    try{
      const payload={...form,clicks:Number(form.clicks),orders:Number(form.orders),returns:Number(form.returns)};
      const r=await fetch(API+'/performance',{method:'POST',headers:{'Content-Type':'application/json','Idempotency-Key':crypto.randomUUID()},body:JSON.stringify(payload)});
      const data=await r.json();if(!r.ok)throw new Error(typeof data.detail==='string'?data.detail:'Check your measurement values and date range.');
      setRecords(old=>[data,...old]);setNotice('Results saved. Your comparison is ready below.');setForm(initial);
    }catch(e){setError(serviceMessage(e.message));}finally{setBusy(false);}
  }
  function numeric(name,label,max='10000000',step='0.01',min='0') {return <label key={name}>{label}<input required type="number" name={name} min={min} max={max} step={step} value={form[name]} onChange={update}/></label>;}
  return <div><div className="india-heading"><span className="eyebrow">PERFORMANCE TRACKER</span><h1>Know what earns its place.</h1><p>Compare creative results. Understand your margin. Make your next test count.</p></div>
    {error&&<div className="banner error" role="alert">{error}</div>}{notice&&<p role="status" className="studio-note">{notice}</p>}
    <div className="studio-layout"><form className="panel studio-panel" onSubmit={submit}><span className="eyebrow">RECORD A TEST</span><h2>Bring your results into focus.</h2><div className="form-grid">
      <label>Product / creative name<input required name="name" minLength="3" maxLength="150" placeholder="Cotton tote · Everyday carry" value={form.name} onChange={update}/></label>
      <label>Platform<select name="platform" value={form.platform} onChange={update}>{['Instagram','Facebook','YouTube Shorts'].map(p=><option key={p}>{p}</option>)}</select></label>
      <label>Period start<input required type="date" name="start_date" value={form.start_date} onChange={update}/></label><label>Period end<input required type="date" name="end_date" min={form.start_date} value={form.end_date} onChange={update}/></label>
      {numeric('spend','Ad spend · ₹')}{numeric('clicks','Clicks','100000000','1')}{numeric('orders','Delivered orders before returns','10000000','1')}{numeric('returns','Returned / refunded orders','10000000','1')}{numeric('price','Net selling price per order · ₹','100000','0.01','0.01')}{numeric('cost','Cost per retained order · ₹','100000')}{numeric('return_loss','Total losses on returned orders · ₹')}
    </div><p className="studio-note">Use settled, attributed orders for one creative and date range. Net price excludes taxes remitted and discounts. Cost includes product, shipping and fees. Return losses are the total unrecovered costs on refunded orders; don’t count them again in retained-order cost.</p><button className="button primary" disabled={busy}>{busy?'Saving…':'Save results'}</button></form>
    <aside className="studio-aside"><span className="eyebrow">MEASURE WHAT MATTERS</span><h2>Revenue is only part of the story.</h2><p>Acquisition cost uses orders you actually keep. Return losses and ad spend are deducted before showing your contribution.</p><ol><li><strong>Record comparable periods</strong><p>Each entry is a separate snapshot. Use matching date ranges to compare creatives fairly.</p></li><li><strong>Check the margin</strong><p>Contribution after ads excludes fixed overhead. It is not your final business profit.</p></li><li><strong>Build repeatable evidence</strong><p>One positive test doesn’t prove that higher spend will work.</p></li></ol><a href="#sell">Create your next campaign ↗</a></aside></div>
    <div className="section-title"><h2>Creative results</h2><span>{records.length} saved measurements</span></div>
    {loading?<p role="status">Loading results…</p>:records.length===0?<div className="panel studio-panel"><h2>Your first result starts here.</h2><p>Record an ad test to see its acquisition cost, return-adjusted contribution and break-even comparison.</p></div>:<div className="performance-results">{records.map(r=><article className="panel studio-panel" key={r.id}><div className="studio-toolbar"><div><span className="eyebrow">{r.input.platform} · {r.input.start_date} — {r.input.end_date}</span><h2>{r.input.name}</h2></div><span className="tag">{r.metrics.status}</span></div><div className="performance-metrics"><div><small>Retained orders</small><strong>{r.metrics.retained_orders}</strong></div><div><small>Acquisition cost</small><strong>{money(r.metrics.cac)}</strong></div><div><small>Break-even acquisition cost</small><strong>{money(r.metrics.break_even_cac)}</strong></div><div><small>Contribution after ads</small><strong>{money(r.metrics.net_contribution)}</strong></div><div><small>Return-adjusted ROAS</small><strong>{r.metrics.roas===null?'—':`${r.metrics.roas}×`}</strong></div><div><small>Cost per click</small><strong>{money(r.metrics.cpc)}</strong></div></div><p>{r.metrics.insight}</p><details><summary>Recorded inputs & calculation</summary><p>Spend {money(r.input.spend)} · {r.input.clicks} clicks · {r.input.orders} orders · {r.input.returns} returns. Price {money(r.input.price)} · cost {money(r.input.cost)} · return losses {money(r.input.return_loss)}.</p><p>Contribution after ads = retained orders × (net price − cost) − return losses − ad spend. A dash means the metric has no valid denominator.</p></details></article>)}</div>}
  </div>;
}
