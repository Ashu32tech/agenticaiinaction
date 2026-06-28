import { ToolValidationResult } from "./types";

const availableTools = [
  "LangGraph Execution",
  "Trace & Observability",
  "Retry & Fallback",
  "State Consistency",
];

export function validateToolSelection(userQuery: string): ToolValidationResult {
  const lowercaseQuery = userQuery.toLowerCase();
  const selectedTools = ["LangGraph Execution"];

  if (lowercaseQuery.includes("trace") || lowercaseQuery.includes("monitor") || lowercaseQuery.includes("observe")) {
    selectedTools.push("Trace & Observability");
  }
  if (lowercaseQuery.includes("retry") || lowercaseQuery.includes("fallback") || lowercaseQuery.includes("error")) {
    selectedTools.push("Retry & Fallback");
  }
  if (lowercaseQuery.includes("data") || lowercaseQuery.includes("state") || lowercaseQuery.includes("consistency") || lowercaseQuery.includes("compliance")) {
    selectedTools.push("State Consistency");
  }

  const success = selectedTools.length > 1;
  const details = success
    ? `Selected ${selectedTools.length} tools for validation: ${selectedTools.join(", ")}`
    : "Fallback to LangGraph execution only; no additional observability or consistency controls were detected.";

  return {
    selectedTools,
    success,
    details,
  };
}
