from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import Response
from dotenv import load_dotenv
import os
import urllib.parse

from twiml_generator import generate_greeting_twiml, generate_response_twiml, generate_error_twiml, generate_wait_twiml
from asr_service import process_audio_to_text
from llm_service import generate_response
from tts_service import get_audio_bytes_from_sarvam

load_dotenv()

app = FastAPI(title="E-Krishi Voice bot")

@app.post("/ivr/incoming")
async def ivr_incoming():
    """
    Handles incoming calls from Twilio.
    Plays a welcome greeting and starts recording.
    """
    twiml_response = generate_greeting_twiml()
    return Response(content=twiml_response, media_type="application/xml")

@app.post("/ivr/process")
async def ivr_process(Request: Request):
    """
    Receives recording URL from Twilio. Immediately plays a filler message to remove silence delay.
    Redirects Twilio to another endpoint that will actually process the logic.
    """
    try:
        form_data = await Request.form()
        recording_url = form_data.get("RecordingUrl")

        if not recording_url:
            return Response(content=generate_error_twiml(), media_type="application/xml")

        # Give Twilio the wait message instantly (under 50ms)
        twiml_response = generate_wait_twiml(recording_url)
        return Response(content=twiml_response, media_type="application/xml")

    except Exception as e:
        print(f"Initial Process error: {e}")
        return Response(content=generate_error_twiml(), media_type="application/xml")


@app.post("/ivr/process_pipeline")
async def ivr_process_pipeline(Request: Request, recording_url: str):
    """
    Handles the heavy lifting (ASR -> LLM) while Twilio is playing the filler audio.
    """
    try:
        if not recording_url:
            return Response(content=generate_error_twiml(), media_type="application/xml")

        # Pipeline
        # 1. ASR
        text_query = await process_audio_to_text(recording_url)
        
        # 2. LLM
        llm_answer = await generate_response(text_query)
        
        # 3. TTS URL Encoding
        # Generate the dynamic endpoint URL that Twilio will hit to fetch the actual audio stream
        base_url = str(Request.base_url).rstrip("/")
        encoded_text = urllib.parse.quote(llm_answer)
        response_audio_url = f"{base_url}/api/tts?text={encoded_text}"
        
        # Generate Response TwiML
        twiml_response = generate_response_twiml(response_audio_url)
        return Response(content=twiml_response, media_type="application/xml")

    except Exception as e:
        print(f"Pipeline error: {e}")
        return Response(content=generate_error_twiml(), media_type="application/xml")

@app.get("/api/tts")
async def serve_tts_audio(text: str):
    """
    On-demand GET endpoint endpoint mapping strings -> synthesized audio stream.
    Twilio calls this directly from the dynamically created TwiML in the main pipeline. 
    """
    if not text:
        raise HTTPException(status_code=400, detail="Missing text parameter")
        
    audio_bytes = await get_audio_bytes_from_sarvam(text)
    
    if not audio_bytes:
        raise HTTPException(status_code=500, detail="Audio generation failed")
        
    return Response(content=audio_bytes, media_type="audio/wav")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
