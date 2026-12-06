import type { AnalysisResponse, TaskId } from '../types/api';

const API_BASE = (import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000').replace(/\/+$/, '');
const REQUEST_TIMEOUT_MS = 120_000;
const HEALTH_TIMEOUT_MS = 4_000;
const TASKS: readonly string[] = ['ecommerce', 'medical', 'quantum'];

export const MIN_QUERY_LENGTH = 10;
export const MAX_QUERY_LENGTH = 4000;

export class ApiError extends Error {
  readonly status?: number;
  readonly requestId?: string;

  constructor(message: string, status?: number, requestId?: string) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.requestId = requestId;
  }
}

export function isAbortError(error: unknown): boolean {
  return error instanceof DOMException && error.name === 'AbortError';
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null;
}

function isAnalysisResponse(value: unknown): value is AnalysisResponse {
  return (
    isRecord(value) &&
    typeof value.task === 'string' &&
    TASKS.includes(value.task) &&
    isRecord(value.result) &&
    typeof value.report_markdown === 'string'
  );
}

async function readJson(response: Response): Promise<unknown> {
  try {
    return await response.json();
  } catch {
    return undefined;
  }
}

function errorFromPayload(payload: unknown, status: number): ApiError {
  const body = isRecord(payload) ? payload : {};
  const detail = typeof body.detail === 'string' ? body.detail : 'The analysis could not be completed.';
  const requestId = typeof body.request_id === 'string' ? body.request_id : undefined;
  return new ApiError(detail, status, requestId);
}

/**
 * Runs an analysis. `signal` lets the caller cancel; a built-in timeout prevents hanging requests.
 */
export async function analyze(task: TaskId, query: string, signal?: AbortSignal): Promise<AnalysisResponse> {
  const controller = new AbortController();
  let timedOut = false;
  const timer = window.setTimeout(() => {
    timedOut = true;
    controller.abort();
  }, REQUEST_TIMEOUT_MS);
  const forwardAbort = () => controller.abort();
  if (signal?.aborted) controller.abort();
  signal?.addEventListener('abort', forwardAbort, { once: true });

  try {
    const response = await fetch(`${API_BASE}/api/v1/analyze/${task}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query }),
      signal: controller.signal,
    });
    const payload = await readJson(response);
    if (!response.ok) throw errorFromPayload(payload, response.status);
    if (!isAnalysisResponse(payload)) throw new ApiError('The server returned an unexpected response.');
    return payload;
  } catch (error) {
    if (error instanceof ApiError) throw error;
    if (isAbortError(error)) {
      if (timedOut) throw new ApiError('The analysis took too long. Please try again.');
      throw error;
    }
    throw new ApiError('Unable to reach the analysis service. Check your connection and try again.');
  } finally {
    window.clearTimeout(timer);
    signal?.removeEventListener('abort', forwardAbort);
  }
}

export async function checkHealth(): Promise<boolean> {
  try {
    const response = await fetch(`${API_BASE}/api/v1/health`, { signal: AbortSignal.timeout(HEALTH_TIMEOUT_MS) });
    return response.ok;
  } catch {
    return false;
  }
}
