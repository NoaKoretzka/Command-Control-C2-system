import socket
from datetime import datetime
from pathlib import Path

class MouseLogger:
    def log_mouse_position(self,sock):
        """
           Handling mouse position,
           We find the file where the code runs and create a new document and file in there.
           After this we use a loop in order to find x and y- the coordinates of the mouse every second, and then we document them
           into the file.

        """
        folder_name = "mouse_cordinates"
        file_name = "mouse_log.txt"

        # מוצא את התיקייה שבה הקובץ רץ (ליד קובץ הקוד)
        base_dir = Path(__file__).resolve().parent

        # יוצר תיקייה אם לא קיימת
        save_dir = base_dir / folder_name
        save_dir.mkdir(parents=True, exist_ok=True)

        # יוצר נתיב מלא לקובץ
        file_path = save_dir / file_name
        cordinate_file = open(file_path, "a", buffering=1)
        try:
            while True:
                message = sock.recv(1024).decode()
                place_x = message.find("X")
                cordinates_only = message[place_x:]
                now = datetime.now()
                cordinate_file.write(f"[{now}],Position: ({cordinates_only})\n")
        except ConnectionResetError:
            print("\nOne of the parties closed, the connection ended.")


    def start_sock(self):
        """
           Handling socket job,
           We open a new socket between client_mouse_logger.py and server_mouse_monitor.py

        """
        SERVER_IP = "127.0.0.1"
        SERVER_PORT = 5001

        sock = socket.socket()

        server_address = (SERVER_IP, SERVER_PORT)
        sock.connect(server_address)

        client2 = MouseLogger()
        client2.log_mouse_position(sock)

        sock.close()
