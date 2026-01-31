
import tkinter as tk
from tkinter import ttk
# imports the tkinter library and aliases it as tk (used for creating the GUI)
from tkinter import messagebox
# imports the messagebox submodule from tkinter (used for displaying standard dialog boxes, though not used in the final methods)
from PIL import Image, ImageTk, Image
# imports Image and ImageTk from the Pillow library (PIL Fork) for handling and displaying images in tkinter
from pathlib import Path
# imports the Path class from the pathlib module (used for working with filesystem paths, though not used in the final methods)
import shutil
# imports the shutil module (used for high-level file operations, though not used in the final methods)
import os
# imports the os module (used for interacting with the operating system, like getting the current directory)
import pickle


class TheGUI:
# defines the main class for the graphical user interface

    """

    """
    # docstring for the class (currently empty)
    APP_BG = "#c9c2e9"
    # defines a constant for the main application background color (a light purple hex value)
    CARD_BG = "#cdbef1"
    # defines a constant for the background color of the first card
    CARD_BG2 = "#cdbef1"
    # defines a constant for the background color of the second card
    CARD_BG3 = "#cdbef1"
    # defines a constant for the background color of the third card
    CARD_BG4 = "#cdbef1"

    CARD_BG5 = "#cdbef1"

# defines a constant for the background color of the fourth card
    CARD_BG_HOVER_OFFSET = 8
    # defines a constant for the color offset used to lighten the card color on hover
    DIRECTORY = os.getcwd()
    # defines a class constant storing the current working directory

    TITLE_TEXT = "The GUI interface"
    # defines the main title text
    SUBTITLE_TEXT = "BY NOA AND TALYA"
    # defines the subtitle text


    def __init__(self):
    # the constructor method for the class
        self._order_handler = None
        # initializes a private instance variable to hold parameters/arguments for the selected command
        self._result = None
        # initializes a private instance variable to hold the main command selected (e.g., "echo", "mouse")
        self.directory = os.getcwd()
        # sets an instance variable for the current working directory

        # main window
        self.root = tk.Tk()
        # creates the main Tkinter window object
        self.root.title(self.TITLE_TEXT)
        # sets the title of the main window
        self.root.configure(bg=self.APP_BG)
        # sets the background color of the main window
        # Increased the window size to the requested resolution
        self.root.geometry("1920x1080")
        # sets the initial size of the window
        self.root.minsize(1920, 1080)
        # sets the minimum size of the window

        # Titles (increased font and placement)
        tk.Label(self.root, text=self.TITLE_TEXT, bg=self.APP_BG, fg="#111",
                 font=("Segoe UI", 48, "bold")).place(x=60, y=40)
        # creates and places the main title label with a large, bold font
        tk.Label(self.root, text=self.SUBTITLE_TEXT, bg=self.APP_BG, fg="#111",
                 font=("Segoe UI", 20)).place(x=90, y=150)
        # creates and places the subtitle label

        # Cards wrapper - position adapted for large resolution
        wrap = tk.Frame(self.root, bg=self.APP_BG)
        # creates a Tkinter Frame to hold the cards, using the app background color
        wrap.place(x=360, y=220)
        # places the wrapper frame at a specific location on the main window

        # Defining the cards
        cardspecs = [
            (self.CARD_BG,  self.directory + r"\Gui_Pictures_Icones\mouse_pic.png" , "mouse", lambda: self.choose_mouse_action()),
            # Card 1 specification: background, icon path, text, and command (callback to choose mouse action)
            (self.CARD_BG2, self.directory + r"\Gui_Pictures_Icones\screenshot_photo.jpeg", "screenshot", lambda: self.do_screenshot()),
            # Card 2 specification: screenshot command
            (self.CARD_BG3, self.directory + r"\Gui_Pictures_Icones\streaming_photo.jpeg", "streaming", lambda: self.do_streaming()),
            # Card 3 specification: streaming command
            (self.CARD_BG4, self.directory + r"\Gui_Pictures_Icones\echo_photo.jpeg", "echo", lambda: self.do_echo()),
            # Card 4 specification: echo command
        ]

        # Increased the size of the cards and the padding so they look good on 1920x1080
        for i, (bg, icon, text, cb) in enumerate(cardspecs):
        # iterates through the list of card specifications
            card = self.IconCard(
                master=wrap, width=300, height=300, bg=bg,
                # creates an instance of the custom IconCard class with size 300x300 and specific background
                icon_path=icon, text=text, command=cb, app_bg=self.APP_BG,
                hover_offset=self.CARD_BG_HOVER_OFFSET, lighten_fn=self.lighten
            )
            r, c = divmod(i, 2)
            # calculates the grid row (r) and column (c) for the card (2 cards per row)
            card.grid(row=r, column=c, padx=50, pady=50)
            # places the card within the 'wrap' frame using the grid layout manager with padding

        # === NEW: "data" card on the right side ===
        data_icon_path = self.directory + r"\Gui_Pictures_Icones\data_photo.png"  # ודאי שזה השם הנכון

        # שמים את הכרטיס על ה-root ולא בתוך wrap
        self.data_card = self.IconCard(
            master=self.root,  # <<< שימי לב: self.root במקום wrap
            width=300,
            height=300,
            bg=self.CARD_BG5,
            icon_path=data_icon_path,
            text="data",
            command=self.do_data,
            app_bg=self.APP_BG,
            hover_offset=self.CARD_BG_HOVER_OFFSET,
            lighten_fn=self.lighten
        )

        # מיקום ידני ששם את הכרטיס בצד ימין, בערך בגובה של screenshot/echo
        self.data_card.place(x=1200, y=300)
        # === END NEW: "data" card ===



