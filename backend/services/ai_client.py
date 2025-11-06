from huggingface_hub import InferenceClient
from core.config import HF_API_KEY, HF_MODEL, SYSTEM_PROMPT

client = InferenceClient(api_key=HF_API_KEY)

def generate_ai_response(prompt: str):
    completion = client.chat_completion(
        model=HF_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        max_tokens=250,
    )
    return completion.choices[0].message["content"].strip()
