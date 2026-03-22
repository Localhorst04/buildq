import socket
import os
import threading

SOCKET_PATH = "/tmp/android-build.sock"

queue = []
queue_lock = threading.Lock()

def send(client, message):
    client.sendall((message + "\n").encode())

def receive(client):
    return client.recv(1024).decode().strip()

def broadcast_positions():
    with queue_lock:
        for i, client in enumerate(queue):
            try:
                send(client, f"queued:{i}")
            except:
                pass

def handle_client(client):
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

            send(client, f"queued:{position}")
            threading.Event().wait(1)

        print("sending GO to client")
        send(client, "go")

        message = receive(client)
        print(f"client responded: {message}")

    except (ConnectionResetError, BrokenPipeError, OSError):
        print("client disconnected unexpectedly")
    
    finally:
        with queue_lock:
            if client in queue:
                queue.remove(client)

        broadcast_positions()

        client.close()
        print("client removed from queue, queue length now:", len(queue))

def main():
    # clean up leftover socket file if daemon was killed previously
    if os.path.exists(SOCKET_PATH):
        os.remove(SOCKET_PATH)

    server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    server.bind(SOCKET_PATH)
    server.listen()

    print("daemon up, listening for connections...")

    while True:
        client, _ = server.accept()
        print("new connection received")

        thread = threading.Thread(target=handle_client, args=(client,))
        thread.start()

if __name__ == "__main__":
    main()