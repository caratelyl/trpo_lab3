-- Схемы и таблицы базы numsys.
-- Подключение: psql -U postgres -d numsys -v ON_ERROR_STOP=1 -f sql/02_schema.sql

CREATE SCHEMA auth;
CREATE SCHEMA converter;

CREATE TABLE auth.users (
    id            INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username      VARCHAR(64)  NOT NULL UNIQUE,
    password_hash TEXT         NOT NULL,
    role          VARCHAR(16)  NOT NULL CHECK (role IN ('admin', 'user')),
    created_at    TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE converter.conversions (
    id            INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id       INTEGER      NOT NULL REFERENCES auth.users (id) ON DELETE RESTRICT,
    source_number TEXT         NOT NULL,
    source_base   SMALLINT     NOT NULL CHECK (source_base BETWEEN 2 AND 16),
    target_base   SMALLINT     NOT NULL CHECK (target_base BETWEEN 2 AND 16),
    result        TEXT         NOT NULL,
    created_at    TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE INDEX conversions_user_id_idx ON converter.conversions (user_id);
