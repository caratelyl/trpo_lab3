import json
import socket

HOST, PORT = "127.0.0.1", 5000


def main():
    number = input("Введите число: ").strip()
    p = input("Введите основание P (2-16): ").strip()
    q = input("Введите основание Q (2-16): ").strip()

    request = json.dumps({"number": number, "p": p, "q": q}) + "\n"

    try:
        with socket.create_connection((HOST, PORT), timeout=10) as sock:
            sock.sendall(request.encode("utf-8"))
            with sock.makefile("r", encoding="utf-8") as reader:
                print(reader.readline().strip())
    except OSError as error:
        print(f"Не удалось связаться с сервером: {error}")


if __name__ == "__main__":
    main()