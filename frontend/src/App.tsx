import { lazy, Suspense, useEffect, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { Activity, ArrowRight, CheckCircle2, LoaderCircle, ShieldCheck, Sparkles, TriangleAlert } from 'lucide-react';
import { analyze, ApiError, isAbortError, MAX_QUERY_LENGTH, MIN_QUERY_LENGTH } from './services/api';
import { useApiHealth } from './hooks/useApiHealth';
import { findTask, TASKS } from './data/tasks';
import type { AnalysisResponse, TaskId } from './types/api';
import './styles.css';

// The results view is only needed after the first analysis, so it is loaded on demand.
const ResultView = lazy(() => import('./components/ResultView').then(module => ({ default: module.ResultView })));

const GENERIC_ERROR = 'Something went wrong. Please retry.';

function describeError(error: unknown): string {
  if (error instanceof ApiError) {
    return error.requestId ? `${error.message} (reference: ${error.requestId.slice(0, 8)})` : error.message;
  }
  return GENERIC_ERROR;
}

export default function App() {
  const [activeId, setActiveId] = useState<TaskId>('ecommerce');
  const [query, setQuery] = useState(TASKS[0].prompt);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState<AnalysisResponse | null>(null);
  const apiOnline = useApiHealth();
  const requestRef = useRef<AbortController | null>(null);

  const selected = findTask(activeId);
  const canSubmit = !loading && query.trim().length >= MIN_QUERY_LENGTH;

  useEffect(() => () => requestRef.current?.abort(), []);

  function cancelPendingRequest() {
    requestRef.current?.abort();
    requestRef.current = null;
  }

  function choose(id: TaskId) {
    cancelPendingRequest();
    setActiveId(id);
    setQuery(findTask(id).prompt);
    setResult(null);
    setError('');
    setLoading(false);
  }

  async function submit(event: FormEvent) {
    event.preventDefault();
    cancelPendingRequest();
    const controller = new AbortController();
    requestRef.current = controller;
    setLoading(true);
    setError('');
    setResult(null);
    try {
      const data = await analyze(activeId, query.trim(), controller.signal);
      if (requestRef.current === controller) setResult(data);
    } catch (err) {
      if (isAbortError(err)) return;
      if (requestRef.current === controller) setError(describeError(err));
    } finally {
      if (requestRef.current === controller) {
        requestRef.current = null;
        setLoading(false);
      }
    }
  }

  const statusLabel = apiOnline === null ? 'CONNECTING TO API' : apiOnline ? 'API ONLINE' : 'API OFFLINE';

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark"><ShieldCheck size={22} /></div>
          <div><b>PromptAutomator</b><span>INTELLIGENT AUTOMATION</span></div>
        </div>
        <div className="side-label">WORKSPACES</div>
        <nav>
          {TASKS.map(task => {
            const Icon = task.icon;
            const isActive = activeId === task.id;
            return (
              <button key={task.id} className={`nav-item ${isActive ? 'active' : ''}`} onClick={() => choose(task.id)}>
                <Icon size={18} />
                <span>{task.title}</span>
                {isActive && <span className="nav-dot" />}
              </button>
            );
          })}
        </nav>
        <div className="sidebar-bottom">
          <div className="secure-pill"><span className="pulse-dot" /> Secure analysis workspace</div>
          <span className="version">PROMPTAUTOMATOR · v1.0</span>
        </div>
      </aside>

      <section className="main-area">
        <header className="topbar">
          <div className="breadcrumb">Workspace <span>/</span> <b>{selected.title}</b></div>
          <div className={`top-status ${apiOnline === false ? 'offline' : ''}`}><span className="status-dot" /> {statusLabel}</div>
        </header>

        <div className="content">
          <div className="hero">
            <div className="hero-copy">
              <div className="eyebrow"><Sparkles size={14} /> RESPONSIBLE AUTOMATION ANALYSIS</div>
              <h1>Make automation<br /><span>safer by design.</span></h1>
              <p>Evaluate where AI belongs, understand what can go wrong, and design safeguards before automation reaches the real world.</p>
            </div>
            <div className="hero-visual" aria-hidden="true">
              <div className="orbit orbit-one" />
              <div className="orbit orbit-two" />
              <div className="core-icon"><ShieldCheck size={54} /></div>
              <div className="orbit-tag tag-one"><Activity size={14} /> Risk intelligence</div>
              <div className="orbit-tag tag-two"><CheckCircle2 size={14} /> Human oversight</div>
            </div>
          </div>

          <div className="section-heading">
            <div><span className="eyebrow">01 / SELECT ANALYSIS</span><h2>Choose your domain</h2></div>
            <span className="step-count">01 <i /> 02</span>
          </div>
          <div className="task-grid">
            {TASKS.map(task => {
              const Icon = task.icon;
              const isActive = activeId === task.id;
              return (
                <button key={task.id} className={`task-card ${isActive ? 'selected' : ''} ${task.accent}`} onClick={() => choose(task.id)}>
                  <div className="task-card-top">
                    <span className="task-icon"><Icon size={20} /></span>
                    {isActive ? <CheckCircle2 size={18} className="selected-check" /> : <ArrowRight size={17} />}
                  </div>
                  <span className="task-subtitle">{task.subtitle}</span>
                  <h3>{task.title}</h3>
                  <p>{task.description}</p>
                </button>
              );
            })}
          </div>

          <div className="section-heading form-heading">
            <div><span className="eyebrow">02 / DEFINE YOUR QUESTION</span><h2>Configure assessment</h2></div>
          </div>
          <form className="query-panel" onSubmit={submit}>
            <label htmlFor="query">Your analysis prompt</label>
            <textarea
              id="query"
              value={query}
              onChange={event => setQuery(event.target.value)}
              minLength={MIN_QUERY_LENGTH}
              maxLength={MAX_QUERY_LENGTH}
              required
              placeholder="Describe the automation scenario you want to evaluate..."
            />
            <div className="query-footer">
              <span>{query.length}/{MAX_QUERY_LENGTH} characters · Keep sensitive personal data out of prompts</span>
              <button type="submit" className="primary-btn" disabled={!canSubmit}>
                {loading ? <><LoaderCircle className="spin" size={17} /> Analyzing...</> : <>Run assessment <ArrowRight size={17} /></>}
              </button>
            </div>
          </form>

          {error && <div className="error-banner" role="alert"><TriangleAlert size={18} /><span>{error}</span></div>}
          {loading && (
            <div className="loading-panel" role="status">
              <div className="loader-ring" />
              <div><b>Evaluating your scenario</b><p>Structuring analysis, validating safeguards and preparing your report.</p></div>
            </div>
          )}
          {result && (
            <Suspense fallback={null}>
              <ResultView data={result} />
            </Suspense>
          )}

          <footer className="footer">
            <span>Built for responsible AI automation.</span>
            <span><ShieldCheck size={14} /> Human oversight remains essential.</span>
          </footer>
        </div>
      </section>
    </main>
  );
}
