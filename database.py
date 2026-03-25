from supabase import create_client, Client
from fastapi import HTTPException
from pydantic import BaseModel
from typing import Optional
import os

class DatabaseConfig(BaseModel):
    url: str
    key: str

class Database:
    def __init__(self):
        self.config = DatabaseConfig(
            url=os.getenv('SUPABASE_URL'),
            key=os.getenv('SUPABASE_KEY')
        )
        self.supabase: Client = create_client(self.config.url, self.config.key)

    def get_supabase(self) -> Client:
        return self.supabase

    def get_user(self, user_id: str):
        try:
            data = self.supabase.from_('users').select('*').eq('id', user_id).execute()
            if data.data:
                return data.data[0]
            else:
                raise HTTPException(status_code=404, detail='User not found')
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    def get_todo(self, todo_id: str):
        try:
            data = self.supabase.from_('todos').select('*').eq('id', todo_id).execute()
            if data.data:
                return data.data[0]
            else:
                raise HTTPException(status_code=404, detail='Todo not found')
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    def create_todo(self, todo: dict):
        try:
            data = self.supabase.from_('todos').insert([todo]).execute()
            return data.data[0]
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    def update_todo(self, todo_id: str, todo: dict):
        try:
            data = self.supabase.from_('todos').update(todo).eq('id', todo_id).execute()
            return data.data[0]
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    def delete_todo(self, todo_id: str):
        try:
            self.supabase.from_('todos').delete().eq('id', todo_id).execute()
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

database = Database()