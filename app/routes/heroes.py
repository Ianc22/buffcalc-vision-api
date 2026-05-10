# app/routes/heroes.py

from fastapi import APIRouter, Depends

from db.connection import get_supabase_db

router = APIRouter()

@router.get("/heroes")
async def list_heroes(conn = Depends(get_supabase_db)):
    rows = await conn.fetch("SELECT * FROM heroes ORDER BY name")
    return rows
