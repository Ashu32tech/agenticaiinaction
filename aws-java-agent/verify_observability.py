import time
from langfuse import Langfuse

# ==========================================
# LANGFUSE CLIENT
# ==========================================

langfuse = Langfuse(
    public_key="pk-nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn",
    secret_key="sk-bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
    host="https://us.cloud.langfuse.com"
)

print("\n===================================")
print("LANGFUSE OBSERVABILITY VERIFICATION")
print("Project : java-agentcore-rag")
print("===================================\n")

try:

    # ==========================================
    # CREATE TRACE
    # ==========================================

    trace = langfuse.trace(
        name="java-agentcore-rag-verification"
    )

    print("Trace Created Successfully")

    # ==========================================
    # GENERATION
    # ==========================================

    generation = trace.generation(
        name="llm-generation",
        model="claude-3-sonnet",
        input="Generate Spring Boot REST API"
    )

    print("Generation Started")

    time.sleep(2)

    generation.end(
        output="""
        Spring Boot REST API Generated Successfully
        Controller Created
        Service Created
        Repository Created
        """
    )

    print("Generation Completed")

    # ==========================================
    # FLUSH EVENTS
    # ==========================================

    print("\nSending traces to Langfuse...")

    langfuse.flush()

    print("\nSUCCESS : Observability working")

except Exception as e:

    print("\nAPPLICATION ERROR OCCURRED")
    print(str(e))