-- Начальные данные.
-- Пароли в таблице хранятся как PBKDF2-HMAC-SHA256 (260000 итераций):
--   pbkdf2_sha256$<итерации>$<соль>$<хеш>
-- Открытые пароли:
--   admin / admin123
--   user  / user123
-- Подключение: psql -U postgres -d numsys -v ON_ERROR_STOP=1 -f sql/03_seed.sql

INSERT INTO auth.users (username, password_hash, role)
VALUES
    (
        'admin',
        'pbkdf2_sha256$260000$4a3d4ca22eedf005dfd832a7dec7d1b2$244474ee3c17bcdc79a323bc0b23cb008e7224a7d215210172df7c2ffa0f2ec2',
        'admin'
    ),
    (
        'user',
        'pbkdf2_sha256$260000$431c492bd5d73e0fb69a2214a745dd3e$cc61285f3ddd720d09fe9ba8c854430e55cce6a26587f03440d5f5dc94138feb',
        'user'
    );

INSERT INTO converter.conversions (user_id, source_number, source_base, target_base, result)
SELECT id, 'FF', 16, 2, '11111111'
FROM auth.users
WHERE username = 'admin';

INSERT INTO converter.conversions (user_id, source_number, source_base, target_base, result)
SELECT id, '1010', 2, 16, 'A'
FROM auth.users
WHERE username = 'user';
