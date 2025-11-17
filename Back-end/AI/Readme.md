# Readme

## How to Run AI functionality

1. Switch to a virtual environment if you want. `source /path/to/project/Back-end/AI/.aivenv/bin/activate`.

2. Install all the necessary required libraries. From AI/ directory run `pip install -r requirements.txt`.

3. From the 'AI/ai_service' directory, run `uvicorn ai_service.main:app --reload --port [PORT_NUMBER]`. e.g. `uvicorn ai_service.main:app --reload --port [PORT_NUMBER]`. This will start the FastAPI server on the given port number.

4. It will install necessary models automatically when you run it for the first time. Go to `localhost:8001/docs` to test the API.

## File organization

- AI/ contains ai_service (actual code), a models folder (currently ununsed), requirements.txt, and sample_entries.txt to test.

- ai_service/ has
    - main.py - Contains Pydantic models and routes. Use this as an example of how to call the functions, what to input, what to expect, etc.
    - question_generator.py has functions for the question generation module.
    - summarizer.py has functions for summarization module.