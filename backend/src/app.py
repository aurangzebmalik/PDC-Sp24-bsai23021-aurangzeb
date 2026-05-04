from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from .routes import challenge, webhooks
from .middleware import StudentIDMiddleware
from .circuit_breaker import generate_with_circuit_breaker, llm_circuit_breaker

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.add_middleware(StudentIDMiddleware, student_id="BSAI23021")

app.include_router(challenge.router, prefix="/api")
app.include_router(webhooks.router, prefix="/webhooks")

@app.post("/api/ai/generate")
async def generate_content(prompt: str = Query(...)):
    return await generate_with_circuit_breaker(prompt)

@app.get("/api/ai/circuit-status")
async def get_circuit_status():
    return {
        "state": llm_circuit_breaker.state.value,
        "failure_count": llm_circuit_breaker.failure_count,
        "last_failure_time": llm_circuit_breaker.last_failure_time
    }

@app.get("/")
async def root():
    return {"message": "StudySync API - PDC Assignment"}