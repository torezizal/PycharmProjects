import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import random

# --- Global Data ---
balance = 550.00
login_pin = "1234"
failed_attempts = 0
is_muted = False
remaining_time = 30
logout_timer = None
screen_bg = "#1a1a1a"
screen_fg = "#00ff41"

# --- Window Setup ---
window = tk.Tk()
window.title("Z3 Bank ATM")
window.geometry("450x850")
window.configure(bg="#2c3e50")


# --- UI Helpers & Missing Functions ---

def show_static():
    # Simple flash effect to simulate screen static/glitch
    original_bg = monitor.cget("bg")
    monitor.config(bg="white")
    window.after(50, lambda: monitor.config(bg=original_bg))


def flash_card_slot():
    card_slot.config(highlightbackground="yellow")
    window.after(500, lambda: card_slot.config(highlightbackground="black"))


def security_lockdown():
    for child in window.winfo_children():
        child.destroy()
    window.configure(bg="red")
    tk.Label(window, text="TERMINAL LOCKED\nSECURITY BREACH", fg="white", bg="red", font="Courier 30 bold").pack(
        expand=True)
    play_beep()


def animate_receipt():
    # Visual feedback for printing
    printer_slot.config(bg="#ecf0f1")
    window.after(1000, lambda: printer_slot.config(bg="#1a1a1a"))
    messagebox.showinfo("Printer", "Receipt printed successfully.")


def server_handshake():
    # Simulate a loading screen
    pin_label.config(text="AUTHENTICATING...")
    window.after(1500, show_main_menu)


def reset_timer():
    global remaining_time
    remaining_time = 30


# --- Hardware Visuals ---

def build_hardware():
    global cam_led, printer_slot, card_slot
    cam_frame = tk.Frame(window, bg="#1a1a1a", height=35, width=60, bd=2, relief="raised")
    cam_frame.pack(pady=(15, 0))
    cam_led = tk.Label(cam_frame, bg="red", width=1)
    cam_led.place(relx=0.5, rely=0.7, anchor="center")

    printer_slot = tk.Frame(window, bg="#1a1a1a", height=10, width=130, bd=2, relief="sunken")
    printer_slot.pack(pady=(10, 0))

    card_slot = tk.Frame(window, bg="#1a1a1a", height=12, width=150, bd=2, relief="sunken", highlightthickness=2)
    card_slot.pack(pady=(10, 0))


def blink_camera(state=True):
    color = "red" if state else "#1a1a1a"
    if cam_led.winfo_exists():
        cam_led.config(bg=color)
        window.after(800, lambda: blink_camera(not state))


def play_beep():
    if not is_muted: window.bell()


def play_chirp():
    if not is_muted:
        window.bell()


# --- Core Logic ---

def animate_balance(target):
    global balance
    if abs(balance - target) > 0.1:
        balance += 1.0 if target > balance else -1.0
        update_ui()
        window.after(10, lambda: animate_balance(target))
    else:
        balance = target
        update_ui()
        play_beep()


def withdraw():
    amt = simpledialog.askfloat("Withdraw", "Amount:")
    if amt and amt + 2.50 <= balance:
        animate_balance(balance - (amt + 2.50))
        window.after(1000, animate_receipt)
    else:
        messagebox.showerror("Error", "Insufficient Funds")


def add_cash():
    amt = simpledialog.askfloat("Deposit", "Insert Cash:")
    if amt: animate_balance(balance + amt)


def update_ui():
    if 'bal_lbl' in globals() and bal_lbl.winfo_exists():
        bal_lbl.config(text=f"BAL: ${balance:,.2f}", fg="#2ecc71" if balance > 50 else "#e74c3c")


def show_main_menu():
    global menu_frame, bal_lbl
    login_frame.pack_forget()
    menu_frame = tk.Frame(window, bg=screen_bg, bd=10, relief="sunken")
    menu_frame.pack(pady=20, padx=30, fill="both", expand=True)

    tk.Label(menu_frame, text="Z3 TERMINAL", bg=screen_bg, fg=screen_fg, font='Courier 14 bold').pack(pady=10)
    bal_lbl = tk.Label(menu_frame, text="", bg=screen_bg, font='Courier 20 bold')
    bal_lbl.pack(pady=10)
    update_ui()

    for t, c in [("ADD CASH", add_cash), ("WITHDRAW", withdraw), ("LOGOUT", restart_app)]:
        tk.Button(menu_frame, text=t, command=c, bg="#ecf0f1", font='Courier 12 bold', width=18).pack(pady=5)


def restart_app():
    if 'menu_frame' in globals(): menu_frame.destroy()
    login_frame.pack(fill="both", expand=True)
    pin_label.config(text="> INSERT PIN <")
    entry.delete(0, tk.END)


# --- Boot & Setup ---
build_hardware()

login_frame = tk.Frame(window, bg="#2c3e50")
login_frame.pack(fill="both", expand=True)

monitor = tk.Frame(login_frame, bg=screen_bg, bd=8, relief="sunken", height=150)
monitor.pack(pady=20, padx=30, fill="x")
monitor.pack_propagate(False)

pin_label = tk.Label(monitor, text="> INSERT PIN <", bg=screen_bg, fg=screen_fg, font='Courier 18 bold')
pin_label.pack(expand=True)

entry = tk.Entry(login_frame, show="*", justify="center", font="Arial 20", bg="#34495e", fg="white", bd=0)
entry.pack(pady=10)

keypad = tk.Frame(login_frame, bg="#95a5a6", bd=5, relief="raised")
keypad.pack(pady=10)


def kp_press(v):
    show_static()
    play_chirp()
    if v == "CLR":
        entry.delete(0, tk.END)
    elif v == "ENT":
        if entry.get() == login_pin:
            server_handshake()
        else:
            global failed_attempts
            failed_attempts += 1
            entry.delete(0, tk.END)
            if failed_attempts >= 3: security_lockdown()
    elif len(entry.get()) < 4:
        entry.insert(tk.END, v)


btns = ['1', '2', '3', '4', '5', '6', '7', '8', '9', 'CLR', '0', 'ENT']
r, c = 0, 0
for b in btns:
    tk.Button(keypad, text=b, width=6, height=2, font='Arial 12 bold', command=lambda x=b: kp_press(x)).grid(row=r,
                                                                                                             column=c,
                                                                                                             padx=4,
                                                                                                             pady=4)
    c += 1
    if c > 2: c, r = 0, r + 1

blink_camera()
window.mainloop()
