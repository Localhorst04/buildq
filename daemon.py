import os
import socket
import threading
import time

LOCK_FILE = "/tmp/android-build.lock"
SOCKET_PATH = "/var/run/android-build.sock"

queue = []
queue_lock = threading.Lock()


def send(client, message):
    client.sendall((message + "\n").encode())


def receive(f):
    return f.readline().strip()


def broadcast_positions():
    with queue_lock:
        for i, client in enumerate(queue):
            if i > 0:
                try:
                    send(client, str(i))
                except Exception:
                    pass


def handle_client(client):
    f = client.makefile()
    with queue_lock:
        queue.append(client)
        position = queue.index(client)

    print(f"client joined queue at position {position}")

    broadcast_positions()

    try:
        # wait until at the front
        while True:
            with queue_lock:
                if queue[0] == client:
                    break
                position = queue.index(client)
            send(client, str(position))
            time.sleep(1)

        open(LOCK_FILE, "w").close()

        print("sending GO to client")
        send(client, "go")

        message = receive(f)
        print(f"client responded: {message}")

    except (ConnectionResetError, BrokenPipeError, OSError):
        print("client disconnected unexpectedly")

    finally:
        if os.path.exists(LOCK_FILE):
            os.remove(LOCK_FILE)
        with queue_lock:
            if client in queue:
                queue.remove(client)

        broadcast_positions()

        client.close()
        print("client removed from queue, queue length now:", len(queue))


def main():
    if os.path.exists(LOCK_FILE):
        print("build is running, waiting for it to finish...")
        while os.path.exists(LOCK_FILE):
            time.sleep(1)
        print("build finished, starting next in line...")

    # clean up leftover socket file if daemon was killed previously
    if os.path.exists(SOCKET_PATH):
        os.remove(SOCKET_PATH)

    server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    server.bind(SOCKET_PATH)
    os.chmod(SOCKET_PATH, 0o666)
    server.listen()

    print("daemon up, listening for connections...")

    while True:
        client, _ = server.accept()
        print("new connection received")

        thread = threading.Thread(target=handle_client, args=(client,), daemon=True)
        thread.start()


if __name__ == "__main__":
    main()
