import type { AnalysisResponse, TaskId } from '../types/api';
const API_BASE = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000';
export async function analyze(task: TaskId, query: string): Promise<AnalysisResponse> {
  const response = await fetch(`${API_BASE}/api/v1/analyze/${task}`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ query }),
  });
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = typeof payload.detail === 'string' ? payload.detail : 'The analysis could not be completed.';
    throw new Error(detail);
  }
  return payload as AnalysisResponse;
}

export async function checkHealth(): Promise<boolean> {
  try {
    const response = await fetch(`${API_BASE}/api/v1/health`, { signal: AbortSignal.timeout(4000) });
    return response.ok;
  } catch {
    return false;
  }
}
