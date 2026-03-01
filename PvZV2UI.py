import pymem
import pymem.process
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import sys

PROCESS_NAME = "popcapgame1.exe"

class PvZSunEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("PvZ Sun Editor (simple)")
        self.root.geometry("480x380")
        self.root.resizable(False, False)

        self.pm = None
        self.sun_address = None

        self.create_widgets()

    def create_widgets(self):
       
        main_frame = ttk.Frame(self.root, padding="16 12 16 12")
        main_frame.pack(fill=tk.BOTH, expand=True)


        ttk.Label(main_frame, text="Sun address (hex):").grid(row=0, column=0, sticky="w", pady=(0, 4))

        self.addr_entry = ttk.Entry(main_frame, width=18, font=("Consolas", 11))
        self.addr_entry.grid(row=1, column=0, sticky="w", pady=(0, 12))
        self.addr_entry.insert(0, "example: 006A9EC0")

        connect_btn = ttk.Button(main_frame, text="Connect", command=self.connect_to_game)
        connect_btn.grid(row=1, column=1, padx=12, sticky="w")

    
        self.status_var = tk.StringVar(value="Not connected")
        status_label = ttk.Label(main_frame, textvariable=self.status_var, foreground="#555")
        status_label.grid(row=2, column=0, columnspan=2, sticky="w", pady=(0, 16))

        
        ttk.Label(main_frame, text="Current suns:").grid(row=3, column=0, sticky="w")

        self.current_sun_var = tk.StringVar(value="—")
        ttk.Label(main_frame, textvariable=self.current_sun_var, font=("Segoe UI", 14, "bold")).grid(
            row=4, column=0, columnspan=2, sticky="w", pady=(4, 12)
        )

        refresh_btn = ttk.Button(main_frame, text="Refresh", command=self.refresh_sun)
        refresh_btn.grid(row=4, column=1, padx=12, sticky="w")

       
        ttk.Label(main_frame, text="Set suns to:").grid(row=5, column=0, sticky="w", pady=(20, 4))

        self.new_sun_entry = ttk.Entry(main_frame, width=12, font=("Consolas", 12))
        self.new_sun_entry.grid(row=6, column=0, sticky="w")

        set_btn = ttk.Button(main_frame, text="SET", command=self.set_sun)
        set_btn.grid(row=6, column=1, padx=12, sticky="w")

     
        tip_text = (
            "Note: The sun address usually changes every time you restart the game.\n"
            "Use Cheat Engine → Pointer Scan to find a stable pointer chain."
        )
        tip = ttk.Label(self.root,
                        text=tip_text,
                        font=("Segoe UI", 9), foreground="#777", justify="center")
        tip.pack(side=tk.BOTTOM, pady=12, padx=10, fill=tk.X)

    def connect_to_game(self):
        addr_str = self.addr_entry.get().strip().replace("0x", "").replace("`", "")
        if not addr_str:
            messagebox.showwarning("Input error", "Please enter the sun address")
            return

        try:
            self.sun_address = int(addr_str, 16)
        except ValueError:
            messagebox.showerror("Error", "Invalid hex address format")
            return

        def connect_thread():
            try:
                self.pm = pymem.Pymem(PROCESS_NAME)
                self.status_var.set(f"Connected • PID: {self.pm.process_id}")
                self.refresh_sun()
            except pymem.exception.ProcessNotFound:
                self.status_var.set("Game not found — is popcapgame1.exe running?")
            except Exception as e:
                self.status_var.set(f"Attach failed: {str(e)}")

        threading.Thread(target=connect_thread, daemon=True).start()

    def refresh_sun(self):
        if not self.pm or self.sun_address is None:
            self.current_sun_var.set("—")
            self.status_var.set("Not connected or invalid address")
            return

        try:
            value = self.pm.read_int(self.sun_address)
            self.current_sun_var.set(str(value))
            self.status_var.set(f"Read OK • {hex(self.sun_address)}")
        except Exception as e:
            self.current_sun_var.set("Error")
            self.status_var.set(f"Read failed: {str(e)}")

    def set_sun(self):
        if not self.pm or self.sun_address is None:
            messagebox.showwarning("Error", "Not connected to game")
            return

        val_str = self.new_sun_entry.get().strip()
        if not val_str.isdigit():
            messagebox.showwarning("Input error", "Please enter a valid positive number")
            return

        amount = int(val_str)

        try:
            self.pm.write_int(self.sun_address, amount)
            self.status_var.set(f"Set → {amount}")
            self.refresh_sun()  
        except Exception as e:
            messagebox.showerror("Write failed", str(e))
            self.status_var.set(f"Write error: {str(e)}")


if __name__ == "__main__":
    root = tk.Tk()
    app = PvZSunEditor(root)
    root.mainloop()
