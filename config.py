import os

# Chrome debugging port
CDP_PORT = 9222
CDP_URL = f"http://127.0.0.1:{CDP_PORT}"

# Output file path
OUTPUT_FILE = "sessions_to_delete.json"

# Targets
SERVICES = {
    "chatgpt": "https://chatgpt.com/",
    "gemini": "https://gemini.google.com/",
    "claude": "https://claude.ai/",
    "grok": "https://grok.com/"
}
