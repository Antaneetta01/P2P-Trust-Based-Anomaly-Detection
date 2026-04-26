import socket
import threading
import time
import matplotlib.pyplot as plt
import atexit
from collections import deque

HOST = "127.0.0.1"
PORT = int(input("Enter your port: "))

connections = []
connections_lock = threading.Lock()
state_lock = threading.Lock()

# Peer tracking
message_count = {}
peer_trust = {}
last_message_time = {}
recent_messages = {}
blacklist = set()

# Logging
log_file = open("log.txt", "a", buffering=1)

# Graph data
start_time = time.time()

total_messages = 0
rejected_attempts = 0

processed_time_data = []
processed_message_data = []

rejected_time_data = []
rejected_attempt_data = []

# Detection thresholds
FAST_THRESHOLD = 0.1
WINDOW_SECONDS = 5
MAX_MESSAGES_IN_WINDOW = 20
BLOCK_THRESHOLD = 40


def log(msg):
    print(msg)
    log_file.write(msg + "\n")


def initialise_peer(peer):
    if peer not in message_count:
        message_count[peer] = 0
        peer_trust[peer] = 100
        last_message_time[peer] = time.time()
        recent_messages[peer] = deque()


def remove_connection(conn):
    with connections_lock:
        if conn in connections:
            connections.remove(conn)

    try:
        conn.close()
    except Exception:
        pass


def handle_client(conn, addr):
    global total_messages

    peer = addr[0]

    with state_lock:
        initialise_peer(peer)

    log(f"[CONNECTED] {addr} identified as peer {peer}")

    try:
        while True:
            data = conn.recv(1024)

            if not data:
                break

            msg = data.decode(errors="ignore")
            now = time.time()

            with state_lock:
                if peer in blacklist:
                    log(f"[IGNORED BLOCKED PEER] {peer}")
                    break

                log(f"[MESSAGE RECEIVED from {peer}]: {msg}")

                message_count[peer] += 1
                total_messages += 1

                current_time = now - start_time
                processed_time_data.append(current_time)
                processed_message_data.append(total_messages)

                # Rate-based detection
                diff = now - last_message_time[peer]
                last_message_time[peer] = now

                if diff < FAST_THRESHOLD:
                    peer_trust[peer] = max(0, peer_trust[peer] - 20)
                    log(f"[TRUST REDUCED] {peer} -> {peer_trust[peer]} (too fast)")

                # Volume-based detection
                recent_messages[peer].append(now)

                while recent_messages[peer] and now - recent_messages[peer][0] > WINDOW_SECONDS:
                    recent_messages[peer].popleft()

                if len(recent_messages[peer]) > MAX_MESSAGES_IN_WINDOW:
                    peer_trust[peer] = max(0, peer_trust[peer] - 10)
                    log(
                        f"[TRUST REDUCED] {peer} -> {peer_trust[peer]} "
                        f"(too many messages in {WINDOW_SECONDS}s)"
                    )

                # Blocking condition
                if peer_trust[peer] <= BLOCK_THRESHOLD:
                    blacklist.add(peer)
                    log("ATTACK DETECTED -> BLOCKING PEER")
                    log(f"[BLOCKED] {peer}")
                    break

    except Exception as e:
        log(f"[ERROR] {e}")

    finally:
        remove_connection(conn)


def start_server():
    global rejected_attempts

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        server.bind((HOST, PORT))
    except OSError:
        log(f"[ERROR] Port {PORT} is already in use. Use another port.")
        return

    server.listen()
    log(f"[LISTENING] on {PORT}")

    while True:
        try:
            conn, addr = server.accept()
            peer_ip = addr[0]

            with state_lock:
                if peer_ip in blacklist:
                    rejected_attempts += 1

                    current_time = time.time() - start_time
                    rejected_time_data.append(current_time)
                    rejected_attempt_data.append(rejected_attempts)

                    # Print first rejection and every 100th rejection only
                    if rejected_attempts == 1 or rejected_attempts % 100 == 0:
                        log(
                            f"[REJECTED BLOCKED PEER] {peer_ip} | "
                            f"Total rejected: {rejected_attempts}"
                        )

                    conn.close()
                    continue

            with connections_lock:
                connections.append(conn)

            threading.Thread(
                target=handle_client,
                args=(conn, addr),
                daemon=True
            ).start()

        except Exception as e:
            log(f"[SERVER ERROR] {e}")


def connect_to_peer(peer_port):
    try:
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.connect((HOST, peer_port))

        with connections_lock:
            connections.append(client)

        threading.Thread(
            target=handle_client,
            args=(client, (HOST, peer_port)),
            daemon=True
        ).start()

        log(f"[CONNECTED TO PEER] {peer_port}")

    except ConnectionRefusedError:
        log(f"[ERROR] Could not connect to peer on port {peer_port}")
    except Exception as e:
        log(f"[ERROR] {e}")


def send_messages():
    while True:
        msg = input("You (type 'graph', 'trust', or 'exit'): ")

        if msg.lower() == "graph":
            plot_graph()
            continue

        if msg.lower() == "trust":
            show_trust()
            continue

        if msg.lower() == "exit":
            print("Exiting server...")
            break

        with connections_lock:
            active_connections = list(connections)

        for conn in active_connections:
            try:
                conn.send(msg.encode())
            except Exception:
                remove_connection(conn)


def show_trust():
    with state_lock:
        print("\n--- TRUST STATUS ---")

        if not peer_trust:
            print("No peer data yet.")

        for peer in peer_trust:
            status = "BLOCKED" if peer in blacklist else "ACTIVE"
            print(
                f"Peer: {peer} | "
                f"Trust: {peer_trust[peer]} | "
                f"Processed Messages: {message_count[peer]} | "
                f"Status: {status}"
            )

        print(f"Rejected Blocked Attempts: {rejected_attempts}")
        print("--------------------\n")


def plot_graph():
    if len(processed_time_data) == 0 and len(rejected_time_data) == 0:
        print("No data to plot")
        return

    plt.figure(figsize=(8, 5))

    if len(processed_time_data) > 0:
        plt.plot(
            processed_time_data,
            processed_message_data,
            label="Processed Messages"
        )

    if len(rejected_time_data) > 0:
        plt.plot(
            rejected_time_data,
            rejected_attempt_data,
            label="Rejected Blocked Attempts"
        )

    plt.xlabel("Time seconds")
    plt.ylabel("Count")
    plt.title("DoS-like Flooding Detection and Mitigation Result")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()


atexit.register(log_file.close)

threading.Thread(target=start_server, daemon=True).start()

time.sleep(1)

try:
    peer_port = int(input("Enter peer port 0 if none: "))

    if peer_port != 0:
        connect_to_peer(peer_port)

    send_messages()

except KeyboardInterrupt:
    print("\nServer stopped by user.")