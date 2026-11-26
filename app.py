import logging
import time

import db
import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from secret import API_KEY
from fastapi.responses import FileResponse

# ---------- 日志 ----------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("app.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)

app = FastAPI()
db.init_db()

URL = "https://api.deepseek.com/chat/completions"
MODEL = "deepseek-chat"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}


class ChatRequest(BaseModel):
    message: str


@app.middleware("http")
async def log_requests(request, call_next):
    start = time.time()
    response = await call_next(request)
    cost = (time.time() - start) * 1000
    logger.info(f"{request.method} {request.url.path} -> {response.status_code} ({cost:.0f}ms)")
    return response


@app.get("/")
def root():
    return FileResponse("index.html")


@app.get("/history")
def history():
    rows = db.load_messages(20)
    return {"messages": [{"role": r, "content": c} for r, c in rows]}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.delete("/history")
def clear_history():
    db.clear_messages()
    logger.warning("用户清空了所有对话记录")
    return {"ok": True}


@app.post("/chat")
def chat(req: ChatRequest):
    rows = db.load_messages(20)
    msgs = [{"role": r, "content": c} for r, c in rows]
    msgs.append({"role": "user", "content": req.message})

    payload = {"model": MODEL, "messages": msgs}

    t0 = time.time()
    try:
        r = requests.post(URL, headers=headers, json=payload, timeout=60)
    except requests.exceptions.RequestException as e:
        logger.error(f"调用模型失败：{e}")
        raise HTTPException(status_code=503, detail="模型服务暂时不可用")

    cost = (time.time() - t0) * 1000
    logger.info(f"模型返回 {r.status_code}，耗时 {cost:.0f}ms")

    if r.status_code != 200:
        logger.error(f"模型返回异常：{r.status_code} {r.text[:200]}")
        raise HTTPException(status_code=502, detail="模型返回错误")

    answer = r.json()["choices"][0]["message"]["content"]

    db.save_message("user", req.message)
    db.save_message("assistant", answer)

    return {"answer": answer}