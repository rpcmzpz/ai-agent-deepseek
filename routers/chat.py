import json
from schemas.answer import Answer
from fastapi import APIRouter,HTTPException
from pydantic import BaseModel
from services.llm_client import LLMClient
from fastapi.responses import StreamingResponse

router = APIRouter(prefix="/ask",tags=["chat"])

client = LLMClient()

class AskRequest(BaseModel):
    question: str
    history: list[dict] = []

# 非流式
@router.post("/")
async def ask(req: AskRequest):
    try:
      messages = req.history + [{"role": "user", "content": req.question}]
      result = await client.chat(messages)
      answer = result["choices"][0]["message"]["content"]
      return {"answer": answer}
    except Exception as e:
      raise HTTPException(status_code=502, detail=f"调用Deepseek API失败: {str(e)}")

# 流式
@router.post("/stream")
async def ask_stream(req: AskRequest):
    async def generate():
        messages = req.history + [{"role": "user", "content": req.question}]
        async for token in client.chat_stream(messages):
            yield f"data: {json.dumps({'token': token})}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")

@router.post("/structured")
async def ask_structured(req: AskRequest):
    try:
      messages = req.history + [{"role": "user", "content": req.question}]
      answer = await client.chat_structured(messages,json_schema=Answer.model_json_schema())
      answer = Answer.model_validate(answer).model_dump()
      schema = Answer.model_json_schema()
      return {"answer": answer,"schema": schema}
    except Exception as e:
      raise HTTPException(status_code=502, detail=f"调用Deepseek API失败: {str(e)}")