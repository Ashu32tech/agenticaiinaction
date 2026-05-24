from langfuse import Langfuse

langfuse = Langfuse(
    public_key="pk-vvvvvvvvvvvvvvvvvvvvvvvvvv",
    secret_key="sk-vvvvvvvvvvvvvvvvvvvvvvvvvv",
    host="https://us.cloud.langfuse.com"
)

def trace_request(agent_name, user_id=None, metadata=None):

    return langfuse.trace(
        name=agent_name,
        user_id=user_id,
        metadata=metadata or {}
    )

def flush_traces():

    langfuse.flush()