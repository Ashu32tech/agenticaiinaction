import { AgentOutput } from "./types";

const pad = (label: string, value: string) => `${label.padEnd(22)} ${value}`;

export function renderDashboard(result: AgentOutput) {
  console.log("\n=== Enterprise Agent Validation Dashboard ===\n");
  console.log(pad("User query:", result.query));
  console.log(pad("Status:", result.status));
  console.log(pad("Confidence score:", `${(result.confidenceScore * 100).toFixed(0)}%`));
  console.log(pad("Tool validation:", result.toolValidation.success ? "PASS" : "FAIL"));
  console.log(pad("Security review:", !result.securityReview.promptInjectionDetected && !result.securityReview.piiRisk ? "PASS" : "FAIL"));

  console.log("\nSelected tools:");
  result.toolValidation.selectedTools.forEach((tool) => console.log(` - ${tool}`));

  console.log("\nSecurity details:");
  console.log(` - ${result.securityReview.details}`);

  console.log("\nLLM response preview:");
  console.log(result.llmResponse.replace(/\n/g, "\n  "));

  console.log("\nTrace summary:");
  result.trace.forEach((step, index) => {
    console.log(` ${index + 1}. ${step.phase} (${step.status})`);
    console.log(`    ${step.details}`);
  });

  console.log("\n=== End of dashboard ===\n");
}
