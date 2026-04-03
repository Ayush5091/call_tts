import httpx
import os

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

async def generate_response(query_text: str) -> str:
    """
    Real LLM service using Groq (Llama-3.1 Kannada prompt)
    """
    print(f"LLM processing query: {query_text}")
    url = "https://api.groq.com/openai/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "llama-3.1-8b-instant",
        "messages": [
            {
                "role": "system", 
                "content": "You are a helpful agricultural assistant for farmers in Karnataka. Reply ONLY in Kannada. Keep answers very short and simple (1-2 sentences max)."
            },
            {
                "role": "user", 
                "content": query_text
            }
        ]
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, headers=headers, json=data, timeout=30.0)
            if response.status_code == 200:
                answer = response.json()["choices"][0]["message"]["content"]
                print(f"Groq LLM Answer: {answer}")
                return answer
            else:
                print(f"LLM Failed: {response.status_code} - {response.text}")
                return "ಕ್ಷಮಿಸಿ, ದಯವಿಟ್ಟು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ."
        except Exception as e:
            print(f"LLM Request Error: {e}")
            return "ಕ್ಷಮಿಸಿ, ದಯವಿಟ್ಟು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ."