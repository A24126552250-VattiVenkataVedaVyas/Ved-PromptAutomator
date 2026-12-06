# Architecture decisions

1. The browser never calls Gemini directly; provider credentials stay in the backend (`SecretStr`, never logged).
2. Each challenge task has a dedicated prompt, Pydantic response contract and LCEL chain
   (`ChatPromptTemplate | model.with_structured_output(schema)`), served by one parametrised endpoint.
3. Shared validation, exception handling and report formatting are centralized.
4. The model must return structured data. Malformed output is retried once, then surfaced as a typed error
   instead of being silently converted into a success.
5. Resilience: transient provider errors are retried with jittered backoff, an optional distinct fallback model is
   used if the primary fails, and an overall time budget returns a 504 instead of hanging.
6. Performance: chains are built once and reused, requests run asynchronously, identical analyses are served from a
   TTL cache keyed by a hash of the query, and responses are gzip-compressed.
7. Abuse protection: per-client sliding-window rate limiting, request-size limits, strict security headers and
   exact-origin CORS (wildcards are rejected in production).
8. Every error response has the shape `{"detail", "request_id"}`; validation errors never echo the submitted input.
9. Tests use mock LangChain runnables for deterministic offline verification; live provider tests are separate.
10. Medical workflows are framed as decision support and administrative assistance, with clinician accountability.
