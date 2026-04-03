import httpx
import os
import base64

SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")

async def get_audio_bytes_from_sarvam(text: str) -> bytes:
    """
    Real TTS service using Sarvam AI
    Fetches the audio bytes and returns them directly (stateless for Vercel)
    """
    print(f"TTS generating audio for text: {text}")
    url = "https://api.sarvam.ai/text-to-speech"
    
    payload = {
        "inputs": [text],
        "target_language_code": "kn-IN",
        "speaker": "shruti",
        "pace": 1.0,
        "speech_sample_rate": 8000,
        "enable_preprocessing": True,
        "model": "bulbul:v3"
    }
    
    headers = {
        "Content-Type": "application/json",
        "api-subscription-key": SARVAM_API_KEY
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, json=payload, headers=headers, timeout=30.0)
            
            if response.status_code == 200:
                data = response.json()
                audio_base64 = data.get("audios", [])[0]
                return base64.b64decode(audio_base64)
            else:
                print(f"TTS API Failure: {response.status_code} - {response.text}")
                return b""
        except Exception as e:
            print(f"TTS Request Error: {e}")
            return b""


