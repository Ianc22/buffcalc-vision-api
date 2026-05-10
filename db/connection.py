# db/connection.py

from typing import AsyncGenerator

import asyncpg
import os
os.environ["FIRESTORE_EMULATOR_HOST"] = "localhost:8080"

from google.cloud import firestore

from config.settings import REMOTE_DB_URL
from visions.shared.logger import debug_log


# Firestore uses GOOGLE_APPLICATION_CREDENTIALS env var
# or ADC if running on Cloud Run / Cloud Functions
# No connection string needed.

_firestore_client = None


def _get_firestore_client():
    global _firestore_client

    if _firestore_client is None:
        use_emulator = os.getenv("USE_FIRESTORE_EMULATOR", "false").lower() == "true"

        if use_emulator:
            host = os.getenv("FIRESTORE_EMULATOR_HOST", "localhost:8080")
            debug_log(f"Using Firestore Emulator at {host}")
            os.environ["FIRESTORE_EMULATOR_HOST"] = host
        else:
            debug_log("Using REAL Firestore (production)")

        _firestore_client = firestore.Client()

    return _firestore_client


async def get_db() -> AsyncGenerator[firestore.Client, None]:
    """
    Async wrapper around Firestore client.
    Keeps the same generator pattern as asyncpg version.
    """
    client = _get_firestore_client()
    try:
        yield client
    finally:
        # Firestore client doesn't need explicit close
        pass


async def get_single_connection():
    """
    Mirrors your existing pattern:
    conn, gen = await get_single_connection()
    """
    gen = get_db()
    conn = await anext(gen)
    return conn, gen


# SUPABASE

async def get_supabase_db() -> AsyncGenerator[asyncpg.Connection, None]:
    # conn = await asyncpg.connect(LOCAL_DB_URL)
    debug_log('REMOTE_DB_URL ->', REMOTE_DB_URL)
    conn = await asyncpg.connect(REMOTE_DB_URL)
    try:
        yield conn
    # catch:
    #     debug_log('Error Connecting to DB ->', REMOTE_DB_URL)
    finally:
        await conn.close()

async def get_single_supabase_connection():
    gen = get_supabase_db()
    conn = await anext(gen)
    return conn, gen
