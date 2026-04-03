import os
import httpx

SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")

async def process_audio_to_text(audio_url: str) -> str:
    """
    Downloads audio from Twilio and sends it to Sarvam ASR.
    """
    print(f"ASR Downloading audio from: {audio_url}")
    
    async with httpx.AsyncClient() as client:
        # Download the audio file from Twilio
        audio_response = await client.get(audio_url)
        if audio_response.status_code != 200:
            print(f"Failed to download audio from Twilio: {audio_response.status_code}")
            return "ಕ್ಷಮಿಸಿ, ಧ್ವನಿ ಕೇಳಿಸಲಿಲ್ಲ." # Sorry, voice not heard
            
        audio_content = audio_response.content
        
        # Send to Sarvam ASR
        url = "https://api.sarvam.ai/speech-to-text"
        headers = {
            "api-subscription-key": SARVAM_API_KEY
        }
        
        # Sarvam expects multipart/form-data
        files = {'file': ('audio.wav', audio_content, 'audio/wav')}
        data = {"model": "saaras:v1"}
        
        print("Sending audio to Sarvam ASR...")
        try:
            asr_resp = await client.post(url, headers=headers, files=files, data=data, timeout=30.0)
            
            if asr_resp.status_code == 200:
                result = asr_resp.json()
                transcript = result.get("transcript", "ಕ್ಷಮಿಸಿ, ಅರ್ಥವಾಗಲಿಲ್ಲ.")
                print(f"ASR Transcript: {transcript}")
                return transcript
            else:
                print(f"ASR API Failure: {asr_resp.status_code} - {asr_resp.text}")
                return "ಕ್ಷಮಿಸಿ, ಅರ್ಥವಾಗಲಿಲ್ಲ."
        except Exception as e:
            print(f"ASR Request Error: {e}")
            return "ಕ್ಷಮಿಸಿ, ಅರ್ಥವಾಗಲಿಲ್ಲ."
