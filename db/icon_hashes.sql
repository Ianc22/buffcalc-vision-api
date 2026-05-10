-- db/icon_hashes.sql

-- schema for icon hashing table

CREATE TABLE IF NOT EXISTS icon_hashes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    -- skill / hero / ring / mount
    icon_type TEXT NOT NULL CHECK (icon_type IN ('skill', 'hero', 'ring', 'mount')),

    -- canonical name, e.g. "Act of Mercy"
    name TEXT NOT NULL,

    -- filename without path, e.g. "act-of-mercy.png"
    filename TEXT NOT NULL,

    -- full resolved URL to the icon
    url TEXT NOT NULL,

    -- perceptual hash (hex string)
    phash TEXT NOT NULL,

    -- optional: store width/height of the source icon
    width INT,
    height INT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Fast lookup by hash
CREATE INDEX IF NOT EXISTS idx_icon_hashes_phash ON icon_hashes (phash);

-- Fast lookup by type + name
CREATE INDEX IF NOT EXISTS idx_icon_hashes_type_name ON icon_hashes (icon_type, name);
