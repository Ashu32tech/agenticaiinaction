# Enterprise Agent Validation Example

This sample project implements a simplified enterprise agent validation workflow based on the provided diagram.

## Overview

- `src/agent.ts` simulates the LangGraph agent workflow.
- `src/validation.ts` contains tool validation logic.
- `src/security.ts` adds a prompt injection / PII safety check.
- `src/judge.ts` computes a mock confidence score.
- `src/index.ts` runs one example query end-to-end.

## Example

The repository includes one example user query and a simulated validation pipeline that returns a pass/fail result and a confidence score.

## Run

1. Install dependencies:
   ```bash
   npm install
   ```
2. Create a `.env` file from `.env.example` and add your OpenAI key:
   ```bash
   cp .env.example .env
   ```
3. Run with the default example query in development mode:
   ```bash
   npm run dev
   ```
4. Run a custom query in development mode:
   ```bash
   npm run dev -- "Validate the enterprise observability and compliance pipeline for a customer data request."
   ```
5. Export the report to JSON:
   ```bash
   npm run dev -- "Audit the enterprise agent workflow for compliance." --export report.json
   ```
6. Start the web dashboard locally:
   ```bash
   npm run serve
   ```
   Then open `http://localhost:3000` in your browser.
7. Build and run the project for production:
   ```bash
   npm run start -- "Run an enterprise agent validation workflow for the latest security policy."
   ```

> If `OPENAI_API_KEY` is not configured, the project falls back to the existing mocked response flow.
