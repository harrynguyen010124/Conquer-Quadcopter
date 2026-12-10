import socket
import threading
import tkinter as tk
import time
import cv2
import queue
from PIL import Image, ImageTk

#Variables
pi_socket = None
pi_ip = "10.42.0.1"
socket_lock = threading.Lock()

pi_connected = False
authority = "Teensy"
pong_response = False

common_commands = [
    "servo_open", "servo_close", "servo_up", 
    "servo_down", "servo_left", "servo_right", 
    "legs_up", "legs_down", "legs_up_step",
    "legs_down_step"
    ]


#UI Elements
root = tk.Tk()
root.title("Mac-Pi Control Center")
root.geometry("800x900")

# UI styling
button_style = {"font": ("Helvetica", 11), "padx": 12, "pady": 5}
group_style = {"font": ("Helvetica", 11, "bold"), "padx": 10, "pady": 6}

# Main commands
main_controls = tk.Frame(root)
main_controls.pack(fill="x", padx=20, pady=(12, 0))
main_controls.columnconfigure((0, 1, 2), weight=1)

connect_pi_button = tk.Button(
    main_controls, text="Connect PI",
    command=lambda: connect_pi(), **button_style
)
claim_authority_button = tk.Button(
    main_controls, text="Claim Authority",
    command=lambda: claim_authority(), **button_style
)
abort_button = tk.Button(
    main_controls, text="ABORT", command=lambda: send("abort"),
    fg="red", font=("Helvetica", 15, "bold"), padx=20, pady=10
)

connect_pi_button.grid(row=0, column=0, padx=5, sticky="ew")
claim_authority_button.grid(row=0, column=1, padx=5, sticky="ew")
abort_button.grid(row=0, column=2, padx=5, sticky="ew")

error_label = tk.Label(
    root, text="Error: NONE", fg="red", font=("Helvetica", 11, "bold")
)
error_label.pack(fill="x", padx=20, pady=(5, 8))

# Servo controls
servo_controls = tk.LabelFrame(root, text="Servo Controls", **group_style)
servo_controls.pack(fill="x", padx=20, pady=(0, 8))
servo_controls.columnconfigure((0, 1), weight=1)

servo_open_button = tk.Button(
    servo_controls, text="Servo Open",
    command=lambda: send("servo_open"), **button_style
)
servo_close_button = tk.Button(
    servo_controls, text="Servo Close",
    command=lambda: send("servo_close"), **button_style
)
servo_up_button = tk.Button(
    servo_controls, text="Servo Up",
    command=lambda: send("servo_up"), **button_style
)
servo_down_button = tk.Button(
    servo_controls, text="Servo Down",
    command=lambda: send("servo_down"), **button_style
)
servo_left_button = tk.Button(
    servo_controls, text="Servo Left",
    command=lambda: send("servo_left"), **button_style
)
servo_right_button = tk.Button(
    servo_controls, text="Servo Right",
    command=lambda: send("servo_right"), **button_style
)

servo_open_button.grid(row=0, column=0, padx=5, pady=3, sticky="ew")
servo_close_button.grid(row=0, column=1, padx=5, pady=3, sticky="ew")
servo_up_button.grid(row=1, column=0, padx=5, pady=3, sticky="ew")
servo_down_button.grid(row=1, column=1, padx=5, pady=3, sticky="ew")
servo_left_button.grid(row=2, column=0, padx=5, pady=3, sticky="ew")
servo_right_button.grid(row=2, column=1, padx=5, pady=3, sticky="ew")

# Leg controls
leg_controls = tk.LabelFrame(root, text="Leg Controls", **group_style)
leg_controls.pack(fill="x", padx=20, pady=(0, 8))
leg_controls.columnconfigure((0, 1), weight=1)

legs_up_button = tk.Button(
    leg_controls, text="Legs Up",
    command=lambda: send("legs_up"), **button_style
)
legs_up_step = tk.Button(
    leg_controls, text="Step Up",
    command=lambda: send("legs_up_step"), **button_style
)
legs_down_button = tk.Button(
    leg_controls, text="Legs Down",
    command=lambda: send("legs_down"), **button_style
)
legs_down_step = tk.Button(
    leg_controls, text="Step Down",
    command=lambda: send("legs_down_step"), **button_style
)

legs_up_button.grid(row=0, column=0, padx=5, pady=3, sticky="ew")
legs_up_step.grid(row=0, column=1, padx=5, pady=3, sticky="ew")
legs_down_button.grid(row=1, column=0, padx=5, pady=3, sticky="ew")
legs_down_step.grid(row=1, column=1, padx=5, pady=3, sticky="ew")

# Camera
video_button = tk.Button(
    root, text="Show Camera",
    command=lambda: toggle_video(), **button_style
)
video_button.pack(pady=(0, 8))

# Random Data
data = tk.Label(root, text="Random: ")
data.pack()

# Fly to Altitude
hover1meter = tk.Button(root, text="Hover 80cm", command=lambda: (send("Bhover800"), reachedHoverHeight.config(text="Reached Hover Height: ")))
hover1meter.pack()

# Fly forward
forward1meter = tk.Button(root, text="Forward 100cm", command=lambda: (send("Bdistance100"), reachedDistance.config(text="Reached Distance: ")))
forward1meter.pack()

# Land
landButton = tk.Button(root, text="Land", command=lambda: (send("Bland"), landed.config(text="Landed: ")))
landButton.pack()

# Labels
reachedHoverHeight = tk.Label(root, text="Reached Hover Thro: ")
reachedHoverHeight.pack()

landed = tk.Label(root, text="Landed: ")
landed.pack()

reachedDistance = tk.Label(root, text="Reached Distance: ")
reachedDistance.pack()


video_label = tk.Label(root, text="Connecting to camera...")
video_label.pack_forget()

