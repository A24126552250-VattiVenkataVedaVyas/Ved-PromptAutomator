# Architecture decisions

1. The browser never calls Gemini directly; provider credentials remain in the backend.
2. Each challenge task has a dedicated prompt, Pydantic response contract and LCEL chain.
3. Shared validation, exception handling and report formatting are centralized.
4. The model must return structured data; invalid structure is not silently converted into a successful result.
5. The optional fallback is activated only when configured with a different model identifier.
6. Tests use mock LangChain runnables for deterministic offline verification; live provider tests are separate.
7. Medical workflows are framed as decision support and administrative assistance, with clinician accountability.
