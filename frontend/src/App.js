import { useEffect, useState } from 'react';
import MarketResearch from './MarketResearch';
import SellingStudio from './SellingStudio';
import LaunchPlanner from './LaunchPlanner';
import CustomerVoice from './CustomerVoice';
import LandingPage from './LandingPage';
import './App.css';
import './minimal.css';
import './selling.css';
import './bauhaus.css';
const paths = {home:'Overview', discover:'Research', sell:'Selling studio', launch:'Launch planner', voice:'Customer voice', guide:'How it works'};
function route() {
  const location = window.location;
  const raw = location.hash ? location.hash.slice(1) : location.pathname + location.search;
  const [path, query] = raw.replace(/^\/+/, '').split('?');
  const [requested, id] = (path || 'landing').split('/');
  const aliases = {'launch-planner':'launch', 'customer-voice':'voice', 'selling-studio':'sell', research:'discover', performance:'launch'};
  const page = aliases[requested] || requested;
  return {page: page === 'landing' ? 'landing' : paths[page] ? page : 'landing', id, query: query || ''};
}
export default function App() {
  const [current, setCurrent] = useState(route);
  const [health, setHealth] = useState(null);
  useEffect(() => {
    const change = () => { setCurrent(route()); window.scrollTo(0,0); };
    window.addEventListener('hashchange', change);
    window.addEventListener('popstate', change);
    fetch((process.env.REACT_APP_API_URL || 'http://127.0.0.1:8000/api/v1')+'/health').then(r=>r.json()).then(setHealth).catch(()=>{});
    return () => { window.removeEventListener('hashchange', change); window.removeEventListener('popstate', change); };
  }, []);
  if (current.page === 'landing') return <LandingPage section={current.id}/>;
  return <div className={`app-shell bauhaus page-${current.page}`}><aside className="sidebar">
    <a className="brand" href="#landing" aria-label="DropFlow home"><span className="brand-mark" aria-hidden="true"><i/><i/><i/></span><span>dropflow<span className="brand-period">.</span></span></a>
    <div className="workspace-label"><span className="workspace-avatar">D</span><div>Your workspace<small>India · Research & growth</small></div></div>
    <div className="nav-caption">WORKSPACE</div><nav aria-label="Main navigation">{Object.entries(paths).map(([key,label],i)=><a key={key} href={`#${key}`} aria-label={label} aria-current={current.page===key?'page':undefined} className={`nav-item ${current.page===key?'selected':''}`}><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="4"/><path d={['M7 12h10M12 7v10','M7 16l4-5 3 2 3-6','M7 16l10-9M8 7h9v9','M7 17V12M12 17V7M17 17V10','M7 8h10M7 12h7M7 16h4','M12 11v6M12 7v1'][i]}/></svg><span>{label}</span><small className="nav-number" aria-hidden="true">0{i+1}</small></a>)}</nav>
    <div className="sidebar-bottom"><div className="sidebar-composition" aria-hidden="true"><i/><i/><i/></div><div className="workspace-footer">FORM / FUNCTION <span>IN</span></div></div>
  </aside><div className="main-shell"><header className="topbar"><div className="breadcrumb">Workspace <span>/</span> <strong>{paths[current.page]}</strong></div><span className="market-label">India · INR</span></header><main>
    {current.page==='home' && <><div className="bauhaus-hero"><div className="india-heading"><span className="eyebrow">INDEPENDENT IDEAS. REAL POSSIBILITIES.</span><h1>Build something worth buying.</h1><p>Find your product, shape its story, and prepare for launch.</p><a className="button primary hero-cta" href="#discover">Start with research <span aria-hidden="true">↗</span></a></div><div className="bauhaus-art" aria-hidden="true"><svg viewBox="0 0 360 400"><rect x="0" y="0" width="360" height="400" fill="#f2cc32"/><path d="M0 0H180V180A180 180 0 0 1 0 0" fill="#2449d8"/><circle cx="270" cy="90" r="70" fill="#df382b"/><path d="M0 380L180 200L360 380Z" fill="#20211e"/><circle cx="180" cy="200" r="50" fill="#f5f1e7"/><path d="M0 190H360M180 0V400" stroke="#20211e" strokeWidth="2"/></svg><span>IDEA → EXPERIMENT → LAUNCH</span></div></div><div className="overview-section-title"><span className="eyebrow">THE WORKSHOP</span><span>04 TOOLS / ONE AMBITION</span></div><div className="overview-steps">{[['01','Research','Find your next opportunity','Explore Indian market signals and select a product to investigate.','discover'],['02','Selling studio','Give your product a voice','Create platform-specific hooks, ad copy and video scripts.','sell'],['03','Customer voice','Hear what buyers need','Analyse reviews and turn evidence into supplier checks.','voice'],['04','Launch planner','Get ready for your first order','Organise supplier checks, storefront tasks and fulfilment before your launch date.','launch']].map(([n,label,title,copy,path])=><a className="panel studio-panel overview-step" href={`#${path}`} key={path}><span className="eyebrow">{n} / {label}</span><h2>{title}</h2><p>{copy}</p><span className="overview-arrow">Open {label.toLowerCase()} ↗</span></a>)}</div></>}
    {current.page==='discover' && <MarketResearch health={health} reportId={current.id}/>}
    {current.page==='sell' && <SellingStudio key={`${current.id || ''}?${current.query}`} campaignId={current.id} query={current.query}/>}
    {current.page==='voice' && <CustomerVoice key={current.query} query={current.query}/>}
    {current.page==='launch' && <LaunchPlanner/>}
    {current.page==='guide' && <><div className="india-heading"><span className="eyebrow">A considered approach</span><h1>From an idea to your first sale.</h1><p>Research the opportunity. Shape the offer. Learn before you scale.</p></div><div className="growth-grid">{[['01','Research the market','Explore Indian search signals and develop product hypotheses. Validate demand and sourcing before committing.'],['02','Build your campaign','Bring a product into the selling studio. Confirm its facts and costs, then create platform-specific ad drafts.'],['03','Prepare for launch','Set a launch date, complete your operational checklist and resolve blockers before your first order.']].map(([n,t,d])=><article className="panel studio-panel" key={n}><span className="eyebrow">{n}</span><h2>{t}</h2><p>{d}</p></article>)}</div><p className="studio-note">Campaigns are saved drafts for your review. Publishing and budget changes remain in your control.</p></>}
  </main></div></div>;
}