# PID Gains
tune_defaults = {
    "hoverThro": 0.3, "kp_hover": 0.0003, "ki_hover": 0, "kd_hover": 0.0001,
    "B_hover": 0.2, "hoverHeightRamp": 150, "landHeightRamp": 100, "hoverThroRamp": 0.2,
    "kp_distance": 0.1, "ki_distance": 0, "kd_distance": 0.15,
    "hoverDistanceRamp": 10, "distanceTolerance": 10, "landedHeight": 100
}

tune_frame = tk.Frame(root)
tune_frame.pack(pady=(0, 8))

def send_tune(name, entry):
    try:
        value = float(entry.get())
    except ValueError:
        error(f"{name} MUST BE A NUMBER.")
        return
    if not (-1e9 < value < 1e9): #also blocks nan and inf
        error(f"{name} IS NOT A VALID NUMBER.")
        return
    error()
    send(f"T{name}:{value}")

for i, (name, default) in enumerate(tune_defaults.items()):
    row = i // 2
    col = (i % 2) * 3
    tk.Label(tune_frame, text=name).grid(row=row, column=col, padx=5, pady=2, sticky="e")
    entry = tk.Entry(tune_frame, width=8)
    entry.insert(0, str(default))
    entry.grid(row=row, column=col + 1, padx=2, pady=2)
    tk.Button(
        tune_frame, text="Set",
        command=lambda n=name, e=entry: send_tune(n, e)
    ).grid(row=row, column=col + 2, padx=(2, 15), pady=2)


# Video Frames
video_frames = queue.Queue(maxsize=1)
video_stop = threading.Event()

#Functions
def connect_pi():
    global pi_socket, pi_connected
    if pi_socket is None:
        try:
            pi_socket = socket.socket()
            pi_socket.settimeout(2)
            pi_socket.connect((pi_ip, 5000))
            pi_socket.settimeout(None)
        except:
            pi_socket = None
            error("CANNOT CONNECT PI.")
        if pi_socket is not None:
                pi_connected = True
                error()
                threading.Thread(target=pi_connection, daemon=True).start()
                threading.Thread(target=ping, daemon=True).start()
                threading.Thread(target=receive_video, daemon=True).start()

def pi_connection():
    global pi_socket
    buf = ""
    while pi_socket is not None:
        try:
            chunk = pi_socket.recv(1024)
            if not chunk: 
                close_socket()
                break
            buf += chunk.decode()
            while "\n" in buf:
                line, buf = buf.split("\n", 1)
                cmd = line.strip()
                if cmd:
                    run_command(cmd)
        except:
            close_socket()
            break

def run_command(command):
    global pong_response, rc_connected, authority
    if command == "pong":
        pong_response = True
    elif command == "motors_on":
        authority = "Teensy"
    elif command == "motors_off":
        authority = "None"
    elif command == "ReachedHoverHeight":
        root.after(0, lambda: reachedHoverHeight.config(text="Reached Hover Height: ✅"))
    elif command == "Landed":
        root.after(0, lambda: landed.config(text="Landed: ✅"))
    elif command == "ReachedDistance":
        root.after(0, lambda: reachedDistance.config(text="Reached Distance: ✅"))

    else:
        root.after(0, lambda c=command: data.config(text=f"Random: {c}"))

def ping():
    global pi_socket, pong_response, pi_connected
    while True:
        if pi_socket is not None:
            try:
                pong_response = False
                pi_socket.sendall(b"connected\n")
                time.sleep(1)
            except:
                close_socket()
                break
            if pong_response == True:
                pi_connected = True
            elif pong_response == False:
                close_socket()
                pi_socket = None
        else: break

def close_socket():
    global pi_socket, pi_connected
    with socket_lock:
        pi_connected = False
        if pi_socket is not None:
            pi_socket.close()
            pi_socket = None

def claim_authority():
    global pi_connected, authority
    if pi_connected == True and authority == "None":
        authority = "Mac"
        error()
    else:
        error("CANNOT CLAIM AUTHORITY.")


def send(command):
    global pi_socket, common_commands
    if pi_socket is not None:
        try:
            if command == "abort":
                pi_socket.sendall(b"abort\n")
            elif command in common_commands:
                pi_socket.sendall((command + "\n").encode())
            else:
                pi_socket.sendall((f"{command}\n").encode())
        except:
            close_socket()


def receive_video():
    cap = cv2.VideoCapture()
    try:
        opened = cap.open(
            "tcp://10.42.0.1:8888",
            cv2.CAP_FFMPEG,
            [
                cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 5000,
                cv2.CAP_PROP_READ_TIMEOUT_MSEC, 5000,
            ],
        )
        if not opened:
            print("Could not connect to camera")
            return
        while not video_stop.is_set():
            ok, frame = cap.read()
            if not ok:
                print("Camera stream disconnected")
                break
            # Keep only the newest frame.
            try:
                video_frames.get_nowait()
            except queue.Empty:
                pass
            video_frames.put_nowait(frame)
    finally:
        cap.release()
def update_video():
    try:
        frame = video_frames.get_nowait()
    except queue.Empty:
        pass
    else:
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        photo = ImageTk.PhotoImage(Image.fromarray(rgb))
        video_label.configure(image=photo, text="")
        video_label.image = photo
    if not video_stop.is_set():
        root.after(30, update_video)
def stop_video(event):
    if event.widget is root:
        video_stop.set()

def toggle_video():
    if video_label.winfo_manager():
        video_label.pack_forget()
        video_button.config(text="Show Camera")
    else:
        video_label.pack()
        video_button.config(text="Hide Camera")

def error(text="NONE"):
    error_label.config(text=f"Error: {text}")

root.bind("<Destroy>", stop_video, add="+")
update_video()

root.mainloop()

