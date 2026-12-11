import json
import socket

HOST, PORT = "127.0.0.1", 5000
DIGITS = "0123456789ABCDEF"


def convert(number, p, q):
    """Переводит строку number из системы с основанием p в систему с основанием q."""
    if not (2 <= p <= 16 and 2 <= q <= 16):
        raise ValueError("основания P и Q должны быть от 2 до 16")
    if not number:
        raise ValueError("пустая строка")

    # Проверка записи и перевод в целое число
    value = 0
    for char in number:
        digit = DIGITS.find(char.upper())
        if digit < 0 or digit >= p:
            raise ValueError(f"символ '{char}' недопустим в системе с основанием {p}")
        value = value * p + digit

    # Перевод в систему с основанием q
    result = ""
    while True:
        value, remainder = divmod(value, q)
        result = DIGITS[remainder] + result
        if value == 0:
            return result


def handle_client(conn):
    with conn.makefile("r", encoding="utf-8") as reader:
        data = json.loads(reader.readline())

    try:
        if not (data["p"].isdecimal() and data["q"].isdecimal()):
            raise ValueError("основания P и Q должны быть целыми числами")
        result = convert(data["number"], int(data["p"]), int(data["q"]))
        reply = f"Результат: {result}"
    except ValueError as error:
        reply = f"Ошибка: {error}"

    print(reply)
    conn.sendall((reply + "\n").encode("utf-8"))


def main():
    with socket.create_server((HOST, PORT)) as server:
        print(f"Сервер запущен на {HOST}:{PORT}")

        while True:
            conn, address = server.accept()
            with conn:
                print(f"Подключился клиент {address}")
                try:
                    handle_client(conn)
                except (OSError, ValueError, KeyError, TypeError) as error:
                    print(f"Ошибка обмена данными: {error}")


if __name__ == "__main__":
    main()