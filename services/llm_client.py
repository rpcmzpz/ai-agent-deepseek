import httpx
import os
import json
from collections.abc import AsyncGenerator
from tenacity import retry, stop_after_attempt,retry_if_exception_type
import re


class LLMClient:
  def __init__(self):
    # 从环境变量中获取Deepseek API密钥,屏蔽.gitignore
    self.api_key = os.getenv("DEEPSEEK_API_KEY")
    self.base_url = "https://api.deepseek.com/v1"

# 非流式chat（）
  @retry(
      stop=stop_after_attempt(3),
      retry=retry_if_exception_type((httpx.TimeoutException,httpx.ConnectError))
      )
  async def chat(self, messages:list[dict], response_format:dict | None = None)->dict:
    body = {
      "model": "deepseek-chat",
      "messages": messages,
    }
    if response_format:
      body["response_format"] = response_format
    async with httpx.AsyncClient(timeout=30) as client:
      response = await client.post(
        f"{self.base_url}/chat/completions",
        headers={
          "Authorization": f"Bearer {self.api_key}",
        },
        json=body
      )
      response.raise_for_status()
      return response.json()
    
    # 流式chat（）
  async def chat_stream(self, messages:list[dict])->AsyncGenerator[str, None]:
    async with httpx.AsyncClient(timeout=60) as client:#外层：管理连接池
      async with client.stream(#内层：管理这一个流式请求
        "POST",
        f"{self.base_url}/chat/completions",
        headers={
          "Authorization": f"Bearer {self.api_key}"
        },
        json={
          "model": "deepseek-chat",
          "messages": messages,
          "stream": True
        }
      ) as response:
        async for line in response.aiter_lines():
          if line.startswith("data:"):
            data=line[6:]
            if data == "[DONE]":
              break
            chunk = json.loads(data)
            delta = chunk["choices"][0]["delta"]
            if "content" in delta:
              yield delta["content"]

  async def chat_structured(self, messages:list[dict],json_schema:dict | None = None)->dict:
      messages = [m.copy() for m in messages]
      prompt = f"\n请以JSON格式回答：{messages[-1]['content']}"
      if json_schema:
        prompt += f"\n必须按以下JSON Schema格式返回，不需要添加额外字段：{json_schema}"
      messages[-1]["content"] = prompt
      response = await self.chat(messages, response_format={"type": "json_object"})
      try:
        return json.loads(response["choices"][0]["message"]["content"])
      except json.JSONDecodeError:
        match = re.search(r'\{.*\}', response["choices"][0]["message"]["content"], re.DOTALL)
        if match:
          return json.loads(match.group(0))
        else:
          raise ValueError(f"无法解析JSON: {response['choices'][0]['message']['content']}")