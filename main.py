from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# Само приложение
app = FastAPI()

# Модель данных опроса
class Poll(BaseModel): # С помощью BaseModel проверяю входящие данные
    title: str
    description: str

polls = [] # Временное хранилище (потом SQL)

# Главная страница
@app.get("/")
def home():
    return {"message": "Система опросов и голосований работает!"}

# Создание нового опроса
@app.post("/polls") # POST-запрос обычно нужен для создания новых объектов
def create_poll(poll: Poll):
    new_poll = {
        "id": len(polls) + 1,
        "title": poll.title,
        "description": poll.description
    }

    polls.append(new_poll)

    return new_poll

# Получение списка всех опросов
@app.get("/polls")
def get_polls():
    return polls

# Получение опроса по ID
@app.get("/polls/{poll_id}")
def get_poll(poll_id: int):
    for poll in polls:
        if poll["id"] == poll_id:
            return poll

    raise HTTPException(
        status_code=404,
        detail="Опрос не найден"
    )

# Редактирование опроса
@app.put("/polls/{poll_id}")
def update_poll(poll_id: int, updated_poll: Poll):
    for poll in polls:
        if poll["id"] == poll_id:
            poll["title"] = updated_poll.title
            poll["description"] = updated_poll.description

            return poll

    raise HTTPException(
        status_code=404,
        detail="Опрос не найден"
    )