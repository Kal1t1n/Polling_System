from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# Само приложение
app = FastAPI()

# Модель данных опроса
class Poll(BaseModel): # С помощью BaseModel проверяю входящие данные
    title: str
    description: str

# Модель данных варианта ответа
class PollOption(BaseModel):
    text: str

polls = [] # Временное хранилище (потом SQL)
next_poll_id = 1
next_option_id = 1
votes = [] # Временное хранилище голосов
next_vote_id = 1 # Счётчик ID голосов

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
        "description": poll.description,
        "options": []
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

# Добавление ответа к опросу
@app.post("/polls/{poll_id}/options")
def create_option(poll_id: int, option: PollOption):
    global next_option_id

    for poll in polls:
        if poll["id"] == poll_id:
            new_option = {
                "id": next_option_id,
                "poll_id": poll_id,
                "text": option.text
            }

            poll["options"].append(new_option)
            next_option_id += 1

            return new_option

    raise HTTPException(
        status_code=404,
        detail="Опрос не найден"
    )

# Голосование за вариант ответа
@app.post("/polls/{poll_id}/options/{option_id}/vote")
def create_vote(poll_id: int, option_id: int):
    global next_vote_id

    for poll in polls:
        if poll["id"] == poll_id:

            for option in poll["options"]:
                if option["id"] == option_id:

                    new_vote = {
                        "id": next_vote_id,
                        "poll_id": poll_id,
                        "option_id": option_id
                    }

                    votes.append(new_vote)
                    next_vote_id += 1

                    return new_vote

            raise HTTPException(
                status_code=404,
                detail="Вариант ответа не найден"
            )

    raise HTTPException(
        status_code=404,
        detail="Опрос не найден"
    )

# Получение результатов голосования
@app.get("/polls/{poll_id}/results")
def get_poll_results(poll_id: int):
    for poll in polls:
        if poll["id"] == poll_id:

            results = []
            total_votes = 0

            for option in poll["options"]:
                option_votes = 0

                for vote in votes:
                    if (vote["poll_id"] == poll_id
                            and vote["option_id"] == option["id"]):
                        option_votes += 1

                total_votes += option_votes

                results.append({
                    "option_id": option["id"],
                    "text": option["text"],
                    "votes": option_votes
                })

            return {
                "poll_id": poll_id,
                "title": poll["title"],
                "total_votes": total_votes,
                "results": results
            }

    raise HTTPException(
        status_code=404,
        detail="Опрос не найден"
    )