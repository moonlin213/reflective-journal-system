-- REMOVE THIS FILE IN PRODUCTION --

Changelog:
1. Added transcriber.py to Back-end/AI/ai_service.
2. Updated Back-end/AI/ai_service/main.py to demo this endpoint in FastAPI.
3. Created a .speechvenv virtual environment. This basically has the earlier requirements.txt I pushed to GitHub (Linux) + Speech2Text dependencies. Please adjust accordingly for your Windows code.
4. Added a TEDx talk to /AI/speech/tedx.mp3 (not Back-end/AI/...). You can use this to test the endpoint.

Some notes:
1. The new code still uses CPU only since I only have a CPU.

How to Run:

Same old. From the 'AI/ai_service' directory, run `uvicorn ai_service.main:app --reload --port [PORT_NUMBER]`. e.g. `uvicorn ai_service.main:app --reload --port 8001`. This will start the FastAPI server on the given port number.