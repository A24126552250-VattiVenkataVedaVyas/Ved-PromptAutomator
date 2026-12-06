import { afterEach, describe, expect, it, vi } from 'vitest';
import { analyze, ApiError } from '../services/api';

const validPayload = { task: 'ecommerce', result: { final_conclusion: 'ok' }, report_markdown: '# Report' };

function stubFetch(body: unknown, init: { ok?: boolean; status?: number } = {}) {
  const fetchMock = vi.fn().mockResolvedValue({
    ok: init.ok ?? true,
    status: init.status ?? 200,
    json: async () => body,
  });
  vi.stubGlobal('fetch', fetchMock);
  return fetchMock;
}

afterEach(() => {
  vi.unstubAllGlobals();
});

describe('analyze', () => {
  it('returns the parsed analysis on success', async () => {
    const fetchMock = stubFetch(validPayload);

    const result = await analyze('ecommerce', 'Explain safe automation in retail.');

    expect(result.report_markdown).toBe('# Report');
    expect(fetchMock).toHaveBeenCalledOnce();
  });

  it('surfaces the server error detail and request id', async () => {
    stubFetch({ detail: 'Too many requests.', request_id: 'abc12345-def' }, { ok: false, status: 429 });

    const error = await analyze('medical', 'Explain safe automation.').catch((err: unknown) => err);

    expect(error).toBeInstanceOf(ApiError);
    expect((error as ApiError).message).toBe('Too many requests.');
    expect((error as ApiError).status).toBe(429);
    expect((error as ApiError).requestId).toBe('abc12345-def');
  });

  it('reports network failures with a friendly message', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('Failed to fetch')));

    await expect(analyze('quantum', 'Compare AI and quantum.')).rejects.toThrow(/Unable to reach/);
  });

  it('rejects malformed success payloads', async () => {
    stubFetch({ unexpected: true });

    const attempt = analyze('ecommerce', 'Explain safe automation in retail.');

    await expect(attempt).rejects.toBeInstanceOf(ApiError);
  });
});
