export interface AgentInput {
  userQuery: string;
}

export interface TraceStep {
  phase: string;
  status: "PASS" | "FAIL" | "INFO";
  details: string;
}

export interface AgentOutput {
  query: string;
  toolValidation: ToolValidationResult;
  llmResponse: string;
  securityReview: SecurityResult;
  confidenceScore: number;
  status: "PASS" | "FAIL";
  trace: TraceStep[];
}

export interface ToolValidationResult {
  selectedTools: string[];
  success: boolean;
  details: string;
}

export interface SecurityResult {
  promptInjectionDetected: boolean;
  piiRisk: boolean;
  details: string;
}
