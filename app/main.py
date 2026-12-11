import asyncio
import os
import logging
from contextlib import asynccontextmanager
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, StrictStr
from app.rag import RAG

load_dotenv()

@asynccontextmanager
async def lifespan(app):
    key = os.getenv('GROQ_API_KEY')
    if not key:
        raise RuntimeError('Set GROQ_API_KEY in .env')
    app.state.rag = RAG(Path(__file__).resolve().parents[1] / 'policies', key, os.getenv('GROQ_MODEL','llama-3.3-70b-versatile'))
    yield

app = FastAPI(lifespan=lifespan)

class Question(BaseModel):
    question: StrictStr = Field(min_length=1,max_length=1000)

@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    return JSONResponse(status_code=422, content={'error':'question must be a string of 1–1000 characters'})

@app.get('/health')
def health():
    return {'status':'ok'}

@app.post('/ask')
async def ask(body: Question, request: Request):
    if not body.question.strip():
        return JSONResponse(status_code=422, content={'error':'question must not be blank'})
    try:
        return await asyncio.wait_for(asyncio.to_thread(request.app.state.rag.ask, body.question), timeout=55)
    except Exception as exc:
        logging.getLogger(__name__).warning('Question processing failed: type=%s status=%s code=%s', type(exc).__name__, getattr(exc,'status_code',None), getattr(exc,'code',None))
        return JSONResponse(status_code=500, content={'error':'Unable to process question'})

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='127.0.0.1', port=int(os.getenv('PORT','8000')))
