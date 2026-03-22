import socket
import sys
import os
import subprocess

LOCK_FILE = "/tmp/android-build.lock"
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

    try:
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        sock.connect(SOCKET_PATH)
        print("connected to daemon!")

    except ConnectionResetError:
        print("error: aospq not running, prease ask admin to fix his mess")
        sys.exit(1)

    except FileNotFoundError:
        print("error: aospq not found, ask admin to clean this mess up")
        sys.exit(1)

    print(f"queuing: {command}")

    last_pos = None
    while True:
        message = receive(sock)

        if message == "go":
            print("starting build!")
            open(LOCK_FILE, "w").close()

            try:
                send(sock, "done")
                result = subprocess.run(command, shell=True)

            except (BrokenPipeError, OSError):
                print("warning: lost connection to daemon, but build (should have) finished")
            
            finally:
                os.remove(LOCK_FILE)
            sys.exit(result.returncode)

        elif message.isdigit() and int(message) > 0:    
            pos = int(message)
            if pos != last_pos:
                last_pos = pos
                print(f"{pos} build(s) ahead of you")

if __name__ == "__main__":
    main()