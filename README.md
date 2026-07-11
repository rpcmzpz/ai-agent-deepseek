# AI Agent — DeepSeek Chat API Wrapper

基于 FastAPI + DeepSeek API 的智能对话服务，支持**普通对话、流式输出、结构化 JSON 输出**。

## 技术栈

| 组件 | 用途 |
|------|------|
| FastAPI | 异步 HTTP 框架 + 自动 Swagger 文档 |
| httpx | 异步 HTTP 客户端，调用 DeepSeek API |
| Pydantic | 请求/响应数据校验，结构化输出 Schema |
| tenacity | 网络异常自动重试（3次） |
| python-dotenv | 从 .env 加载 API Key |

## 快速开始

```bash
# 1. 克隆项目
git clone <repo-url>
cd ai_agent

# 2. 创建虚拟环境 & 安装依赖
python -m venv venv
source venv/Scripts/activate   # Windows Git Bash
# source venv/bin/activate     # macOS/Linux
pip install -r requirements.txt

# 3. 配置 API Key
echo "DEEPSEEK_API_KEY=sk-your-key-here" > .env

# 4. 启动服务
uvicorn main:app --reload --port 8000
```

启动后访问 **http://localhost:8000/docs** 进入 Swagger 调试。

## API 接口

### `POST /ask` — 普通对话

请求：
```json
{
  "question": "Python有哪些优点？",
  "history": []
}
```

响应：
```json
{
  "answer": "Python优点包括：语法简洁、生态丰富、..."
}
```

### `POST /ask/stream` — 流式对话

请求格式同上，响应为 SSE (Server-Sent Events) 流：
```
data: {"token": "Python"}
data: {"token": "是"}
data: {"token": "一种"}
...
```

### `POST /ask/structured` — 结构化 JSON 输出

请求格式同上，LLM 按预定义 Schema 返回结构化数据：

响应：
```json
{
  "answer": {
    "answer": "Python是一种高级编程语言...",
    "confidence": 0.95,
    "reasoning": "该问题属于基础概念询问，答案明确",
    "source": "deepseek"
  },
  "schema": { ... }
}
```

## Chat 历史

三个接口都支持 `history` 参数，实现多轮对话：

```json
{
  "question": "刚才提到的第三点是什么？",
  "history": [
    {"role": "user", "content": "Python有哪些优点？"},
    {"role": "assistant", "content": "1. 语法简洁 2. 生态丰富 3. 跨平台..."}
  ]
}
```

## 项目结构

```
ai_agent/
├── main.py                # FastAPI 应用入口
├── routers/
│   ├── __init__.py
│   └── chat.py            # 三个 /ask 路由
├── services/
│   ├── __init__.py
│   └── llm_client.py     # DeepSeek API 封装（chat + stream + structured）
├── schemas/
│   └── answer.py          # 结构化输出 Pydantic Schema
├── .env                   # API Key（已 gitignore）
├── .gitignore
├── requirements.txt
└── README.md
```

## 设计亮点

- **JSON Mode + 正则兜底**：优先使用 DeepSeek `response_format` 强制 JSON 输出，解析失败时正则提取 `{...}` 降级
- **Pydantic 双向校验**：请求用 `BaseModel` 校验输入，响应用 `model_validate()` 校验 LLM 输出
- **路由拆分**：使用 `APIRouter` 将路由从入口文件解耦，方便扩展
- **防副作用**：`chat_structured` 内部对 messages 做浅拷贝，不污染调用方
