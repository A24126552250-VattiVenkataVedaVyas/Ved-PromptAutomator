import { Download, FileJson } from 'lucide-react';
import type { ReactNode } from 'react';
import type { AnalysisResponse } from '../types/api';

function humanize(value: string): string {
  return value.replace(/_/g, ' ').replace(/\b\w/g, (char: string) => char.toUpperCase());
}

function formatValue(value: unknown): string {
  if (typeof value === 'string') return value;
  if (typeof value === 'object' && value !== null) return JSON.stringify(value);
  return String(value);
}

function download(name: string, content: string, type: string): void {
  const url = URL.createObjectURL(new Blob([content], { type }));
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = name;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 0);
}

function renderValue(value: unknown): ReactNode {
  if (Array.isArray(value)) {
    return (
      <div className="result-grid">
        {value.map((item, index) => (
          <article className="result-item" key={index}>
            {typeof item === 'object' && item !== null
              ? Object.entries(item).map(([key, val]) => (
                  <p key={key}><strong>{humanize(key)}:</strong> {formatValue(val)}</p>
                ))
              : formatValue(item)}
          </article>
        ))}
      </div>
    );
  }
  return <p className="result-paragraph">{formatValue(value)}</p>;
}

export function ResultView({ data }: { data: AnalysisResponse }) {
  return (
    <section className="results" aria-live="polite">
      <div className="result-header">
        <div>
          <span className="eyebrow">ANALYSIS COMPLETE</span>
          <h2>Your assessment</h2>
        </div>
        <div className="export-actions">
          <button className="secondary-btn" onClick={() => download(`${data.task}-analysis.md`, data.report_markdown, 'text/markdown')}>
            <Download size={16} /> Markdown
          </button>
          <button className="secondary-btn" onClick={() => download(`${data.task}-analysis.json`, JSON.stringify(data.result, null, 2), 'application/json')}>
            <FileJson size={16} /> JSON
          </button>
        </div>
      </div>
      {Object.entries(data.result).map(([key, value]) => (
        <section className="result-section" key={key}>
          <h3>{humanize(key)}</h3>
          {renderValue(value)}
        </section>
      ))}
      {data.task === 'medical' && (
        <p className="safety-note">
          Safety note: This report is informational and is not a diagnosis or treatment recommendation. Qualified clinicians retain decision-making responsibility.
        </p>
      )}
    </section>
  );
}
