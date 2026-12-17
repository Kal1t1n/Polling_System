from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# Само приложение
app = FastAPI()

# Модель данных опроса
class Poll(BaseModel): # С помощью BaseModel проверяю входящие данные
    title: str
    description: str

polls = [] # Временное хранилище (потом SQL)
next_poll_id = 1

# Главная страница
@app.get("/")
def home():
    return {"message": "Система опросов и голосований работает!"}

# Создание нового опроса
@app.post("/polls")
def create_poll(poll: Poll):
    global next_poll_id

    new_poll = {
        "id": next_poll_id,
        "title": poll.title,
        "description": poll.description
    }

    polls.append(new_poll)
    next_poll_id += 1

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

# Удаление опроса
@app.delete("/polls/{poll_id}")
def delete_poll(poll_id: int):
    for index, poll in enumerate(polls): # enumerate дает одновременно и индекс, и сам опрос
        if poll["id"] == poll_id:
            deleted_poll = polls.pop(index)

            return {
                "message": "Опрос успешно удалён",
                "deleted_poll": deleted_poll
            }

    raise HTTPException(
        status_code=404,
        detail="Опрос не найден"
    )