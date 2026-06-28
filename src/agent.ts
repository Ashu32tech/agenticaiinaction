import { AgentOutput } from "./types";
import { validateToolSelection } from "./validation";
import { runSecurityChecks } from "./security";
import { scoreResult } from "./judge";
import { callLLM } from "./llm";

const buildPrompt = (query: string) => {
  return `Enterprise agent pipeline request:\n- User query: ${query}\n- Ensure compliance, security, and tool observability are enforced.`;
};

const generateLLMResponse = async (prompt: string) => {
  if (process.env.OPENAI_API_KEY) {
    return await callLLM(prompt);
  }

  return `Enterprise assistant response for prompt:\n${prompt}\n\nSummary: Apply enterprise validation controls, guardrails, and observability before confirming a secure recommendation.\nRecommendation: Use the selected tools to monitor execution, enforce policies, and keep the workflow within compliance bounds.`;
};

export async function runAgentWorkflow(userQuery: string): Promise<AgentOutput> {
  const trace = [] as AgentOutput["trace"];
  const toolValidation = validateToolSelection(userQuery);
  trace.push({
    phase: "Tool selection",
    status: toolValidation.success ? "PASS" : "FAIL",
    details: toolValidation.details,
  });

  const prompt = buildPrompt(userQuery);
  trace.push({
    phase: "Prompt construction",
    status: "INFO",
    details: prompt,
  });

  const llmResponse = await generateLLMResponse(prompt);
  trace.push({
    phase: "LLM generation",
    status: "INFO",
    details: llmResponse.split("\n")[0],
  });

  const securityReview = runSecurityChecks(userQuery, llmResponse);
  trace.push({
    phase: "Security review",
    status: !securityReview.promptInjectionDetected && !securityReview.piiRisk ? "PASS" : "FAIL",
    details: securityReview.details,
  });

  const confidenceScore = await scoreResult(toolValidation, securityReview);
  const status = confidenceScore >= 0.9 && toolValidation.success && !securityReview.promptInjectionDetected && !securityReview.piiRisk
    ? "PASS"
    : "FAIL";

  trace.push({
    phase: "Confidence scoring",
    status: status === "PASS" ? "PASS" : "FAIL",
    details: `Confidence score ${confidenceScore.toFixed(2)}`,
  });

  return {
    query: userQuery,
    toolValidation,
    llmResponse,
    securityReview,
    confidenceScore,
    status,
    trace,
  };
}
