import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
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

    expect(screen.getByLabelText(/Your analysis prompt/i)).toHaveValue(
      'Is it possible to automate medium-criticality e-commerce tasks using AI? What are the risks and how can they be mitigated?',
    );
  });

  it('disables submission when the prompt is too short', async () => {
    render(<App />);

    const prompt = screen.getByLabelText(/Your analysis prompt/i);
    await userEvent.clear(prompt);
    await userEvent.type(prompt, 'short');

    expect(screen.getByRole('button', { name: /Run assessment/i })).toBeDisabled();
  });

  it('switches the prompt when another workspace is chosen', async () => {
    render(<App />);

    await userEvent.click(screen.getAllByRole('button', { name: /MedGuard/i })[0]);

    const prompt = screen.getByLabelText(/Your analysis prompt/i) as HTMLTextAreaElement;
    expect(prompt.value).toContain('medical domain');
  });
});
