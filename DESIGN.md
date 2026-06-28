# Enterprise Agent Validation — Design Document

## Overview

This document describes the design for the Enterprise Agent Validation example project in this repository. The goal is to simulate and (optionally) integrate a LangGraph-like agent workflow with: tool validation, LLM generation, a security/guardrails layer, LLM-as-a-judge (two independent judge models), observability/tracing, CLI and web dashboard interfaces, and JSON reporting for audits.

## High-level Architecture

- CLI (src/index.ts): runs the pipeline for a single query, renders a console dashboard, and can export a JSON `report.json`.
- Agent workflow (src/agent.ts): orchestrates tool selection, prompt construction, LLM generation, security review, scoring, and trace capture.
- Tool validation (src/validation.ts): chooses which agent/runtime tools to enable for a given query and records rationale.
- Security layer (src/security.ts): runs prompt injection + PII heuristics and returns a security result.
- LLM integration (src/llm.ts): provides a thin wrapper to call the OpenAI Responses API with optional model override. Falls back to a mock response if `OPENAI_API_KEY` is missing.
- LLM-as-a-judge (src/judge.ts): queries two judge LLMs (configurable by `JUDGE_MODEL_A` and `JUDGE_MODEL_B`) and aggregates numeric confidence scores with a heuristic baseline.
- Observability & reporting (src/report.ts + src/dashboard.ts): render summaries, traces, and export structured JSON audit reports.
- Web UI (src/server.ts): minimal express-based UI for running the pipeline from a browser.

## Component Responsibilities & File Map

- `src/index.ts` — CLI entrypoint, argument parsing, report export.
- `src/agent.ts` — pipeline orchestration, trace construction (`TraceStep[]`).
- `src/validation.ts` — selects tools and describes selected controls.
- `src/security.ts` — prompt injection & PII risk heuristics.
- `src/llm.ts` — `callLLM(prompt, modelOverride?)` wrapper; lazily creates OpenAI client.
- `src/judge.ts` — `scoreResult(...)` async function that returns final confidence (0-1), combining a heuristic and two LLM judges.
- `src/report.ts` — creates JSON export with `generatedAt`, `query`, `status`, `confidenceScore`, `toolValidation`, `securityReview`, `trace`, and `llmResponse`.
- `src/dashboard.ts` — console dashboard renderer.
- `src/server.ts` — minimal web dashboard and `/api/run` endpoint.

## Data Models

- `AgentOutput` (in `src/types.ts`):
  - `query`: string
  - `toolValidation`: { selectedTools[], success, details }
  - `llmResponse`: string
  - `securityReview`: { promptInjectionDetected, piiRisk, details }
  - `confidenceScore`: number (0-1)
  - `status`: "PASS" | "FAIL"
  - `trace`: TraceStep[]

- `TraceStep`:
  - `phase`: string (e.g., "Tool selection")
  - `status`: "PASS" | "FAIL" | "INFO"
  - `details`: string

- JSON report format:`{ generatedAt, query, status, confidenceScore, toolValidation, securityReview, trace, llmResponse }`

## LLM Integration

- The system supports calling a real model via `src/llm.ts`.
- `callLLM(prompt, modelOverride?)` will:
  - require `OPENAI_API_KEY` in `.env`
  - use `modelOverride` if provided, else `JUDGE_MODEL_*` or `OPENAI_MODEL` env var, else default `gpt-4.1-mini`.
- Fallback: if `OPENAI_API_KEY` is absent, `src/agent.ts` and other components use a deterministic mocked response so the repo remains runnable offline.

## Two-LLM Judge Design

- Purpose: provide redundancy and cross-checking for automated judgment.
- Configuration:
  - `JUDGE_MODEL_A` and `JUDGE_MODEL_B` — optional env vars. If unspecified, both use `OPENAI_MODEL`.
