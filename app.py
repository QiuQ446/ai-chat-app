import db
import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from secret import API_KEY
from fastapi.responses import FileResponse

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
    return {"ok": True}

@app.post("/chat")
def chat(req: ChatRequest):
    rows = db.load_messages(20)
    history = [{"role": r, "content": c} for r, c in rows]
    history.append({"role": "user", "content": req.message})   # 加上当前这句

    payload = {"model": MODEL, "messages": history}

    try:
        r = requests.post(URL, headers=headers, json=payload, timeout=60)
    except requests.exceptions.RequestException:
        raise HTTPException(status_code=503, detail="模型服务暂时不可用")

    if r.status_code != 200:
        raise HTTPException(status_code=502, detail="模型返回错误")

    answer = r.json()["choices"][0]["message"]["content"]

    # 成功之后，一次性写入两条
    db.save_message("user", req.message)
    db.save_message("assistant", answer)

    return {"answer": answer}