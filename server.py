import socket
from PIL import ImageGrab
from proto import protocol
import io
import base64
import threading
import pyautogui
import time
import socket as _socket
import socket
import requests
from datetime import datetime
import uuid
import pickle

import tkinter as tk
from server_mouse_monitor import MouseMonitor


# class RemoteControlServer:
class RemoteControlServer:
    # defines a class named RemoteControlServer
    def handle_request(self, conv_sock):
        """
           Handling different requests, for each order we will match it's own method

        """
        message = conv_sock.recv(1024).decode()
        words = message.split()
        if "echo" in message:
            rest = words[1:]
            rest_message = " ".join(rest)
            self.echo(rest_message, conv_sock)
        elif "screenshot" in message:
            self.handle_screenshot(conv_sock)
        elif "#900#" in message:
            self.handle_mouse_move(conv_sock, message)
        elif "streaming" in message:
            self.streaming(conv_sock)
        elif "data" in message:
            print("it is!")
            self.data(conv_sock)
        elif "mouse full movement" in message:
            self.full_movement_mouse(conv_sock)
        else:
            print("ERROR - There is no order in the message, try again. or One of the parties closed, the connection ended.")

    def echo(self, message, conv_sock):
        """
           Handling "echo" request,
           if echo returns empthy- a protocol order will be sent to the client without printing anything
           if echo returns with a string-the string will be printed and a confirmation protocol message will be sent to the client

        """
        if message == "":
            type_of_order = "200"
            protocoll = protocol.get_msg(type_of_order)
            print(protocoll)
            conv_sock.send(protocoll.encode())
        else:
            print(message)
            root = tk.Tk()
            root.title("Echo Message")
            root.config(bg="#c9c2e9")

            tk.Label(root, text=message, font=("Segoe UI", 14), bg="#c9c2e9").pack(padx=40, pady=40)
            tk.Button(root, text="Close", command=root.destroy, font=("Segoe UI", 12)).pack(pady=10)
            root.mainloop()
            type_of_order = "100"
            protocoll = protocol.get_msg(type_of_order)
            conv_sock.send(protocoll.encode())

    def handle_screenshot(self, conv_sock):
        """
           Handling screenshot request,
           A screenshot is created, after this we convert the img to bytes and send it by using the protocol to the client

        """
        screenshot = ImageGrab.grab()

        buffer = io.BytesIO()
        screenshot.save(buffer, format="PNG")
        img_bytes = buffer.getvalue()

        img_base64 = base64.b64encode(img_bytes).decode()

        print("Screenshot request is being sent now.")
        type_of_order = "400"
        protocoll = protocol.create_msg(type_of_order, img_base64)

        # ✅ CHANGE #1: sendall instead of send
        conv_sock.sendall(protocoll.encode())

    def handle_mouse_move(self, conv_sock, message):
        """
           Handling mouse movement request,
           the server receives the desirable mouse coordinates from the client.
           It takes the coordinates and use the order "moveto" from the "pyautogui" library in order to switch
           the place of the mouse.
           After doing this, the server sends to the client a succession message
           If any problem happens, an error message will be printed

        """
        try:
            coords = message.split("#900#", 1)[1]
            x_str, y_str = coords.split(",")
            x, y = int(x_str), int(y_str)
            pyautogui.moveTo(x, y)
            type_of_order = "100"
            protocoll = protocol.get_msg(type_of_order)
            conv_sock.send(protocoll.encode())
            print(f"Mouse moved to ({x}, {y})")
        except Exception as e:
            print("Error handling mouse move:", e)

    def full_movement_mouse(self, conv_sock):
        try:
            print("inside full mouse movement")
            while True:
                message = conv_sock.recv(1024).decode()
                print("the message ", message)
                place_x = message.find("X")
                cordinates_only = message[place_x:]
                str_list = cordinates_only.split(",")
                x_str = str_list[0]
                x_str_index = x_str.index("=")
                x_str_final = x_str[x_str_index + 1:]
                y_str = str_list[1]
                y_str_index = y_str.index("=")
                y_str_final = y_str[y_str_index + 1:]

                x, y = int(x_str_final), int(y_str_final)
                pyautogui.moveTo(x, y)

        except ConnectionResetError:
            print("\nOne of the parties closed, the connection ended.")

    def streaming(self, conv_sock):
        """
           Handling streaming request,
           There is a loop which sends 50 screenshot pictures every minute to the client
           The loop calls to the method "handle_screenshot", by doing this a screenshot will be pictured
           after this i increase the index number of the loop so the loop will run only for one minute.
           After all the pictures were sent to the client the streaming close

        """
        list_of_i = [0]
        rn = list_of_i[-1]
        pic_per_sec = 50
        running_time_per_sec = 60
        num_of_pic = pic_per_sec * running_time_per_sec

        # ✅ CHANGE #2: stop token + handle disconnect so server won't crash
        for i in range(num_of_pic):
            # listen for a stop request from client (non-blocking)
            try:
                conv_sock.setblocking(False)
                try:
                    ctrl = conv_sock.recv(1024)
                    if ctrl and b"#STOP_STREAM#" in ctrl:
                        print("Client asked to stop streaming.")
                        break
                except BlockingIOError:
                    pass
            finally:
                conv_sock.setblocking(True)

            # send next frame
            try:
                self.handle_screenshot(conv_sock)
            except (ConnectionResetError, BrokenPipeError, OSError) as e:
                print("Client disconnected during streaming:", e)
                break

            rn += 1
            list_of_i.append(rn)
            time.sleep(0.02)

        conv_sock.send(b"#END#")

        conv_sock.settimeout(5)
        try:
            msg = conv_sock.recv(1024).decode(errors="ignore")
            print(msg)
        except _socket.timeout:
            print("No confirmation from client within 5s")

    def data(self, conv_sock):
        hostname = socket.gethostname()  # user name
        print(hostname)

        ip_addr_personally = socket.gethostbyname(hostname)  # ip addr personally
        print(ip_addr_personally)
        ip_addr_externally = requests.get("https://api.ipify.org").text  # ip addr externally
        url = f"http://ip-api.com/json/{ip_addr_externally}"
        response = requests.get(url)
        data = response.json()
        country = data['country']  # name of the country
        city = data['city']  # name of the city
        print(country, city)

        now = datetime.now()
        date = now.strftime("%d/%m/%Y")
        time_ = now.strftime("%H:%M:%S")

        mac_num = uuid.getnode()
        mac_addr = ':'.join(f'{(mac_num >> i) & 0xff:02x}' for i in range(40, -1, -8))

        print(mac_addr)
        the_data = [hostname, ip_addr_personally, ip_addr_externally, country, city, date, time_, mac_addr]
        print(the_data)

        pickled_data = pickle.dumps(the_data)

        # שולחים תחילה את אורך ההודעה כ-4 בייטים
        conv_sock.sendall(len(pickled_data).to_bytes(4, byteorder='big'))

        # שולחים את המידע עצמו
        conv_sock.sendall(pickled_data)


def main():
    show_server_logger = MouseMonitor()
    trd = threading.Thread(target=show_server_logger.open_socket)
    trd.start()

    LISTEN_PORT = 5000
    while True:
        listening_sock = socket.socket()
        server_address = ('', LISTEN_PORT)
        listening_sock.bind(server_address)
        listening_sock.listen(1)
        conv_sock, client_address = listening_sock.accept()
        print("connection sucess")

        server = RemoteControlServer()
        server.handle_request(conv_sock)

        conv_sock.close()
        listening_sock.close()


if __name__ == '__main__':
    main()