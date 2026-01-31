import socket
import sys
import base64
import numpy as np
import cv2
from guii import TheGUI
from proto import protocol
import re
import threading
from client_mouse_logger import MouseLogger
import datetime
from pathlib import Path
import os
import pyautogui
import time
import pickle


# class RemoteControlClient:
class RemoteControlClient:
    # defines a class named RemoteControlClient
    def checking_order(self, the_order, sock, gui):
        if the_order[0] == "echo":
            self.handle_echo_response(the_order[1], sock)
        elif the_order[0] == "screenshot":
            self.handle_screenshot(sock, the_order[0])
        elif the_order[0] == "mouse":
            self.handle_mouse(sock, the_order[1])
        elif the_order[0] == "streaming":
            self.handle_streaming(sock)
        elif the_order[0] == "mouse full movement":
            self.mouse_full_control(sock, the_order[0])
        elif the_order[0] == "data":
            self.data(sock, the_order[0], gui)
        else:
            print("Unknown order:", the_order)

    def handle_echo_response(self, the_order, sock):
        proto_for_server = protocol.create_msg("200", the_order)
        sock.sendall(proto_for_server.encode())
        response = sock.recv(1024).decode()
        print("Server response:", response)

    def handle_screenshot(self, sock, the_order):
        proto_for_server = protocol.create_msg("400", the_order)
        sock.sendall(proto_for_server.encode())
        try:
            srvr_response = sock.recv(10_000_000).decode()
            photo_b64 = srvr_response.split("#400#", 1)[1]
            img_bytes = base64.b64decode(photo_b64)

            now = datetime.datetime.now()
            formatted = now.strftime("%Y-%m-%d_%H-%M-%S")
            directory = os.getcwd()
            current_dir = directory + "/screenshot"
            save_dir = Path(current_dir)
            save_dir.mkdir(parents=True, exist_ok=True)
            save_path = save_dir / f"{formatted}.png"

            with open(save_path, "wb") as f:
                f.write(img_bytes)

            print(f"Screenshot saved at: {save_path}")
            protocol.get_msg(100)
        except Exception as e:
            print("Error:", e)
            protocol.get_msg(404)

    def handle_mouse(self, sock, parameters):
        proto_for_server = protocol.create_msg("900", f"{int(parameters[0])},{int(parameters[1])}")
        sock.sendall(proto_for_server.encode())
        response = sock.recv(1024).decode()
        print("Mouse moved response:", response)

    def mouse_full_control(self, sock, the_order):
        try:
            print("inside mouse full control")
            start_msg = "mouse full movement"
            sock.sendall(start_msg.encode())

            while True:
                x, y = pyautogui.position()
                message = f"Mouse_Pos X={x}, Y={y}"
                sock.sendall(message.encode())
                time.sleep(0.3)
        except ConnectionResetError:
            print("\nOne of the parties closed, the connection ended.")

    def _b64_to_frame(self, b64s):
        s = b64s.strip().replace('-', '+').replace('_', '/')
        s = re.sub(r'[^A-Za-z0-9+/=]', '', s)
        s += '=' * ((4 - len(s) % 4) % 4)
        try:
            arr = np.frombuffer(base64.b64decode(s), np.uint8)
            frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)
            return frame
        except Exception:
            return None

    def handle_streaming(self, sock):
        proto_for_server = protocol.create_msg("400", "streaming")
        sock.sendall(proto_for_server.encode())
        print("Streaming request sent to server.")

        TOKEN = b"#400#"
        END_TOKEN = b"#END#"
        buf = bytearray()
        cv2.namedWindow("Stream", cv2.WINDOW_NORMAL)
        target_size = None
        done = False

        sock.settimeout(2.0)

        start_time = time.time()
        STREAM_TIME = 10
        while not done:
            if time.time() - start_time >= STREAM_TIME:
                done = True
                break

            try:
                chunk = sock.recv(1 << 16)
            except socket.timeout:
                continue
            if not chunk:
                break

            endpos = chunk.find(END_TOKEN)
            if endpos != -1:
                buf.extend(chunk[:endpos])
                done = True
            else:
                buf.extend(chunk)

            start = 0
            while True:
                i = buf.find(TOKEN, start)
                if i == -1:
                    if start:
                        del buf[:start]
                    break
                j = buf.find(TOKEN, i + len(TOKEN))
                if j == -1:
                    if i:
                        del buf[:i]
                    break
                if time.time() - start_time >= 5:
                    break
                payload = bytes(buf[i + len(TOKEN):j])
                start = j
                b64 = payload.decode('utf-8', errors='ignore')
                frame = self._b64_to_frame(b64)
                if frame is None:
                    continue

                h, w = frame.shape[:2]
                if target_size is None:
                    target_size = (w, h)
                    cv2.resizeWindow("Stream", *target_size)
                elif (w, h) != target_size:
                    frame = cv2.resize(frame, target_size)

                cv2.imshow("Stream", frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    done = True
                    break

            if start:
                del buf[:start]

        # ✅ CHANGE #3: tell server to stop streaming (so it won't keep sending frames)
        try:
            sock.sendall(b"#STOP_STREAM#")
        except OSError:
            pass

        cv2.destroyAllWindows()
        success_msg = protocol.get_msg("100")
        sock.sendall(success_msg.encode())
        print("Finished receiving stream. Sent success message to server.")

    def data(self, sock, the_order, gui):
        proto_for_server = protocol.create_msg("700", the_order)
        sock.sendall(proto_for_server.encode())

        length_bytes = sock.recv(4)
        if not length_bytes:
            raise Exception("you didn't get")
        length = int.from_bytes(length_bytes, 'big')

        data = b''
        while len(data) < length:
            packet = sock.recv(4096)
            if not packet:
                break
            data += packet

        original_data = pickle.loads(data)
        print(original_data)

        gui.show_data(data)


def main():
    SERVER_IP = "127.0.0.1"
    print("waiting for server msg")
    SERVER_PORT = 5000
    show_client_monitor = MouseLogger()
    trd = threading.Thread(target=show_client_monitor.start_sock)
    trd.start()

    try:
        while True:
            sock = socket.socket()
            sock.connect((SERVER_IP, SERVER_PORT))
            print("good connections")
            gui = TheGUI()
            the_order = gui.order_info()
            print(the_order)

            if the_order[0] and the_order[0].strip().lower() == "stop":
                sock.sendall(the_order.encode())
                sock.close()
                break

            client = RemoteControlClient()
            client.checking_order(the_order, sock, gui)

            sock.close()

    except KeyboardInterrupt:
        print("\nConnection ended by user.")
    finally:
        print("Program ended successfully!")
        sys.exit(0)


if __name__ == "__main__":
    main()