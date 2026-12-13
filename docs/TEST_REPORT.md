# Test execution report

## Executed checks

- Backend: **125 passed**, with no failures, using pytest and temporary SQLite databases. See `backend-test-run.txt` and `backend-test-results.xml` for captured output. The suite includes schema, graph, API, resource, authentication, cache, tracking and simulated provider tests.
- Real HTTP: Uvicorn process started on loopback. Tested static file delivery, registration, roadmap creation, cache reuse, prerequisite locking, completion, activity persistence, 100% roadmap completion and logout. See `http-test-run.txt`.
- JavaScript syntax: `node --check` for shared UI, offline graph and layout modules.

## Not verified

- Live external GPT responses, live AI generation quality and real-world semantic accuracy (API key and outbound access unavailable).
- LangGraph runtime and React Flow/Vite npm build (registry access blocked). The source and dependency manifests are included for local execution.
- Browser rendering: the Chromium policy in the execution environment blocked navigation to localhost with `ERR_BLOCKED_BY_ADMINISTRATOR`. See `browser-test-run.txt`; the browser test script remains included for rerunning on a normal machine.
- PostgreSQL integration, Railway/Vercel deployment, actual latency under load, resource URL availability, accessibility audit and human evaluation.

## Interpretation

The test count is an executed suite of 125 deterministic/backend cases, including mocked responses from the LLM provider. It is not a claim that the separately prepared 125 manual scenarios have all been run or that a live model produces correct prerequisites. The actual demonstration flow uses a curated dataset to permit reproducible tests without a paid key. Complete the deployment acceptance checklist and capture your own application screenshots for the project report after running the app locally or online.
