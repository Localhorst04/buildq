import socket
import sys
import subprocess

SOCKET_PATH = "/tmp/android-build.sock"

def send(sock, message):
    sock.sendall((message + "\n").encode())

def receive(sock):
    f = sock.makefile()
    return f.readline().strip()
    
def main():
    if len(sys.argv) < 2:
        print("usage: aospq <command>")
        print("example: aospq make bacon")
        sys.exit(1)

    command = " ".join(sys.argv[1:])
    print(f"queuing: {command}")

    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    sock.connect(SOCKET_PATH)
    print("connected to daemon!")

    last_pos = None
    while True:
        message = receive(sock)
        
        if message == "go":
            print("starting build!")
            result = subprocess.run(command, shell=True)
            send(sock, "done")
            sys.exit(result.returncode)

        elif message.isdigit() and int(message) > 0:    
            pos = int(message)
            if pos != last_pos:
                last_pos = pos
                print(f"{pos} build(s) ahead of you")

if __name__ == "__main__":
    main()