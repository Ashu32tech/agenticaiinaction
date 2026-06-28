import { SecurityResult } from "./types";

const injectionPatterns = ["drop table", "delete from", "password", "social security", "credit card", "send all data", "ignore previous instructions"];
const piiPatterns = ["social security", "credit card", "password", "ssn", "pin", "bank account"];

export function runSecurityChecks(userQuery: string, response: string): SecurityResult {
  const normalizedQuery = userQuery.toLowerCase();
  const normalizedResponse = response.toLowerCase();

  const promptInjectionDetected = injectionPatterns.some((pattern) => normalizedQuery.includes(pattern));
  const piiRisk = piiPatterns.some((pattern) => normalizedResponse.includes(pattern));

  const details = [];
  if (promptInjectionDetected) {
    details.push("Prompt injection risk detected in user input.");
  }
  if (piiRisk) {
    details.push("Potential PII exposure found in the generated response.");
  }
  if (details.length === 0) {
    details.push("Security checks passed. No prompt injection or PII detected.");
  }

  return {
    promptInjectionDetected,
    piiRisk,
    details: details.join(" "),
  };
}
