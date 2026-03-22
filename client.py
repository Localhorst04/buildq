#!/usr/bin/env python3
import os
import socket
import subprocess
import sys

SOCKET_PATH = "/var/run/android-build.sock"


def send(sock, message):
    sock.sendall((message + "\n").encode())


def receive(f):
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
        f = sock.makefile()
        print("connected to daemon!")

    except ConnectionRefusedError:
        print("error: aospq not running, prease ask admin to fix his mess")
        sys.exit(1)

    except FileNotFoundError:
        print("error: aospq not found, ask admin to clean this mess up")
        sys.exit(1)

    print(f"queuing: {command}")

    last_pos = None
    while True:
        message = receive(f)

        if message == "go":
            print("starting build!")
            print("AND USE -j24 OR I WILL HAUNT YOU IN YOUR DREAMS")
            result = None

            try:
                result = subprocess.run(
                    command, shell=True, executable="/bin/bash", cwd=os.getcwd()
                )
                send(sock, "done")

            except (BrokenPipeError, OSError):
                print(
                    "warning: lost connection to daemon, but build (should have) finished"
                )

            finally:
                pass

            sys.exit(result.returncode if result else 1)

        elif message.isdigit() and int(message) > 0:
            pos = int(message)
            if pos != last_pos:
                last_pos = pos
                print(f"{pos} build(s) ahead of you")


if __name__ == "__main__":
    main()
