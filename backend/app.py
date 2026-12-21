import os
from contextlib import asynccontextmanager

import psycopg
from psycopg.rows import dict_row
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://taskuser:taskpass@localhost:5432/tasks")
APP_ENV = os.getenv("APP_ENV", "local")


def get_conn():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


@asynccontextmanager
async def lifespan(app):
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id SERIAL PRIMARY KEY,
                title TEXT NOT NULL,
                completed BOOLEAN NOT NULL DEFAULT FALSE
            )
        """)
    yield


app = FastAPI(lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class TaskIn(BaseModel):
    title: str
    completed: bool = False


@app.get("/health")
def health():
    return {"status": "ok", "env": APP_ENV}


@app.get("/tasks")
def list_tasks():
    with get_conn() as conn:
        return conn.execute("SELECT id, title, completed FROM tasks ORDER BY id").fetchall()


@app.post("/tasks", status_code=201)
def create_task(t: TaskIn):
    with get_conn() as conn:
        return conn.execute(
            "INSERT INTO tasks (title, completed) VALUES (%s, %s) RETURNING id, title, completed",
            (t.title, t.completed),
        ).fetchone()


@app.put("/tasks/{task_id}")
def update_task(task_id: int, t: TaskIn):
    with get_conn() as conn:
        row = conn.execute(
            "UPDATE tasks SET title = %s, completed = %s WHERE id = %s RETURNING id, title, completed",
            (t.title, t.completed, task_id),
        ).fetchone()
    if row is None:
        raise HTTPException(404, "Task not found")
    return row


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    with get_conn() as conn:
        row = conn.execute("DELETE FROM tasks WHERE id = %s RETURNING id", (task_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "Task not found")