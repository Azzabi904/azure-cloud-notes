import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class TaskIn(BaseModel):
    title: str
    completed: bool = False

tasks: dict[int, dict] = {}
next_id = 1

@app.get("/tasks")
def list_tasks():
    return list(tasks.values())

@app.post("/tasks", status_code=201)
def create_task(t: TaskIn):
    global next_id
    task = {"id": next_id, **t.model_dump()}
    tasks[next_id] = task
    next_id += 1
    return task

@app.put("/tasks/{task_id}")
def update_task(task_id: int, t: TaskIn):
    if task_id not in tasks:
        raise HTTPException(404, "Task not found")
    tasks[task_id] = {"id": task_id, **t.model_dump()}
    return tasks[task_id]

@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    if tasks.pop(task_id, None) is None:
        raise HTTPException(404, "Task not found")

    
APP_ENV = os.getenv("APP_ENV", "local")

@app.get("/health")
def health():
    return {"status": "ok", "env": APP_ENV}