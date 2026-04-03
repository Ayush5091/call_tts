import os
import requests
import json
import base64
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

def generate_llm_response(query: str) -> str:
    print(f"Calling Groq LLM for query: {query}")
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
                "content": query
            }
        ]
    }
    
    response = requests.post(url, headers=headers, json=data)
    
    if response.status_code == 200:
        answer = response.json()["choices"][0]["message"]["content"]
        print(f"Groq LLM Answer: {answer}")
        return answer
    else:
        print(f"LLM Failed with status code: {response.status_code}")
        print(response.text)
        return "ಕ್ಷಮಿಸಿ, ದಯವಿಟ್ಟು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ." # Sorry, please try again.

def synthesize_speech_sarvam(text: str, output_file: str = "output.wav"):
    print(f"Calling Sarvam TTS API for text: {text}")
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
    
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        audio_base64 = data.get("audios", [])[0]
        
        # Decode base64 and save as wav
        with open(output_file, "wb") as f:
            f.write(base64.b64decode(audio_base64))
        print(f"Success! Audio saved to {output_file}")
        
    else:
        print(f"TTS Failed with status code: {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    # Simulate a user asking for crop prices or advice
    test_query = "ನಮಸ್ಕಾರ, ನನಗೆ ಟೊಮೆಟೊ ಬೆಲೆ ತಿಳಿಯಬೇಕು." # "Hello, I want to know the price of tomato."
    
    # Run the mini local pipeline: LLM -> TTS
    kannada_response = generate_llm_response(test_query)
    
    if kannada_response:
        synthesize_speech_sarvam(kannada_response, "local_test_groq_tts_response.wav")
