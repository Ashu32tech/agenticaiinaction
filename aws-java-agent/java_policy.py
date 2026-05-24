
BLOCKED_LANGUAGES = [
    "python",
    "javascript",
    "typescript",
    "golang",
    "rust",
    "c++",
    "bash"
]

def enforce_java_only(prompt):

    lower_prompt = prompt.lower()

    for language in BLOCKED_LANGUAGES:

        if language in lower_prompt:
            return False

    return True
