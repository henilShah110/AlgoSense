from fastapi import FastAPI, HTTPException
from time import perf_counter
from fastapi.middleware.cors import CORSMiddleware

from schemas import HintRequest, HintResponse
from services.llm import generate_response
from prompts import COACH_SYSTEM_PROMPT


app = FastAPI(
    title="AlgoSense API",
    description="AI-Powered Adaptive Competitive Programming Coach",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/")
def root():
    return {
        "message": "Welcome to AlgoSense",
        "status": "running",
        "version": "0.1.0"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/hint", response_model=HintResponse)
def get_hint(request: HintRequest):

    prompt = f"""
    Problem Statement:
    {request.problem_statement}

    User's Current Code:
    {request.code or "No code written yet."}

    User's Question:
    {request.question}
    """

    start_time = perf_counter()

    try:
        hint = generate_response(
            prompt=prompt,
            system_instruction=COACH_SYSTEM_PROMPT
        )

        return HintResponse(hint=hint)

    except Exception as exc:
        print(f"LLM Error: {type(exc).__name__}")

        raise HTTPException(
            status_code=502,
            detail="Failed to generate AI hint"
        ) from exc

    finally:
        elapsed = perf_counter() - start_time
        print(f"LLM request took {elapsed:.2f} seconds")