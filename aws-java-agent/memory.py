
import redis
import json

redis_client = redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True
)

def save_memory(session_id, prompt, response):

    memory_data = {
        "prompt": prompt,
        "response": response
    }

    redis_client.rpush(
        session_id,
        json.dumps(memory_data)
    )

def get_memory(session_id):

    history = redis_client.lrange(session_id, 0, -1)

    return "\n".join(history)
