from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from text_summarizer import TextSummarizer

app = FastAPI(title="Plain Text Summarizer")
summarizer = TextSummarizer(device="auto")

class Payload(BaseModel):
    text: str

@app.post("/summarize")
def summarize(payload: Payload):
    return summarizer.summarize_text(payload.text)

@app.post("/summarize-file")
async def summarize_file(file: UploadFile = File(...)):
    try:
        # save to a temp file to reuse the same reader logic
        import tempfile, os
        suffix = os.path.splitext(file.filename or "")[1] or ".txt"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(await file.read())
            tmp_path = tmp.name
        try:
            return summarizer.summarize_file(tmp_path)
        finally:
            try:
                os.remove(tmp_path)
            except Exception:
                pass
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
