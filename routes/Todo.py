from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from supabase import create_client, Client
from supabase.py import SupabaseError
from typing import List, Optional
from datetime import datetime
from auth import verify_jwt
from schemas.Todo import Todo as TodoModel
from schemas.Todo import TodoCreate as TodoCreateModel
from schemas.Todo import TodoUpdate as TodoUpdateModel

router = APIRouter()

supabase_url: str = os.getenv("SUPABASE_URL")
supabase_key: str = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(supabase_url, supabase_key)

security = HTTPBearer()

class Todo(BaseModel):
    id: int
    title: str
    description: Optional[str]
    completed: bool
    due_date: Optional[datetime]
    user_id: int

@router.get("/todos", response_model=List[TodoModel])
async def read_todos(token: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = verify_jwt(token.credentials)
        user_id = payload["sub"]
        data = supabase.from_("todos").select("*").eq("user_id", user_id)
        todos = data.execute()
        return todos
    except SupabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/todos/{todo_id}", response_model=TodoModel)
async def read_todo(todo_id: int, token: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = verify_jwt(token.credentials)
        user_id = payload["sub"]
        data = supabase.from_("todos").select("*").eq("id", todo_id).eq("user_id", user_id)
        todo = data.execute()
        if not todo:
            raise HTTPException(status_code=404, detail="Todo not found")
        return todo[0]
    except SupabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/todos", response_model=TodoModel)
async def create_todo(todo: TodoCreateModel, token: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = verify_jwt(token.credentials)
        user_id = payload["sub"]
        data = supabase.from_("todos").insert([{
            "title": todo.title,
            "description": todo.description,
            "completed": todo.completed,
            "due_date": todo.due_date,
            "user_id": user_id
        }])
        todo = data.execute()
        return todo[0]
    except SupabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/todos/{todo_id}", response_model=TodoModel)
async def update_todo(todo_id: int, todo: TodoUpdateModel, token: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = verify_jwt(token.credentials)
        user_id = payload["sub"]
        data = supabase.from_("todos").update({
            "title": todo.title,
            "description": todo.description,
            "completed": todo.completed,
            "due_date": todo.due_date
        }).eq("id", todo_id).eq("user_id", user_id)
        todo = data.execute()
        if not todo:
            raise HTTPException(status_code=404, detail="Todo not found")
        return todo[0]
    except SupabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/todos/{todo_id}")
async def delete_todo(todo_id: int, token: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = verify_jwt(token.credentials)
        user_id = payload["sub"]
        data = supabase.from_("todos").delete().eq("id", todo_id).eq("user_id", user_id)
        todo = data.execute()
        if not todo:
            raise HTTPException(status_code=404, detail="Todo not found")
        return {"message": "Todo deleted successfully"}
    except SupabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))