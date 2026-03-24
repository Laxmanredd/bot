"""
LinkedIn Bot GUI Launcher
Simple desktop UI — no terminal needed.
Run: python gui_launcher.py
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import os
import sys
import csv
from datetime import datetime

# ── patch the config from GUI ──────────────────────────────────────────────
import linkedin_bot as bot

CSV_FILE = "connection_tracker.csv"

PRESET_COMPANIES = [
    "", "Google", "Microsoft", "Amazon", "Meta", "Apple",
    "Netflix", "Uber", "Airbnb", "Infosys", "TCS", "Wipro",
    "Deloitte", "Accenture", "IBM", "Cognizant", "Capgemini"
]

PRESET_ROLES = [
    "Data Analyst", "Data Scientist", "Data Engineer",
    "AI Engineer", "Machine Learning Engineer", "Business Analyst",
    "Software Engineer", "Product Manager", "Marketing Manager"
]

class LinkedInBotGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("LinkedIn Connection Bot")
        self.root.geometry("720x680")
        self.root.resizable(True, True)
        self.root.configure(bg="#0f1117")

        self._stop_flag = False
        self._running = False

        self._build_ui()

    def _build_ui(self):
        root = self.root
        BG       = "#0f1117"
        CARD     = "#1a1d27"
        ACCENT   = "#0a66c2"   # LinkedIn blue
        ACCENT2  = "#00b37e"   # green for success
        TEXT     = "#e8eaf0"
        MUTED    = "#7a7f8e"
        BORDER   = "#2a2d3a"
        FONT     = ("Segoe UI", 10)
        FONT_B   = ("Segoe UI", 10, "bold")
        FONT_H   = ("Segoe UI", 14, "bold")

        # ── Header ──────────────────────────────────────────────────────────
        hdr = tk.Frame(root, bg=ACCENT, pady=14)
        hdr.pack(fill="x")
        tk.Label(hdr, text="LinkedIn Connection Bot", font=("Segoe UI", 15, "bold"),
                 bg=ACCENT, fg="white").pack()
        tk.Label(hdr, text="Automated outreach to HR, Recruiters & Data professionals",
                 font=("Segoe UI", 9), bg=ACCENT, fg="#cce0f5").pack()

        # ── Credentials card ────────────────────────────────────────────────
        cred = tk.LabelFrame(root, text="  Your LinkedIn Credentials  ",
                             bg=CARD, fg=MUTED, font=FONT, bd=1, relief="solid",
                             highlightbackground=BORDER)
        cred.pack(fill="x", padx=18, pady=(14, 6))

        self._make_row(cred, "Email", CARD, TEXT, FONT).grid(row=0, column=0, padx=14, pady=6, sticky="w")
        self.email_var = tk.StringVar()
        email_e = tk.Entry(cred, textvariable=self.email_var, width=36,
                           bg="#252838", fg=TEXT, insertbackground=TEXT,
                           relief="flat", font=FONT, bd=6)
        email_e.grid(row=0, column=1, padx=8, pady=6, sticky="ew")

        self._make_row(cred, "Password", CARD, TEXT, FONT).grid(row=1, column=0, padx=14, pady=6, sticky="w")
        self.pass_var = tk.StringVar()
        pass_e = tk.Entry(cred, textvariable=self.pass_var, show="●", width=36,
                          bg="#252838", fg=TEXT, insertbackground=TEXT,
                          relief="flat", font=FONT, bd=6)
        pass_e.grid(row=1, column=1, padx=8, pady=6, sticky="ew")
        cred.columnconfigure(1, weight=1)

        # ── Your profile card ───────────────────────────────────────────────
        prof = tk.LabelFrame(root, text="  Your Profile  ",
                             bg=CARD, fg=MUTED, font=FONT, bd=1, relief="solid")
        prof.pack(fill="x", padx=18, pady=6)

        self._make_row(prof, "Your name", CARD, TEXT, FONT).grid(row=0, column=0, padx=14, pady=5, sticky="w")
        self.name_var = tk.StringVar()
        tk.Entry(prof, textvariable=self.name_var, width=28,
                 bg="#252838", fg=TEXT, insertbackground=TEXT,
                 relief="flat", font=FONT, bd=6).grid(row=0, column=1, padx=8, pady=5, sticky="ew")

        self._make_row(prof, "Your background (1 line)", CARD, TEXT, FONT).grid(row=1, column=0, padx=14, pady=5, sticky="w")
        self.bg_var = tk.StringVar(value="data professional with 3 years of experience in analytics and Python")
        tk.Entry(prof, textvariable=self.bg_var, width=52,
                 bg="#252838", fg=TEXT, insertbackground=TEXT,
                 relief="flat", font=FONT, bd=6).grid(row=1, column=1, padx=8, pady=5, sticky="ew")
        prof.columnconfigure(1, weight=1)

        # ── Target card ─────────────────────────────────────────────────────
        tgt = tk.LabelFrame(root, text="  Target  ",
                            bg=CARD, fg=MUTED, font=FONT, bd=1, relief="solid")
        tgt.pack(fill="x", padx=18, pady=6)

        self._make_row(tgt, "Company name", CARD, TEXT, FONT).grid(row=0, column=0, padx=14, pady=5, sticky="w")
        self.company_var = tk.StringVar()
        co_cb = ttk.Combobox(tgt, textvariable=self.company_var,
                             values=PRESET_COMPANIES, width=30, font=FONT)
        co_cb.grid(row=0, column=1, padx=8, pady=5, sticky="ew")

        self._make_row(tgt, "Your target role", CARD, TEXT, FONT).grid(row=1, column=0, padx=14, pady=5, sticky="w")
        self.role_var = tk.StringVar(value="Data Analyst")
        role_cb = ttk.Combobox(tgt, textvariable=self.role_var,
                               values=PRESET_ROLES, width=30, font=FONT)
        role_cb.grid(row=1, column=1, padx=8, pady=5, sticky="ew")

        self._make_row(tgt, "Max requests (10–20)", CARD, TEXT, FONT).grid(row=2, column=0, padx=14, pady=5, sticky="w")
        self.max_var = tk.IntVar(value=15)
        max_spin = tk.Spinbox(tgt, from_=5, to=20, textvariable=self.max_var, width=6,
                              bg="#252838", fg=TEXT, buttonbackground="#252838",
                              insertbackground=TEXT, relief="flat", font=FONT_B, bd=6)
        max_spin.grid(row=2, column=1, padx=8, pady=5, sticky="w")
        tgt.columnconfigure(1, weight=1)

        # ── Buttons ─────────────────────────────────────────────────────────
        btns = tk.Frame(root, bg=BG)
        btns.pack(fill="x", padx=18, pady=8)

        self.run_btn = tk.Button(btns, text="▶  Start Bot", font=FONT_B,
                                 bg=ACCENT, fg="white", relief="flat",
                                 padx=22, pady=9, cursor="hand2",
                                 activebackground="#0855a8", activeforeground="white",
                                 command=self._start)
        self.run_btn.pack(side="left", padx=(0, 10))

        self.stop_btn = tk.Button(btns, text="■  Stop", font=FONT_B,
                                  bg="#c0392b", fg="white", relief="flat",
                                  padx=18, pady=9, cursor="hand2",
                                  activebackground="#a93226", activeforeground="white",
                                  state="disabled", command=self._stop)
        self.stop_btn.pack(side="left", padx=(0, 10))

        tk.Button(btns, text="📄  Open Tracker CSV", font=FONT,
                  bg=CARD, fg=TEXT, relief="flat",
                  padx=14, pady=9, cursor="hand2",
                  command=self._open_csv).pack(side="left")

        # ── Progress bar ────────────────────────────────────────────────────
        self.progress = ttk.Progressbar(root, mode="indeterminate", length=680)
        self.progress.pack(fill="x", padx=18, pady=(0, 4))

        # ── Log console ─────────────────────────────────────────────────────
        log_frame = tk.LabelFrame(root, text="  Live Log  ",
                                  bg=CARD, fg=MUTED, font=FONT, bd=1, relief="solid")
        log_frame.pack(fill="both", expand=True, padx=18, pady=(0, 14))

        self.log_box = scrolledtext.ScrolledText(
            log_frame, bg="#0d1017", fg="#a8f0c6", font=("Cascadia Code", 9),
            relief="flat", bd=8, state="disabled", wrap="word"
        )
        self.log_box.pack(fill="both", expand=True, padx=6, pady=6)

        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        tk.Label(root, textvariable=self.status_var, bg=BG, fg=MUTED, font=("Segoe UI", 9)
                 ).pack(pady=(0, 6))

        # Style comboboxes
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox", fieldbackground="#252838", background="#252838",
                        foreground=TEXT, selectbackground="#252838", selectforeground=TEXT)

    def _make_row(self, parent, text, bg, fg, font):
        return tk.Label(parent, text=text, bg=bg, fg=fg, font=font)

    def _log(self, msg):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", f"{msg}\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")
        self.root.update_idletasks()

    def _start(self):
        if self._running:
            return

        email    = self.email_var.get().strip()
        password = self.pass_var.get().strip()
        name     = self.name_var.get().strip()
        bg       = self.bg_var.get().strip()
        company  = self.company_var.get().strip()
        role     = self.role_var.get().strip()
        max_req  = self.max_var.get()

        if not email or not password:
            messagebox.showerror("Missing", "Please enter your LinkedIn email and password.")
            return
        if not company:
            messagebox.showerror("Missing", "Please enter a company name.")
            return

        # Patch bot config at runtime
        bot.LINKEDIN_EMAIL    = email
        bot.LINKEDIN_PASSWORD = password
        bot.YOUR_NAME         = name or "You"
        bot.YOUR_BACKGROUND   = bg
        bot.YOUR_ROLE         = role
        bot.MAX_REQUESTS      = max_req

        self._stop_flag = False
        self._running   = True
        self.run_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.progress.start(12)
        self.status_var.set("Running...")

        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.configure(state="disabled")

        def worker():
            try:
                bot.run_bot(company, role, log_fn=self._log, stop_flag=lambda: self._stop_flag)
                self._log("\n✅ Bot finished. Check connection_tracker.csv for results.")
                self.status_var.set("Done!")
            except Exception as e:
                self._log(f"\n❌ Error: {e}")
                self.status_var.set("Error — see log")
            finally:
                self._running = False
                self.progress.stop()
                self.run_btn.configure(state="normal")
                self.stop_btn.configure(state="disabled")

        threading.Thread(target=worker, daemon=True).start()

    def _stop(self):
        self._stop_flag = True
        self.status_var.set("Stopping...")
        self._log("⏹ Stop requested — finishing current action...")

    def _open_csv(self):
        path = os.path.abspath(CSV_FILE)
        if os.path.exists(path):
            os.startfile(path) if sys.platform == "win32" else os.system(f"open '{path}'")
        else:
            messagebox.showinfo("Not found", "No tracker file yet. Run the bot first!")


if __name__ == "__main__":
    root = tk.Tk()
    app = LinkedInBotGUI(root)
    root.mainloop()
