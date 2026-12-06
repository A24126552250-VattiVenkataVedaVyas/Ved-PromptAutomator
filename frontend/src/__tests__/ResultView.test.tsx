import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { ResultView } from '../components/ResultView';
import type { AnalysisResponse } from '../types/api';

const base: AnalysisResponse = {
  task: 'ecommerce',
  result: {
    feasibility_analysis: 'Bounded automation is feasible.',
    risks: [{ title: 'Pricing errors', likelihood: 'Medium' }],
  },
  report_markdown: '# Report',
};

describe('ResultView', () => {
  it('renders each result section and export actions', () => {
    render(<ResultView data={base} />);

    expect(screen.getByRole('heading', { name: /Your assessment/i })).toBeInTheDocument();
    expect(screen.getByText('Bounded automation is feasible.')).toBeInTheDocument();
    expect(screen.getByText('Pricing errors')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Markdown/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /JSON/i })).toBeInTheDocument();
  });

  it('shows the clinical safety note only for medical reports', () => {
    const { rerender } = render(<ResultView data={base} />);
    expect(screen.queryByText(/Safety note/i)).not.toBeInTheDocument();

    rerender(<ResultView data={{ ...base, task: 'medical' }} />);
    expect(screen.getByText(/Safety note/i)).toBeInTheDocument();
  });
});
