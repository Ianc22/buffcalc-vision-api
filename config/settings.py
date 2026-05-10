# config/settings.py

import os

ICON_SOURCE_BASE_URL = os.getenv(
    "ICON_SOURCE_BASE_URL",
    "http://localhost:4200/assets/icons"
)

LOCAL_DB_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:54322/postgres"
)

REMOTE_DB_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:AOEMBuffcalc2025@db.zvvsvzyzdgfmmqnnttvb.supabase.co:5432/postgres"
)

