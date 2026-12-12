-- Быстрое развёртывание: база numsys (UTF-8).
-- Повторный запуск удаляет эту базу и создаёт её заново.
-- Подключение: psql -U postgres -f sql/01_create_database.sql

DROP DATABASE IF EXISTS numsys;

CREATE DATABASE numsys
    WITH ENCODING 'UTF8'
    TEMPLATE template0;
