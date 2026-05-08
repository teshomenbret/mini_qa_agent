from fastapi import FastAPI
from pydantic import BaseModel
from agent import answer

app = FastAPI(title="Mini QA Agent")


class Q(BaseModel):
	question: str


@app.post("/qa")
def qa(q: Q):
	return answer(q.question)
