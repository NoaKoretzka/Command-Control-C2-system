import pyautogui
import time
import socket

class MouseMonitor:
    def checking_position(self,conv_sock):
        try:
            while True:
                x, y = pyautogui.position() #מוצא את הקורדינאטות
                message = f"Mouse_Pos X= {x}, Y= {y}" #מדפיס את הקורדינאטות
                conv_sock.sendall(message.encode())
                time.sleep(0.02)  #ממתין שנייה אחת
        except ConnectionResetError:
            print("\nOne of the parties closed, the connection ended.")

    def open_socket(self):
        LISTEN_PORT = 5001

        listening_sock = socket.socket()

        server_address = ('', LISTEN_PORT)
        listening_sock.bind(server_address)

        listening_sock.listen(1)

        conv_sock, client_address = listening_sock.accept()

        server2 = MouseMonitor()
        server2.checking_position(conv_sock)

        conv_sock.close()
        listening_sock.close()