- Process:
  1. Build a concise judge prompt containing `toolValidation.details` and `securityReview.details` and the instruction: return a single numeric value between 0 and 1.
  2. Call `callLLM` in parallel for both judge models.
  3. Parse numeric outputs (supports decimals like `0.87`, `87%`, or `0.87` embedded in text).
  4. If neither judge returns a parseable score, fall back to a deterministic heuristic score computed from tooling & security.
  5. Combine heuristic and judge average: final = clamp((heuristic + avgLLMScores) / 2, 0, 1).
- Rationale: averaging reduces single-model bias, allowing a hybrid of deterministic checks + LLM opinion.

## Environment Variables

- `OPENAI_API_KEY` — required to call real models.
- `OPENAI_MODEL` — default model name used by `callLLM`.
- `JUDGE_MODEL_A` — model for judge #1 (optional).
- `JUDGE_MODEL_B` — model for judge #2 (optional).

**Security notice:** Never commit `.env` or production API keys. Use CI/CD secrets or vaults for production deployments.

## Trace & Observability

- Each major pipeline phase pushes a `TraceStep` to `trace[]`:
  - Tool selection
  - Prompt construction
  - LLM generation (first line preview)
  - Security review
  - Confidence scoring
- `src/report.ts` exports the `trace` array for auditability.
- Recommended metrics to collect in production:
  - request latency (ms)
  - success rate / pass rate
  - average confidence score
  - tool success counts
  - cost per request (tokens)

## CLI & Web UX

- CLI (`src/index.ts`):
  - default example query when no args provided
  - `--export <path>` or `-o <path>` to write JSON report
  - exit code 0 on PASS, 1 on FAIL
- Web UI (`src/server.ts`):
  - simple page to paste a query and run validation via `/api/run`
  - returns full `AgentOutput` JSON for front-end rendering

## Deployment Considerations

- Production should run under a service account with secrets managed by the environment (do not embed keys).
- Add rate limiting and retry policies around the model calls and any external tool calls.
- For the judge models, prefer using smaller/cheaper models for one judge to control cost and a stronger model for the second judge (configurable via `JUDGE_MODEL_A/B`).

## Testing Strategy

- Unit tests for parsing logic in `src/judge.ts` (numeric parsing edge cases: percentages, noisy text, missing scores).
- Integration test (mocked OpenAI) to verify parallel judge calls and aggregation.
- Golden-file tests: run a set of sample queries and snapshot `report.json` outputs.

## Extension Points / Future Work

- Replace the `callLLM` wrapper with a pluggable provider interface (OpenAI, Anthropic, local LLMs).
- Add a LangGraph runtime or real tool adapters for observability and retries.
- Replace heuristics with a small rule engine for tool validation and security policy enforcement.
- Add a proper web front-end with charts for the KPI dashboard and historical trends.
- Add RBAC and audit logging for human review flows when `status === "FAIL"`.

## Operational SOP (short)

1. Add `OPENAI_API_KEY` to environment or CI secrets.
2. Configure `JUDGE_MODEL_A` and `JUDGE_MODEL_B` if desired.
3. Run sample:

```bash
npm install
npm run dev -- "Audit the enterprise agent workflow for compliance." --export report.json
```

4. Review `report.json` and/or open `http://localhost:3000` (run `npm run serve`).

## Appendix: Example Judge Prompt

```
You are an impartial judge. Given the following tool validation and security review, return a single numeric confidence score between 0 and 1 (only the number) representing how confident the pipeline is to pass production.

Tool validation details: <toolValidation.details>
Security review details: <securityReview.details>

Respond with a single numeric value like 0.87.
```

---

Document created: DESIGN.md

If you'd like, I can also:
- Generate unit tests for the judge numeric parsing and a CI workflow.
- Create a `docs/operations.md` with runbooks for failures and escalations.

## Architecture diagram

![Enterprise Agent Validation Architecture](docs/architecture.svg)

The diagram above (`docs/architecture.svg`) shows the end-to-end pipeline: user query → LangGraph agent workflow → tool validation, LLM generation, security layer → LLM-as-a-judge → confidence scoring → pass/fail outcomes → observability and deployment.
