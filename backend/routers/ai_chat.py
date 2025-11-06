from fastapi import APIRouter, Form, HTTPException
from huggingface_hub import InferenceClient
from core.config import HF_API_KEY, HF_MODEL, SYSTEM_PROMPT

router = APIRouter(prefix="/ai", tags=["AI Chat"])

@router.post("")
async def ai_chat(prompt: str = Form(...)):
    """
    Simple text chat endpoint.
    """
    try:
        client = InferenceClient(api_key=HF_API_KEY)
        completion = client.chat_completion(
            model=HF_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            max_tokens=300,
        )
        response_text = completion.choices[0].message.get("content", "").strip()
        return {"response": response_text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"ai_chat error: {str(e)}")
