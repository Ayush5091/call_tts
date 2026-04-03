import os
import requests
import json
import base64
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")

def synthesize_speech_sarvam(text: str, output_file: str = "output.wav"):
    url = "https://api.sarvam.ai/text-to-speech"
    
    payload = {
        "inputs": [text],
        "target_language_code": "kn-IN",
        "speaker": "shruti",
        "pitch": 0,
        "pace": 1.0,
        "loudness": 1.5,
        "speech_sample_rate": 8000,
        "enable_preprocessing": True,
        "model": "bulbul:v3"
    }
    
    headers = {
        "Content-Type": "application/json",
        "api-subscription-key": SARVAM_API_KEY
    }
    
    print(f"Calling Sarvam TTS API for text: {text}")
    print(f"Using API Key: {SARVAM_API_KEY[:5]}...{SARVAM_API_KEY[-4:] if SARVAM_API_KEY else ''}")
    
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        audio_base64 = data.get("audios", [])[0]
        
        # Decode base64 and save as wav
        with open(output_file, "wb") as f:
            f.write(base64.b64decode(audio_base64))
        print(f"Success! Audio saved to {output_file}")
        
    else:
        print(f"Failed with status code: {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    # Test Kannada phrase: "Today in the market the price of tomato is 20 rupees per kg."
    test_kannada_text = "ಇಂದು ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಟೊಮೆಟೊ ಬೆಲೆ ಕೆಜಿಗೆ 20 ರೂಪಾಯಿ ಇದೆ."
    synthesize_speech_sarvam(test_kannada_text)
