import os
import urllib.parse
from twilio.twiml.voice_response import VoiceResponse

BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")

def generate_greeting_twiml():
    response = VoiceResponse()
    response.say("Namaskara, E Krishi ge suswaagata. Nimma prashne kelidare heli.", language="kn-IN", voice="Polly.Aditi") 
    response.record(action="/ivr/process", method="POST", max_length=15, timeout=3, play_beep=True)
    return str(response)

def generate_wait_twiml(recording_url: str):
    """
    Instantly returns a TwiML to say 'Please wait' while redirecting to the actual processing pipeline.
    This eliminates awkward silence by giving Twilio audio to play while our Vercel server processes the AI request.
    """
    response = VoiceResponse()
    response.say("thadiri, ondu nimisha. Naanu maahithi tharuthiddene.", language="kn-IN", voice="Polly.Aditi")
    
    # URL encode the recording so it passes safely to the Redirect URL
    encoded_url = urllib.parse.quote(recording_url, safe='')
    response.redirect(url=f"/ivr/process_pipeline?recording_url={encoded_url}", method="POST")
    return str(response)

def generate_response_twiml(audio_url: str):
    response = VoiceResponse()
    response.play(audio_url)
    response.record(action="/ivr/process", method="POST", max_length=15, timeout=3, play_beep=True)
    return str(response)

def generate_error_twiml():
    response = VoiceResponse()
    response.say("Kshamisi, thantrika dousha. Dayavittu matthe prayathnisi.", language="kn-IN", voice="Polly.Aditi")
    return str(response)
