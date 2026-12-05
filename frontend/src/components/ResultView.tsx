import { Download, FileJson } from 'lucide-react';
import type { ReactNode } from 'react';
import type { AnalysisResponse } from '../types/api';

function humanize(value: string): string {
  return value.replace(/_/g, ' ').replace(/\b\w/g, (c: string) => c.toUpperCase());
}
function download(name: string, content: string, type: string) {
  const url = URL.createObjectURL(new Blob([content], { type }));
  const anchor = document.createElement('a'); anchor.href = url; anchor.download = name; anchor.click(); URL.revokeObjectURL(url);
}
function renderValue(value: unknown): ReactNode {
  if (Array.isArray(value)) return <div className="result-grid">{value.map((item, index) => <article className="result-item" key={index}>{typeof item === 'object' && item !== null ? Object.entries(item).map(([key, val]) => <p key={key}><strong>{humanize(key)}:</strong> {String(val)}</p>) : String(item)}</article>)}</div>;
  return <p className="result-paragraph">{String(value)}</p>;
}
export function ResultView({ data }: { data: AnalysisResponse }) {
  return <section className="results" aria-live="polite">
    <div className="result-header"><div><span className="eyebrow">ANALYSIS COMPLETE</span><h2>Your assessment</h2></div><div className="export-actions"><button className="secondary-btn" onClick={() => download(`${data.task}-analysis.md`, data.report_markdown, 'text/markdown')}><Download size={16}/> Markdown</button><button className="secondary-btn" onClick={() => download(`${data.task}-analysis.json`, JSON.stringify(data.result, null, 2), 'application/json')}><FileJson size={16}/> JSON</button></div></div>
    {Object.entries(data.result).map(([key, value]) => <section className="result-section" key={key}><h3>{humanize(key)}</h3>{renderValue(value)}</section>)}
    {data.task === 'medical' && <p className="safety-note">Safety note: This report is informational and is not a diagnosis or treatment recommendation. Qualified clinicians retain decision-making responsibility.</p>}
  </section>;
}
