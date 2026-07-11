from fastapi import FastAPI
from dotenv import load_dotenv
load_dotenv()
from routers.chat import router as chat_router

app = FastAPI()
app.include_router(chat_router)




