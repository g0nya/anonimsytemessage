from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import os
import sys

# ========== ДИАГНОСТИКА ==========
print("=" * 50)
print("🔍 ДИАГНОСТИКА ЗАПУСКА")
print("=" * 50)
print(f"🐍 Python версия: {sys.version}")
print(f"📂 Текущая директория: {os.getcwd()}")
print(f"📂 Директория скрипта: {os.path.dirname(os.path.abspath(__file__))}")
print(f"📄 Файлы в текущей папке: {os.listdir('.')}")

# Проверяем static
static_exists = os.path.exists("static")
print(f"📁 Папка 'static' существует: {static_exists}")

if static_exists:
    print(f"📄 Содержимое static: {os.listdir('static')}")
else:
    print("⚠️ Папка 'static' не найдена, создаю...")
    os.makedirs("static", exist_ok=True)
    # Создаем пустые файлы CSS и JS
    with open("static/style.css", "w") as f:
        f.write("/* CSS будет здесь */")
    with open("static/script.js", "w") as f:
        f.write("// JavaScript будет здесь")
    print("✅ Папка 'static' создана с пустыми файлами")
print("=" * 50)

# ========== СОЗДАНИЕ ПРИЛОЖЕНИЯ ==========
app = FastAPI(title="Anonymous Messages API")

# ========== ПОДКЛЮЧЕНИЕ СТАТИКИ ==========
try:
    # Используем абсолютный путь
    static_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
    app.mount("/static", StaticFiles(directory=static_path), name="static")
    print(f"✅ Статика подключена: {static_path}")
except Exception as e:
    print(f"❌ Ошибка подключения статики: {e}")
    print("⚠️ Продолжаем без статических файлов")

# ========== МОДЕЛИ ==========
class Message(BaseModel):
    id: Optional[int] = None
    text: str
    author: str = "Аноним"
    date: str = None

class MessageCreate(BaseModel):
    text: str
    author: Optional[str] = "Аноним"

# ========== ХРАНИЛИЩЕ ==========
messages = []
message_counter = 1

# ========== МАРШРУТЫ ==========
@app.get("/", response_class=HTMLResponse)
async def read_root():
    try:
        with open("/Users/nikita/Documents/pyth/learn/index.html", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return HTMLResponse(content="<h1>index.html не найден</h1>", status_code=404)
    
@app.get("/api/messages", response_model=List[Message])
async def get_messages():
    return messages

@app.post("/api/messages", response_model=Message)
async def create_message(message: MessageCreate):
    global message_counter

    new_message = Message(
        id=message_counter,
        text=message.text,
        author=message.author if message.author else "Анонимусик",
        date=datetime.now().strftime("%d.%m.%Y %H:%M")
    )

    messages.append(new_message)
    message_counter += 1

    return new_message

@app.get("/api/messages/{message_id}")
async def get_message(message_id: int):
    for message in messages:
        if message.id == message_id:
            return message
    raise HTTPException(status_code=404, detail="Сообщение не найдено")
    
@app.delete("/api/messages/{message_id}")
async def delete_message(message_id: int):
    for i, message in enumerate(messages):
        if message.id == message_id:
            del messages[i]
            return {"message": "Message deleted"}
    raise HTTPException(status_code=404, detail="Сообщение не найдено")

# ========== ЗАПУСК ==========
if __name__ == "__main__":
    import uvicorn
    print("🚀 Запуск сервера на http://127.0.0.1:8000")
    # Используем строку импорта для reload
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)