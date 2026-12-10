import serial
import glob
import socket
import threading
import time
import subprocess
import atexit

#Functions
def listen_from_mac():
    global conn
    buf = ""
    while conn is not None:
        try:
            chunk = conn.recv(1024)
            if not chunk:
                close_conn()
                break
            buf += chunk.decode()
            while "\n" in buf:
                line, buf = buf.split("\n", 1)
                cmd = line.strip()
                if cmd:
                    if cmd == "connected":
                        send_to_mac("pong")
                    else:
                        send_to_teensy(cmd)
        except:
            close_conn()
            break

def send_to_teensy(command):
    global ser
    if ser is not None:
        try:
            ser.write((f"{command}\n").encode())
        except:
            close_ser()

def listen_from_teensy():
    global ser
    buf = ""
    while ser is not None:
        try:
            chunk = ser.readline()
            buf += chunk.decode()
            while "\n" in buf:
                line, buf = buf.split("\n", 1)
                cmd = line.strip()
                if cmd:
                    send_to_mac(cmd)
        except:
            close_ser()
            break

def send_to_mac(command):
    global conn
    if conn is not None:
        try:
            conn.sendall((f"{command}\n").encode())
        except:
            close_conn()

def close_conn():
    global conn
    if conn is not None:
        conn.close()
        conn = None

def close_ser():
    global ser
    if ser is not None:
        ser.close()
        ser = None

#Live Camera Feed Setup
camera_process = subprocess.Popen([
    "rpicam-vid",
    "-t", "0",
    "-n",
    "--codec", "libav",
    "--libav-format", "mpegts",
    "--width", "640",
    "--height", "480",
    "--framerate", "30",
    "-o", "tcp://0.0.0.0:8888?listen=1"
])
atexit.register(camera_process.terminate)

while True:
    #Variables
    pi_ipv4 = "0.0.0.0"
    port = 5000
    serial_baud = 115200
    ser = None
    candidates = sorted(
        p for p in glob.glob("/dev/ttyAMA*")
        if not p.endswith("ttyAMA10")
    )
    conn = None
    serial_port = candidates[0] if candidates else "/dev/ttyAMA0"

    #Connect to Mac
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((pi_ipv4, port))
    server.listen(5)
    conn, addr = server.accept()
    threading.Thread(target=listen_from_mac, daemon=True).start()

    #Try to connect Teensy
    try:
        ser = serial.Serial(serial_port, serial_baud, timeout=0.3)
    except:
        pass
    if ser is not None:
        threading.Thread(target=listen_from_teensy, daemon=True).start()

    while True:
            if conn is None:
                close_ser()
                server.close()
                break
            time.sleep(0.5)