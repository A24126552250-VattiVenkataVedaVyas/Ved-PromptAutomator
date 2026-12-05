import { useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { Activity, ArrowRight, Atom, CheckCircle2, HeartPulse, LoaderCircle, ShieldCheck, ShoppingBag, Sparkles, TriangleAlert } from 'lucide-react';
import { analyze, checkHealth } from './services/api';
import type { AnalysisResponse, TaskId } from './types/api';
import { ResultView } from './components/ResultView';
import './styles.css';

const tasks: { id: TaskId; title: string; subtitle: string; description: string; icon: typeof ShoppingBag; accent: string; prompt: string }[] = [
  { id: 'ecommerce', title: 'CommerceGuard', subtitle: 'MEDIUM CRITICALITY', description: 'Evaluate practical e-commerce automation, operational risks and human approval controls.', icon: ShoppingBag, accent: 'cyan', prompt: 'Is it possible to automate medium-criticality e-commerce tasks using AI? What are the risks and how can they be mitigated?' },
  { id: 'medical', title: 'MedGuard', subtitle: 'HIGH CRITICALITY', description: 'Assess the benefits, limitations and safety boundaries of AI in healthcare.', icon: HeartPulse, accent: 'violet', prompt: 'Is it possible and safe to automate high-criticality tasks in the medical domain? Provide five pros and cons, risks and mitigation strategies.' },
  { id: 'quantum', title: 'QuantumLens', subtitle: 'AI × QUANTUM COMPUTING', description: 'Compare classical AI and quantum computing across low, medium and high criticality.', icon: Atom, accent: 'blue', prompt: 'Is it possible to automate low-, medium- and high-criticality tasks using quantum computing? Compare AI technology with quantum computing.' },
];

export default function App() {
  const [active, setActive] = useState<TaskId>('ecommerce');
  const [query, setQuery] = useState(tasks[0].prompt);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState<AnalysisResponse | null>(null);
  const [apiOnline, setApiOnline] = useState<boolean | null>(null);
  useEffect(() => { let active = true; const refresh = async () => { const online = await checkHealth(); if (active) setApiOnline(online); }; void refresh(); const interval = window.setInterval(() => { void refresh(); }, 15000); return () => { active = false; window.clearInterval(interval); }; }, []);
  const selected = tasks.find(task => task.id === active)!;
  const choose = (id: TaskId) => { setActive(id); setQuery(tasks.find(task => task.id === id)!.prompt); setResult(null); setError(''); };
  async function submit(event: FormEvent) {
    event.preventDefault(); setLoading(true); setError(''); setResult(null);
    try { setResult(await analyze(active, query)); } catch (err) { setError(err instanceof Error ? err.message : 'Something went wrong. Please retry.'); }
    finally { setLoading(false); }
  }
  return <main className="app-shell">
    <aside className="sidebar"><div className="brand"><div className="brand-mark"><ShieldCheck size={22}/></div><div><b>PromptAutomator</b><span>INTELLIGENT AUTOMATION</span></div></div><div className="side-label">WORKSPACES</div><nav>{tasks.map(task => { const Icon = task.icon; return <button key={task.id} className={`nav-item ${active === task.id ? 'active' : ''}`} onClick={() => choose(task.id)}><Icon size={18}/><span>{task.title}</span>{active === task.id && <span className="nav-dot"/>}</button>; })}</nav><div className="sidebar-bottom"><div className="secure-pill"><span className="pulse-dot"/> Secure analysis workspace</div><span className="version">PROMPTAUTOMATOR · v1.0</span></div></aside>
    <section className="main-area"><header className="topbar"><div className="breadcrumb">Workspace <span>/</span> <b>{selected.title}</b></div><div className={`top-status ${apiOnline === false ? 'offline' : ''}`}><span className="status-dot"/> {apiOnline === null ? 'CONNECTING TO API' : apiOnline ? 'API ONLINE' : 'API OFFLINE'}</div></header>
      <div className="content"><div className="hero"><div className="hero-copy"><div className="eyebrow"><Sparkles size={14}/> RESPONSIBLE AUTOMATION ANALYSIS</div><h1>Make automation<br/><span>safer by design.</span></h1><p>Evaluate where AI belongs, understand what can go wrong, and design safeguards before automation reaches the real world.</p></div><div className="hero-visual"><div className="orbit orbit-one"/><div className="orbit orbit-two"/><div className="core-icon"><ShieldCheck size={54}/></div><div className="orbit-tag tag-one"><Activity size={14}/> Risk intelligence</div><div className="orbit-tag tag-two"><CheckCircle2 size={14}/> Human oversight</div></div></div>
        <div className="section-heading"><div><span className="eyebrow">01 / SELECT ANALYSIS</span><h2>Choose your domain</h2></div><span className="step-count">01 <i/> 02</span></div>
        <div className="task-grid">{tasks.map(task => { const Icon = task.icon; return <button key={task.id} className={`task-card ${active === task.id ? 'selected' : ''} ${task.accent}`} onClick={() => choose(task.id)}><div className="task-card-top"><span className="task-icon"><Icon size={20}/></span>{active === task.id ? <CheckCircle2 size={18} className="selected-check"/> : <ArrowRight size={17}/>}</div><span className="task-subtitle">{task.subtitle}</span><h3>{task.title}</h3><p>{task.description}</p></button>; })}</div>
        <div className="section-heading form-heading"><div><span className="eyebrow">02 / DEFINE YOUR QUESTION</span><h2>Configure assessment</h2></div></div>
        <form className="query-panel" onSubmit={submit}><label htmlFor="query">Your analysis prompt</label><textarea id="query" value={query} onChange={e => setQuery(e.target.value)} minLength={10} maxLength={4000} required placeholder="Describe the automation scenario you want to evaluate..."/><div className="query-footer"><span>{query.length}/4000 characters · Keep sensitive personal data out of prompts</span><button type="submit" className="primary-btn" disabled={loading || query.trim().length < 10}>{loading ? <><LoaderCircle className="spin" size={17}/> Analyzing...</> : <>Run assessment <ArrowRight size={17}/></>}</button></div></form>
        {error && <div className="error-banner" role="alert"><TriangleAlert size={18}/><span>{error}</span></div>}
        {loading && <div className="loading-panel"><div className="loader-ring"/><div><b>Evaluating your scenario</b><p>Structuring analysis, validating safeguards and preparing your report.</p></div></div>}
        {result && <ResultView data={result}/>}
        <footer className="footer"><span>Built for responsible AI automation.</span><span><ShieldCheck size={14}/> Human oversight remains essential.</span></footer>
      </div>
    </section>
  </main>;
}
