#!/usr/bin/python3

import sys
import socket
import struct
from enum import Enum


MSG_TYPE = {
        "INFO": 0x01,
        "EXECUTE": 0x02
    }

COMMAND = {
        "STATUS":  0x301,
        "CASH_UNIT_INFO": 0x03,
        "CAPABILITIES": 0x04,
        "DISPENSE": 0x401,
        "ARM": 0x4f0,
        "SET_MONITOR": 0x4f1,
        "FLAG": 0x4ff
        }

def usage():
    man = f"""
        ./{sys.argv[0]} [HOST] [PORT] [MSG_TYPE] [COMMAND] [PAYLOAD]

        4 Arguments are mandotory: host, port, message type, and command

        MSG_TYPE:
            - INFO
            - EXECUTE

        COMMANDS:
            - STATUS
            - CASH_UNIT_INFO
            - CAPABILITIES
            - DISPENSE
            - ARM
            - SET_MONITOR
            - FLAG
    """
    print(man)

def recv_frame(s):
    (length,) = struct.unpack(">H", recv_exact(s, 2))
    return recv_exact(s, length)

def recv_exact(s, num_bytes):
    buff = bytearray()
    while (len(buff) < num_bytes):
        chunk = s.recv(num_bytes - len(buff))
        if not chunk:
            raise ConnectionError("Socket closed before full packet recv")
        buff.extend(chunk)
    return bytes(buff)

def send_packet(s, msg_type, command, payload = b""):
    s.sendall(struct.pack(">BIH", msg_type, command, len(payload)) + payload)
    return recv_frame(s)

def main():
    if len(sys.argv) not in (5, 6):
        usage()
        sys.exit(1)

    HOST, PORT, MSG, CMD = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]

    try:
        MSG = MSG_TYPE[MSG]
        CMD = COMMAND[CMD]
    except KeyError:
        print("Invalid MSG_TYPE or COMMAND")
        usage()
        sys.exit(1)

    if len(sys.argv) == 6:
        PAYLOAD = sys.argv[5].encode()
    else:
        PAYLOAD = "".encode()

    with socket.create_connection((HOST, PORT), timeout=5) as s:
        r_data = send_packet(s, MSG, CMD, PAYLOAD)
        print(f"PAYLOAD ({len(r_data)}) bytes: {r_data}")
        print(f"ASCII VIEW: {r_data.decode('ascii', errors='ignore')}")

if __name__ == "__main__":
    main()