# =====================================================
        # ⭐⭐ STOP button in the middle – according to the image you provided ⭐⭐
        # =====================================================

        # Increased the stop_icon size to fit the card size at the new resolution
        stop_size = 115
        # defines the size for the stop icon image
        dir = self.directory + r"\Gui_Pictures_Icones\stop_circle.png"
        # constructs the path to the stop icon image
        img = Image.open(dir).convert("RGBA")
        # opens the stop icon image and converts it to RGBA format (for transparency)
        img = img.resize((stop_size, stop_size), Image.LANCZOS)
        # resizes the image using the LANCZOS filter for quality
        self.stop_img = ImageTk.PhotoImage(img)
        # converts the PIL image to a Tkinter PhotoImage object (must store a reference to prevent garbage collection)

        # Transparent button with the icon
        self.stop_button = tk.Button(
            wrap,
            # master is the 'wrap' frame
            image=self.stop_img,
            # sets the image for the button
            bg=self.APP_BG,
            # sets the background color to the app background
            activebackground=self.APP_BG,
            # sets the background color when the button is active (pressed)
            bd=0,
            # sets the border width to 0
            highlightthickness=0,
            # removes the focus highlight border
            command=self.do_stop
            # sets the callback function when the button is clicked
        )

        # Center of the 2x2 grid (calculation for the new sizes):
        # 2*300 (card width) + 2*50 (padding) = 700 → Center = 350
        center = 350
        # calculates the center coordinate within the 2x2 grid wrapper

        self.stop_button.place(
            x=center - stop_size // 2,
            # places the button horizontally, centered around 'center'
            y=center - stop_size // 2
            # places the button vertically, centered around 'center'
        )
        # Stop text under the icon – slightly increased font size
        self.stop_label = tk.Label(
            wrap,
            # master is the 'wrap' frame
            text="stop",
            # sets the text content
            bg=self.APP_BG,
            fg="#FFFFFF",
            # sets the foreground (text) color to white
            font=("Segoe UI", 14)
            # sets the font
        )
        self.stop_label.place(
            x=center - 20,
            # places the label horizontally near the center
            y=center + stop_size // 2 + 6
            # places the label vertically below the stop icon
        )

        # =====================================================

    # Running the GUI
    def run(self):
    # defines the method to start the GUI main loop
        self.root.mainloop()
        # starts the Tkinter event loop, which waits for user interaction

    # Returns the command chosen by the user
    def order_info(self):
    # defines the method used by the main client code to retrieve the selected command
        self._result = None
        # resets the value of "_result"
        self.run()
        # runs the GUI (this blocks until a command button calls root.destroy())
        if self._result == "mouse":
        # checks if the selected command was "mouse"
            return [self._result, self._order_handler]
            # returns a list containing the command and its handler/parameters (coordinates)
        elif self._result == "echo":
        # checks if the selected command was "echo"
            return [self._result, self._order_handler]
            # returns a list containing the command and its handler/parameters (the full echo command string)
        return [self._result, None]
        # for other commands (screenshot, streaming, stop, full mouse movement), returns the command and None for parameters

    def choose_mouse_action(self):
    # handles the click on the main 'mouse' card, opening a selection window
        top = tk.Toplevel(self.root)
        # creates a new Toplevel window (a child window)
        top.title("Choose mouse action")
        # sets the title of the Toplevel window
        top.config(bg=self.APP_BG)
        # sets the background color

        tk.Label(top, text="type mouse or mouse full movement",
                 bg=self.APP_BG, font=("Segoe UI", 14)).pack(pady=8)
        # creates a prompt label

        decision_window = tk.Entry(top, font=("Segoe UI", 14))
        # creates an entry field for the user to type the action
        decision_window.pack(padx=16, pady=12)

        def on_ok_clicked():
        # defines the callback function when the OK button is clicked
            decision = decision_window.get()
            # gets the text entered by the user
            if decision == "mouse":
                self.do_mouse_action()
                # calls the function to prompt for coordinates
            elif decision == "mouse full movement":
                self.do_full_mouse_movement()
                # calls the function to trigger full mouse movement
            else:
                print("Invalid input")
                # prints an error for invalid input

        tk.Button(top, text="OK", font=("Segoe UI", 12),
                  command=on_ok_clicked).pack(pady=10)
        # creates and packs the OK button

    # Button examples
    def do_mouse_action(self):
    # handles the action for specific mouse coordinate movement
        top = tk.Toplevel(self.root)
        # creates a Toplevel window
        top.title("Mouse")
        top.config(bg=self.APP_BG)

        tk.Label(top, text="type X coordinate", bg=self.APP_BG, font=("Segoe UI", 14)).pack(pady=8)
        # creates a label for X coordinate input
        entry_X = tk.Entry(top, font=("Segoe UI", 14))
        # creates an entry field for X coordinate
        entry_X.pack(padx=16, pady=12)

        tk.Label(top, text="type Y coordinate", bg=self.APP_BG, font=("Segoe UI", 14)).pack(pady=8)
        # creates a label for Y coordinate input
        entry_Y = tk.Entry(top, font=("Segoe UI", 14))
        # creates an entry field for Y coordinate
        entry_Y.pack(padx=16, pady=12)

        def on_ok():
        # defines the callback function when the final OK button is clicked
            coordinate_X = entry_X.get()
            # retrieves the X coordinate string
            coordinate_Y = entry_Y.get()
            # retrieves the Y coordinate string
            self._order_handler = [coordinate_X, coordinate_Y]
            # stores the coordinates as a list in the handler
            self._result = "mouse"
            # sets the main command result
            top.destroy()
            # closes the coordinate input window
            self.root.destroy()
            # closes the main GUI window (ending the mainloop)

        tk.Button(top, text="OK", command=on_ok, font=("Segoe UI", 12)).pack(pady=10)
        # creates and packs the final OK button

    def do_screenshot(self):
    # handles the screenshot command
        self._result = "screenshot"
        # sets the main command result
        self.root.destroy()
        # closes the main GUI window

    def do_streaming(self):
    # handles the streaming command
        self._result = "streaming"
        # sets the main command result
        self.root.destroy()
        # closes the main GUI window

    def do_echo(self):
    # handles the echo command, opening a window for message input
        self._result = "echo"
        # sets the main command result
        top = tk.Toplevel(self.root)
        # creates a Toplevel window
        top.title("Echo")
        top.config(bg=self.APP_BG)

        entry = tk.Entry(top, font=("Segoe UI", 14))
        # creates an entry field for the echo message
        entry.pack(padx=16, pady=12)

        out = tk.Label(top, text="", bg=self.APP_BG, font=("Segoe UI", 14))
        # creates a label for displaying the echoed text (not used by the client code)
        out.pack(pady=10)

        def echo_it():
        # defines the callback function when the echo button is clicked
            text = entry.get()
            # gets the text entered by the user
            out.config(text=text)
            # updates the local output label (local echo)
            self._order_handler = f"echo {text}"
            # stores the full command string (e.g., "echo hello") in the handler
            top.destroy()
            # closes the input window
            self.root.destroy()
            # closes the main GUI window

        tk.Button(top, text="echo", command=echo_it, font=("Segoe UI", 12)).pack(pady=8)
        # creates and packs the 'echo' button
        entry.bind("<Return>", lambda e: echo_it())
        # binds the Enter keypress to the echo_it function
        entry.focus_set()
        # sets the input focus to the entry field

    def do_stop(self):
    # handles the stop command
        self._result = "stop"
        # sets the main command result
        self.root.destroy()
        # closes the main GUI window

    def do_full_mouse_movement(self):
    # handles the full mouse movement command
        self._result = "mouse full movement"
        # sets the main command result
        self.root.destroy()
        # closes the main GUI window


    def do_data(self):
        self._result = "data"
        self.root.destroy()

    def show_data(self, data):

        data = pickle.loads(data)
        root = tk.Tk()
        root.title("מידע המחשב")
        root.geometry("1920x1080")
        root.configure(bg="#c9c2e9")  # רקע חלון כללי

        # לוח מרכזי גדול
        frame = tk.Frame(root, bg="#a0c4ff", bd=5, relief="ridge")
        frame.place(relx=0.5, rely=0.5, anchor="center", width=1000, height=700)

        # כותרת גדולה
        title = tk.Label(frame, text="💻 Computer Data", bg="#a0c4ff", fg="white",
                         font=("Helvetica", 32, "bold"))
        title.pack(pady=20)

        # מידע מסודר
        labels = [
            ("Username", data[0]),
            ("Private IP", data[1]),
            ("Public IP", data[2]),
            ("Country", data[3]),
            ("City", data[4]),
            ("Date", data[5]),
            ("Time", data[6]),
            ("MAC Address", data[7])
        ]

        for key, value in labels:
            row = tk.Frame(frame, bg="#a0c4ff")
            row.pack(fill="x", padx=30, pady=10)

            tk.Label(row, text=f"{key}:", bg="#a0c4ff", fg="white",
                     font=("Helvetica", 20), width=15, anchor="w").pack(side="left")
            tk.Label(row, text=value, bg="#a0c4ff", fg="white",
                     font=("Helvetica", 20), anchor="w").pack(side="left")

        # כפתור סגירה גדול
        close_btn = tk.Button(frame, text="סגור", command=root.destroy, bg="#ff4c4c", fg="white",
                              font=("Helvetica", 24, "bold"), bd=0, relief="ridge")
        close_btn.pack(pady=30)

        root.mainloop()



    @staticmethod
    def lighten(hex_color: str, offset: int = 8) -> str:
    # defines a static method to slightly lighten a hexadecimal color
        hex_color = hex_color.lstrip('#')
        # removes the '#' from the color string
        r = max(0, min(255, int(hex_color[0:2], 16) + offset))
        # calculates the new red component by adding the offset, clamped between 0 and 255
        g = max(0, min(255, int(hex_color[2:4], 16) + offset))
        # calculates the new green component
        b = max(0, min(255, int(hex_color[4:6], 16) + offset))
        # calculates the new blue component
        return f"#{r:02x}{g:02x}{b:02x}"
        # returns the new color as a 6-digit hexadecimal string prefixed with '#'

    class IconCard(tk.Frame):
    # defines an inner class for creating a stylized, rounded, clickable icon card
        def __init__(self, master, width, height, bg, icon_path, text, command,
                     app_bg, hover_offset, lighten_fn):
            super().__init__(master, bg=app_bg, highlightthickness=0)
            # calls the constructor of the parent tk.Frame, setting its background to the app background
            self.w = width
            self.h = height
            # stores the width and height
            self.base_bg = bg
            # stores the base background color
            self.hover_bg = lighten_fn(bg, hover_offset)
            # calculates and stores the hover background color using the lighten function
            self.command = command
            # stores the command (callback function) to run on click

            self.canvas = tk.Canvas(self, width=width, height=height, bg=app_bg,
                                    highlightthickness=0, bd=0)
            # creates a Tkinter Canvas widget to draw the rounded rectangle and icon/text
            self.canvas.grid(row=0, column=0)
            # places the canvas inside the IconCard frame

            radius = 48
            # sets the radius for the rounded corners
            self.round_rect = self._round_rect(0, 0, width, height, r=radius, fill=self.base_bg)
            # calls the helper method to draw the rounded rectangle on the canvas and stores its ID

            img = Image.open(icon_path).convert("RGBA")
            # opens the icon image
            target = min(width, height) - 120
            # calculates the desired size for the icon (relative to card size)
            img = img.resize((target, target), Image.LANCZOS)
            # resizes the icon image
            self.tk_img = ImageTk.PhotoImage(img)
            # converts the PIL image to Tkinter format
            self.canvas.create_image(width // 2, height // 2 - 12, image=self.tk_img)
            # draws the icon image centered on the canvas
            # Increased the font of the text for each card
            self.canvas.create_text(width // 2, height - 28, text=text, fill="white", font=("Segoe UI", 18))
            # draws the command text below the icon

            self.canvas.bind("<Button-1>", self._on_click)
            # binds the left mouse button click event to the _on_click method
            self.canvas.bind("<Enter>", self._on_enter)
            # binds the mouse entering the canvas area to the _on_enter method (for hover effect)
            self.canvas.bind("<Leave>", self._on_leave)
            # binds the mouse leaving the canvas area to the _on_leave method

        def _round_rect(self, x1, y1, x2, y2, r=20, **kwargs):
        # defines a helper method to draw a rounded rectangle using polygons
            points = [
                x1 + r, y1,
                x2 - r, y1,
                x2, y1,
                x2, y1 + r,
                x2, y2 - r,
                x2, y2,
                x2 - r, y2,
                x1 + r, y2,
                x1, y2,
                x1, y2 - r,
                x1, y1 + r,
                x1, y1
            ]
            # defines the corner points for the polygon approximation of the rounded rectangle
            return self.canvas.create_polygon(points, smooth=True, splinesteps=36, **kwargs)
            # creates the polygon on the canvas, using smoothing for the rounded look

        def _on_enter(self, _):
        # handles the mouse enter event
            self.canvas.itemconfig(self.round_rect, fill=self.hover_bg)
            # changes the fill color of the rounded rectangle to the hover color

        def _on_leave(self, _):
        # handles the mouse leave event
            self.canvas.itemconfig(self.round_rect, fill=self.base_bg)
            # changes the fill color back to the base color

        def _on_click(self, _):
        # handles the mouse click event
            if callable(self.command):
            # checks if the command stored is a callable function
                self.command()
                # executes the command (which triggers the respective action, e.g., do_screenshot)