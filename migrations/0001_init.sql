CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE IF NOT EXISTS icon_hashes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    icon_type TEXT NOT NULL CHECK (icon_type IN ('skill', 'hero', 'ring', 'mount')),
    name TEXT NOT NULL,
    filename TEXT NOT NULL,
    url TEXT NOT NULL,
    phash TEXT NOT NULL,
    width INT,
    height INT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_icon_hashes_phash ON icon_hashes (phash);
CREATE INDEX IF NOT EXISTS idx_icon_hashes_type_name ON icon_hashes (icon_type, name);