import { useEffect, useState } from 'react';
import { serviceMessage } from './presentation';
const API = process.env.REACT_APP_API_URL || 'http://127.0.0.1:8000/api/v1';
const money = value => new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:2}).format(Number(value));
async function api(path, body) {
  const response = await fetch(API+path, body ? {method:'POST',headers:{'Content-Type':'application/json','Idempotency-Key':crypto.randomUUID()},body:JSON.stringify(body)} : {});
  const data = await response.json();
  if (!response.ok) throw new Error(typeof data.detail==='string'?data.detail:'Check the campaign brief and try again.');
  return data;
}
function download(campaign) {
  const url=URL.createObjectURL(new Blob([JSON.stringify(campaign,null,2)],{type:'application/json'}));
  const a=document.createElement('a');a.href=url;a.download=`campaign-${campaign.id}.json`;a.click();URL.revokeObjectURL(url);
}
export default function SellingStudio({campaignId, query}) {
  const [brief,setBrief]=useState({product:'',facts:'',audience:'',language:'English',platforms:['Instagram','Facebook'],price:'',variable_cost:'',daily_budget:'500'});
  const [saved,setSaved]=useState([]), [campaign,setCampaign]=useState(null), [error,setError]=useState(''), [busy,setBusy]=useState(false), [notice,setNotice]=useState(''), [source,setSource]=useState('');
  useEffect(()=>{
    let alive=true;
    api('/campaigns').then(data=>{if(alive)setSaved(data);}).catch(e=>{if(alive)setError(serviceMessage(e.message));});
    const params=new URLSearchParams(query);
    if(params.get('report')) api('/research/'+encodeURIComponent(params.get('report'))).then(report=>{
      const index = params.get('idea');
      const idea = index !== null && /^\d+$/.test(index) ? report.result?.ideas[Number(index)] : null;
      if(!idea) throw new Error('The selected research idea could not be found. Enter your product below.');
      if(alive){setBrief(b=>({...b,product:idea.name,audience:idea.audience,language:report.input.language}));setSource(report.input.query);}
    }).catch(e=>{if(alive)setError(serviceMessage(e.message));});
    return ()=>{alive=false;};
  },[query]);
  useEffect(()=>{
    if(!campaignId || campaignId==='new')return;
    let alive=true, timer;
    const refresh=()=>api('/campaigns/'+encodeURIComponent(campaignId)).then(data=>{
      if(!alive)return;setCampaign(data);
      if(['QUEUED','RUNNING'].includes(data.status))timer=setTimeout(refresh,1600);
    }).catch(e=>{if(alive)setError(serviceMessage(e.message));});
    refresh();return()=>{alive=false;clearTimeout(timer);};
  },[campaignId]);
  const update=e=>setBrief({...brief,[e.target.name]:e.target.value});
  async function submit(e){e.preventDefault();setBusy(true);setError('');try{const c=await api('/campaigns',brief);window.location.hash=`sell/${c.id}`;}catch(e){setError(serviceMessage(e.message));}finally{setBusy(false);}}
  async function retry(){setBusy(true);setError('');try{await api(`/campaigns/${campaignId}/retry`,{});window.location.reload();}catch(e){setError(serviceMessage(e.message));}finally{setBusy(false);}}
  async function copy(ad){try{await navigator.clipboard.writeText(`${ad.hook}\n\n${ad.headline}\n\n${ad.copy}\n\n${ad.cta}\n\nCreative direction: ${ad.creative_direction}\n\nScript: ${ad.script}`);setNotice(`${ad.platform} draft copied.`);}catch{setNotice('Clipboard unavailable. Select the draft text to copy it.');}}
  const detail=campaignId && campaignId!=='new';
  return <div className="selling-studio"><div className="india-heading"><span className="eyebrow">SELLING STUDIO</span><h1>{detail ? campaign?.input.product || 'Your campaign' : 'Give your next idea a launch.'}</h1><p>Thoughtful ad content. Clear economics. A plan to grow.</p></div>
    {error&&<div className="banner error" role="alert">{error}</div>}{notice&&<p role="status" className="studio-note">{notice}</p>}
    {detail ? <><div className="studio-toolbar"><a href="#sell">← New campaign</a>{campaign?.status==='SUCCEEDED'&&<button className="button secondary" onClick={()=>download(campaign)}>Export campaign</button>}</div>
      {!campaign&&!error&&<p role="status">Loading campaign…</p>}
      {campaign&&['QUEUED','RUNNING'].includes(campaign.status)&&<div className="panel studio-panel" role="status"><h2>Shaping your campaign…</h2><p>Preparing your ad drafts and growth plan. You can return to this saved campaign anytime.</p></div>}
      {campaign?.status==='FAILED'&&<div className="panel studio-panel"><p role="alert">{serviceMessage(campaign.error)}</p><button className="button primary" disabled={busy} onClick={retry}>Retry generation</button></div>}
      {campaign?.status==='SUCCEEDED'&&<>
        {campaign.mode==='demo'&&<p className="studio-note">Illustrative content · Review and adapt before use.</p>}
        <p className="campaign-positioning">{campaign.result.positioning}</p>
        <div className="economics-grid"><div><small>Order contribution</small><strong>{money(campaign.economics.contribution)}</strong></div><div><small>Break-even acquisition cost</small><strong>{money(campaign.economics.break_even_cac)}</strong></div><div><small>Total daily test budget</small><strong>{money(campaign.economics.daily_budget)}</strong></div></div>
        <p className="studio-note">{campaign.economics.note}</p>{!campaign.economics.paid_ads_viable&&<div className="banner error">Your variable costs meet or exceed your price. Improve the margin before spending on paid acquisition.</div>}
        <div className="section-title"><h2>Ad drafts</h2><span>Review before publishing</span></div><div className="ad-grid">{campaign.result.ads.map(ad=><article className="panel studio-panel ad-draft" key={ad.platform}><div className="studio-toolbar"><span className="eyebrow">{ad.platform}</span><button className="button secondary small" onClick={()=>copy(ad)}>Copy draft</button></div><h2>{ad.hook}</h2><h3>{ad.headline}</h3><p className="ad-copy">{ad.copy}</p><span className="ad-cta">{ad.cta}</span><details><summary>Creative direction & video script</summary><p>{ad.creative_direction}</p><p className="ad-copy">{ad.script}</p></details></article>)}</div>
        <div className="section-title"><h2>A measured path to growth</h2><span>Evidence before expansion</span></div><div className="growth-grid">{campaign.result.stages.map((stage,i)=><article className="panel studio-panel" key={i}><span className="eyebrow">STAGE 0{i+1}</span><h2>{stage.title}</h2><ul>{stage.actions.map((a,j)=><li key={j}>{a}</li>)}</ul><h4>Move forward when</h4><p>{stage.advance_when}</p><h4>Pause when</h4><p>{stage.stop_when}</p></article>)}</div>
        <div className="panel studio-panel launch-checks"><h2>Before you launch</h2><ul>{campaign.result.checks_before_launch.map((c,i)=><li key={i}>{c}</li>)}</ul></div>
      </>}
    </> : <><div className="studio-layout"><form className="panel studio-panel" onSubmit={submit}><span className="eyebrow">THE CAMPAIGN BRIEF</span><h2>What are we selling?</h2>{source&&<p className="studio-note">Selected from research: “{source}”. Product and audience are ready below. Confirm facts and pricing to continue.</p>}<div className="form-grid">
      <label>Product name<input required name="product" minLength="3" maxLength="150" value={brief.product} onChange={update} placeholder="Everyday cotton tote"/></label>
      <label>Audience<input required name="audience" minLength="3" maxLength="300" value={brief.audience} onChange={update} placeholder="Urban commuters in India"/></label>
      <label className="full-width">Confirmed product facts<textarea required name="facts" minLength="10" maxLength="3000" rows="4" value={brief.facts} onChange={update} placeholder="Materials, dimensions, features and verified benefits. Only include claims you can support."/></label>
      <label>Language<select aria-label="Language" name="language" value={brief.language} onChange={update}>{['English','Hindi','Hinglish'].map(l=><option key={l}>{l}</option>)}</select></label>
      <label>Selling price · ₹<input required type="number" min="0.01" max="100000" step="0.01" name="price" value={brief.price} onChange={update}/></label>
      <label>Variable cost per order · ₹<input required type="number" min="0" max="100000" step="0.01" name="variable_cost" value={brief.variable_cost} onChange={update}/></label>
      <label>Total daily test budget · ₹<input required type="number" min="0.01" max="100000" step="0.01" name="daily_budget" value={brief.daily_budget} onChange={update}/></label>
    </div><p className="studio-note">Include product, shipping, payment fees, applicable taxes and expected return losses in your variable cost.</p><fieldset className="platform-picker"><legend>Choose your platforms</legend>{['Instagram','Facebook','YouTube Shorts'].map(p=><label key={p}><input type="checkbox" checked={brief.platforms.includes(p)} onChange={()=>setBrief({...brief,platforms:brief.platforms.includes(p)?brief.platforms.filter(v=>v!==p):[...brief.platforms,p]})}/>{p}</label>)}</fieldset><button className="button primary" disabled={busy||!brief.platforms.length}>{busy?'Creating…':'Create campaign'}</button></form>
      <aside className="studio-aside"><span className="eyebrow">FROM INTEREST TO INTENT</span><h2>An offer worth testing.</h2><p>Start with a specific audience and a benefit you can prove. Build your first campaign around one clear reason to buy.</p><ol><li><strong>Find the angle</strong><p>Platform-specific hooks, captions and video scripts.</p></li><li><strong>Know the numbers</strong><p>Understand the acquisition cost your margin can support.</p></li><li><strong>Learn, then grow</strong><p>Test your offer and creative before expanding your spend.</p></li></ol><a href="#discover">Start with product research ↗</a></aside></div>
      <div className="section-title"><h2>Saved campaigns</h2><span>{saved.length} campaigns</span></div><div className="saved-campaigns">{saved.length?saved.map(c=><a className="panel saved-campaign" href={`#sell/${c.id}`} key={c.id}><div><strong>{c.input.product}</strong><small>{c.input.platforms.join(' · ')} · {c.input.language}</small></div><span>{({SUCCEEDED:'Ready',QUEUED:'Queued',RUNNING:'Preparing',FAILED:'Needs attention'})[c.status]} ↗</span></a>):<p className="studio-note">Your campaigns will appear here.</p>}</div>
    </>}
  </div>;
}
