import socket
import sys

SOCKET_PATH = "/tmp/android-build.sock"

def send(sock, message):
    sock.sendall((message + "\n").encode())

def receive(sock):
    f = sock.makefile()
    return f.readline().strip()
    
def main():
    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    sock.connect(SOCKET_PATH)

    last_pos = None

    print("connected to daemon!")

    while True:
        message = receive(sock)
        
        if message == "go" or message == "0\ngo":
            print("starting build!")

        elif message.isdigit() and int(message) > 0:    
            pos = int(message)
            if pos != last_pos:
                last_pos = pos
                print(f"{pos} build(s) ahead of you")

if __name__ == "__main__":
    main()