import tkinter as tk
from tkinter import ttk, scrolledtext
import threading
import agent

class Dashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("B3: AI On-Call Engineer")
        self.root.geometry("1000x700")

        top = tk.Frame(root, bg="#1f3864", pady=10)
        top.pack(fill="x")
        tk.Label(top, text="B3 Autonomous On-Call Engineer", bg="#1f3864", fg="white", font=("Helvetica", 16, "bold")).pack()

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Tab 1: System Monitor
        self.tab_monitor = tk.Frame(self.notebook, bg="#111")
        self.notebook.add(self.tab_monitor, text="System Monitor")
        self.log_monitor = scrolledtext.ScrolledText(self.tab_monitor, bg="#111", fg="#00ff00", font=("Courier New", 11))
        self.log_monitor.pack(fill="both", expand=True)

        # Tab 2: Incident Response
        self.tab_response = tk.Frame(self.notebook, bg="#111")
        self.notebook.add(self.tab_response, text="Incident Response")
        self.log_response = scrolledtext.ScrolledText(self.tab_response, bg="#111", fg="#ffffff", font=("Courier New", 11))
        self.log_response.pack(fill="both", expand=True)
        self.log_response.tag_config("alert", foreground="#ff4444")
        self.log_response.tag_config("llm", foreground="#00ffff")
        self.log_response.tag_config("success", foreground="#00ff00")

        threading.Thread(target=agent.monitor, args=(self.update_ui,), daemon=True).start()

    def update_ui(self, text, tag=None):
        if tag in ["alert", "llm", "success"]:
            self.log_response.insert("end", text + "\n\n", tag)
            self.log_response.see("end")
            if tag == "alert":
                self.notebook.select(self.tab_response)
        else:
            self.log_monitor.insert("end", text + "\n")
            self.log_monitor.see("end")

if __name__ == "__main__":
    root = tk.Tk()
    app = Dashboard(root)
    root.mainloop()
