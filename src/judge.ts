import { SecurityResult, ToolValidationResult } from "./types";
import { callLLM } from "./llm";

function parseScore(text: string | null | undefined): number | null {
  if (!text) return null;
  // Try to find a 0-1 decimal like 0.85 or percentage like 85%
  const floatMatch = text.match(/([01](?:\.\d+)?)/);
  if (floatMatch) {
    const n = Number(floatMatch[1]);
    if (!Number.isNaN(n) && n >= 0 && n <= 1) return n;
    // If it parsed as 85 (percentage without %), convert
    if (!Number.isNaN(n) && n > 1 && n <= 100) return n / 100;
  }
  const pctMatch = text.match(/(\d{1,3})\s*%/);
  if (pctMatch) {
    const n = Number(pctMatch[1]);
    if (!Number.isNaN(n)) return Math.min(1, Math.max(0, n / 100));
  }
  return null;
}

export async function scoreResult(toolValidation: ToolValidationResult, securityReview: SecurityResult): Promise<number> {
  // Base heuristic score
  let base = 0.5;
  if (toolValidation.success) base += 0.2;
  if (!securityReview.promptInjectionDetected) base += 0.15;
  if (!securityReview.piiRisk) base += 0.15;
  base = Math.min(1, base);

  // If OpenAI key is not provided, return the heuristic score
  if (!process.env.OPENAI_API_KEY) return base;

  const modelA = process.env.JUDGE_MODEL_A ?? process.env.OPENAI_MODEL;
  const modelB = process.env.JUDGE_MODEL_B ?? process.env.OPENAI_MODEL;

  const promptForJudge = `You are an impartial judge. Given the following tool validation and security review, return a single numeric confidence score between 0 and 1 (only the number) representing how confident the pipeline is to pass production.\n\nTool validation details: ${toolValidation.details}\nSecurity review details: ${securityReview.details}\n\nRespond with a single numeric value like 0.87.`;

  try {
    const [respA, respB] = await Promise.all([
      callLLM(promptForJudge, modelA),
      callLLM(promptForJudge, modelB),
    ]);

    const scoreA = parseScore(respA);
    const scoreB = parseScore(respB);

    const llmScores: number[] = [];
    if (scoreA !== null) llmScores.push(scoreA);
    if (scoreB !== null) llmScores.push(scoreB);

    if (llmScores.length === 0) return base;

    const llmAvg = llmScores.reduce((s, v) => s + v, 0) / llmScores.length;

    // Combine heuristic base and LLM judgment (average)
    const final = Math.min(1, Math.max(0, (base + llmAvg) / 2));
    return final;
  } catch (err) {
    return base;
  }
}
