
import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import App from '../App';

describe('PromptAutomator application shell', () => {
  it('renders the product heading and all three analysis workspaces', () => {
    render(<App />);

    expect(screen.getByText(/Make automation/i)).toBeInTheDocument();

    expect(screen.getAllByRole('button', { name: /CommerceGuard/i })).toHaveLength(2);
    expect(screen.getAllByRole('button', { name: /MedGuard/i })).toHaveLength(2);
    expect(screen.getAllByRole('button', { name: /QuantumLens/i })).toHaveLength(2);
  });

  it('starts with the e-commerce prompt selected', () => {
    render(<App />);

    const prompt = screen.getByLabelText(/Your analysis prompt/i);

    expect(prompt).toHaveValue(
      'Is it possible to automate medium-criticality e-commerce tasks using AI? What are the risks and how can they be mitigated?'
    );
  });
});

