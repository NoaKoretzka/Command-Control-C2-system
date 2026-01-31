# Secure Remote Command & Control (C2) System

## Project Overview
This project is a multi-threaded Remote Administration Tool (RAT) developed as part of the **"Mamriot" Cybersecurity Excellence Program**. It enables secure remote monitoring and system control through a custom-built client-server architecture.



## Technical Architecture
The system is built with a modular approach, separating the networking logic from the graphical interface:

* **Centralized Server (`server.py`):** Manages incoming connections and orchestrates remote commands.
* **Custom Protocol (`proto.py`):** A lightweight messaging protocol designed for reliable command-parsing and data exchange.
* **Graphical User Interface (`guii.py`):** A Tkinter-based dashboard for intuitive remote management.
* **Monitoring Modules:** Real-time mouse tracking and logging.

## Key Features
- **TCP Socket Communication:** Robust data transfer between client and server.
- **Multi-threading:** Concurrent execution of monitoring tasks and command handling.
- **System Internals:** Remote screen capture, system data retrieval (MAC, IP, Location), and mouse event logging.
- **Data Serialization:** Used `pickle` for complex data structures transmission.

## Technical Stack
- **Language:** Python 3.x
- **Libraries:** Socket, Threading, Tkinter, PyAutoGUI, PIL, Requests.
- **Environment:** Windows/Linux.

---
*Developed by Noa Koretzka and Talya Ohana | Cybersecurity Excellence Project*