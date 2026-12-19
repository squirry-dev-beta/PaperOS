#!/usr/bin/env python3
"""PaperOS 95 - a retro desktop shell written in Python 3 / Tkinter.
Runs as an application on the host OS; it is not a replacement kernel.
"""
from __future__ import annotations
import os, sys, subprocess, shlex, webbrowser, datetime, platform, tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from pathlib import Path

APP_NAME = "PaperOS 95"
BG = "#008080"
PANEL = "#c0c0c0"
DARK = "#404040"
WHITE = "#ffffff"
BLUE = "#000080"
HOME = Path.home()

class PaperOS:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.configure(bg=BG)
        self.root.geometry("1100x720+50+35")
        self.root.minsize(760, 500)
        self.windows = {}
        self.window_buttons = {}
        self.launcher = None
        self.wallpaper = BG
        self.root.protocol("WM_DELETE_WINDOW", self.shutdown)
        self._build_desktop()
        self._show_boot()

    def bevel(self, widget, sunken=False):
        widget.configure(relief="sunken" if sunken else "raised", bd=2)

    def _build_desktop(self):
        self.desktop = tk.Frame(self.root, bg=self.wallpaper)
        self.desktop.pack(fill="both", expand=True)
        self.icon_area = tk.Frame(self.desktop, bg=self.wallpaper)
        self.icon_area.place(x=12, y=12)
        shortcuts = [
            ("📁", "My Papers", self.file_explorer), ("🌐", "Paper Browser", self.browser),
            ("📝", "Notepad", self.notepad), ("🖼️", "Photos", self.photos),
            ("📷", "Camera", self.camera), ("⚙️", "Settings", self.settings),
            ("✉️", "Mail", self.mail), ("▣", "Terminal", self.terminal),
        ]
        for i, (emoji, label, fn) in enumerate(shortcuts):
            self._desktop_icon(emoji, label, fn, i // 2, i % 2)
        self.taskbar = tk.Frame(self.root, bg=PANEL, height=34, bd=2, relief="raised")
        self.taskbar.pack(side="bottom", fill="x")
        self.taskbar.pack_propagate(False)
        self.launch_btn = tk.Button(self.taskbar, text="📄 Paper", font=("Tahoma", 9, "bold"),
                                    bg=PANEL, relief="raised", bd=2, command=self.toggle_launcher)
        self.launch_btn.pack(side="left", padx=3, pady=2)
        sep = tk.Frame(self.taskbar, bg="#808080", width=2)
        sep.pack(side="left", fill="y", padx=3, pady=4)
        self.task_buttons = tk.Frame(self.taskbar, bg=PANEL)
        self.task_buttons.pack(side="left", fill="both", expand=True)
        self.tray = tk.Label(self.taskbar, text="◖  ▴  ▣", bg=PANEL, relief="sunken", bd=1,
                             font=("Tahoma", 9), padx=8)
        self.tray.pack(side="right", padx=(2, 3), pady=3)
        self.clock = tk.Label(self.taskbar, bg=PANEL, relief="sunken", bd=1, font=("Tahoma", 9), padx=8)
        self.clock.pack(side="right", pady=3)
        self._tick_clock()

    def _desktop_icon(self, emoji, label, fn, row, col):
        b = tk.Button(self.icon_area, text=f"{emoji}\n{label}", command=fn, bg=self.wallpaper,
                      fg="white", activebackground="#006b6b", activeforeground="white",
                      relief="flat", bd=0, width=11, height=4, font=("Tahoma", 9),
                      wraplength=82, justify="center")
        b.grid(row=row, column=col, padx=3, pady=3)

    def _tick_clock(self):
        self.clock.config(text=datetime.datetime.now().strftime("%I:%M %p  %m/%d/%y"))
        self.root.after(1000, self._tick_clock)

    def _show_boot(self):
        self.boot = tk.Toplevel(self.root)
        self.boot.overrideredirect(True)
        self.boot.configure(bg="#101820")
        w, h = 460, 250
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.boot.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")
        tk.Label(self.boot, text="📄", font=("Arial", 42), fg="white", bg="#101820").pack(pady=(28, 0))
        tk.Label(self.boot, text="PaperOS 95", font=("Tahoma", 25, "bold"), fg="white", bg="#101820").pack()
        tk.Label(self.boot, text="A desktop made of ideas.", font=("Tahoma", 10), fg="#b8cbd3", bg="#101820").pack(pady=5)
        bar = tk.Frame(self.boot, bg="#40515b", height=8, width=280)
        bar.pack(pady=20)
        self.boot.after(1700, self.boot.destroy)

    def toggle_launcher(self):
        if self.launcher and self.launcher.winfo_exists():
            self.launcher.destroy(); self.launcher = None; return
        self.launcher = tk.Toplevel(self.root)
        self.launcher.overrideredirect(True)
        self.launcher.configure(bg=PANEL, bd=2, relief="raised")
        self.launcher.update_idletasks()
        x = self.launch_btn.winfo_rootx(); y = self.taskbar.winfo_rooty() - 360
        self.launcher.geometry(f"270x360+{x}+{max(0,y)}")
        side = tk.Frame(self.launcher, bg=BLUE, width=34)
        side.pack(side="left", fill="y")
        tk.Label(side, text="P\na\np\ne\nr\nO\nS", bg=BLUE, fg="white", font=("Tahoma", 11, "bold")).pack(side="bottom", pady=8)
        body = tk.Frame(self.launcher, bg=PANEL, padx=5, pady=5); body.pack(side="left", fill="both", expand=True)
        tk.Label(body, text="PaperOS 95", bg=PANEL, font=("Tahoma", 11, "bold"), anchor="w").pack(fill="x", pady=(2,7))
        items = [("🌐  Paper Browser", self.browser), ("▣  Terminal", self.terminal),
                 ("📁  File Explorer", self.file_explorer), ("✉️  Mail", self.mail),
                 ("📝  Notepad", self.notepad), ("🖼️  Photos", self.photos),
                 ("📷  Camera", self.camera), ("⚙️  Settings", self.settings)]
        for text, fn in items:
            tk.Button(body, text=text, anchor="w", bg=PANEL, relief="flat", font=("Tahoma", 10),
                      command=lambda f=fn: self._launch_from_menu(f)).pack(fill="x", pady=1)
        tk.Frame(body, bg="#808080", height=1).pack(fill="x", pady=5)
        tk.Button(body, text="⏻  Shut down PaperOS", anchor="w", bg=PANEL, relief="flat",
                  command=self.shutdown).pack(fill="x")
        self.launcher.bind("<FocusOut>", lambda e: self._close_launcher())
        self.launcher.focus_force()

    def _close_launcher(self):
        if self.launcher and self.launcher.winfo_exists():
            self.launcher.destroy()
        self.launcher = None

    def _launch_from_menu(self, fn):
        self._close_launcher(); fn()

    def _window(self, key, title, size="700x470"):
        old = self.windows.get(key)
        if old and old.winfo_exists():
            old.deiconify(); old.lift(); return None
        win = tk.Toplevel(self.root); win.title(f"{title} - PaperOS 95"); win.geometry(size)
        win.configure(bg=PANEL); win.minsize(360, 240)
        win.protocol("WM_DELETE_WINDOW", lambda k=key, w=win: self._close_window(k, w))
        self.windows[key] = win
        btn = tk.Button(self.task_buttons, text=title, bg=PANEL, relief="sunken", bd=2,
                        font=("Tahoma", 8), command=lambda w=win: self._restore(w))
        btn.pack(side="left", padx=2, pady=3); self.window_buttons[key] = btn
        win.bind("<FocusIn>", lambda e, k=key: self._activate_button(k))
        return win

    def _restore(self, win):
        if win.winfo_exists(): win.deiconify(); win.lift()

    def _activate_button(self, key):
        for k, b in self.window_buttons.items():
            if b.winfo_exists(): b.configure(relief="sunken" if k == key else "raised")

    def _close_window(self, key, win):
        win.destroy(); self.windows.pop(key, None)
        b = self.window_buttons.pop(key, None)
        if b: b.destroy()

    def _menu(self, win, entries):
        bar = tk.Frame(win, bg=PANEL); bar.pack(fill="x", padx=3, pady=(3,0))
        for label, fn in entries:
            tk.Button(bar, text=label, bg=PANEL, relief="flat", font=("Tahoma", 9), command=fn).pack(side="left", padx=4)
        return bar

    def notepad(self):
        win = self._window("notepad", "Notepad", "720x500")
        if not win: return
        holder = {}
        def open_file():
            p = filedialog.askopenfilename(parent=win, filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
            if p:
                try: editor.delete("1.0", "end"); editor.insert("1.0", Path(p).read_text(encoding="utf-8")); holder["path"] = p
                except Exception as e: messagebox.showerror("Paper Notepad", str(e), parent=win)
        def save_file():
            p = holder.get("path") or filedialog.asksaveasfilename(parent=win, defaultextension=".txt", filetypes=[("Text files", "*.txt")])
            if p:
                Path(p).write_text(editor.get("1.0", "end-1c"), encoding="utf-8"); holder["path"] = p
        self._menu(win, [("File", lambda: None), ("Open…", open_file), ("Save", save_file)])
        editor = tk.Text(win, wrap="word", undo=True, font=("Courier New", 10), bg="white", fg="black", bd=2, relief="sunken")
        editor.pack(fill="both", expand=True, padx=4, pady=4)

    def file_explorer(self):
        win = self._window("explorer", "File Explorer", "760x500")
        if not win: return
        top = tk.Frame(win, bg=PANEL); top.pack(fill="x", padx=4, pady=4)
        path_var = tk.StringVar(value=str(HOME))
        tk.Label(top, text="Location:", bg=PANEL).pack(side="left")
        ent = tk.Entry(top, textvariable=path_var); ent.pack(side="left", fill="x", expand=True, padx=5)
        tree = ttk.Treeview(win, columns=("kind", "size"), show="tree headings")
        tree.heading("#0", text="Name"); tree.heading("kind", text="Type"); tree.heading("size", text="Size")
        tree.column("#0", width=380); tree.column("kind", width=120); tree.column("size", width=100)
        tree.pack(fill="both", expand=True, padx=4, pady=(0,4))
        def load(path):
            tree.delete(*tree.get_children())
            try:
                p = Path(path).expanduser().resolve(); path_var.set(str(p))
                for item in sorted(p.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower())):
                    try: size = "" if item.is_dir() else f"{item.stat().st_size:,} B"
                    except OSError: size = ""
                    tree.insert("", "end", text=item.name, values=("Folder" if item.is_dir() else item.suffix or "File", size), tags=(str(item),))
            except Exception as e: messagebox.showerror("File Explorer", str(e), parent=win)
        tk.Button(top, text="Go", command=lambda: load(path_var.get()), bg=PANEL).pack(side="left")
        def open_selected(event=None):
            sel=tree.selection()
            if not sel:return
            p=Path(tree.item(sel[0],"tags")[0])
            if p.is_dir(): load(p)
            else:
                try: os.startfile(p) if os.name == "nt" else subprocess.Popen(["xdg-open", str(p)])
                except Exception: messagebox.showinfo("File", str(p), parent=win)
        tree.bind("<Double-1>", open_selected); load(HOME)

    def browser(self):
        win = self._window("browser", "Paper Browser", "850x570")
        if not win:return
        nav=tk.Frame(win,bg=PANEL); nav.pack(fill="x",padx=4,pady=4)
        url=tk.StringVar(value="https://www.wikipedia.org")
        entry=tk.Entry(nav,textvariable=url); entry.pack(side="left",fill="x",expand=True,padx=4)
        content=tk.Frame(win,bg="white"); content.pack(fill="both",expand=True,padx=4,pady=(0,4))
        try:
            from tkinterweb import HtmlFrame
            view=HtmlFrame(content); view.pack(fill="both",expand=True)
            def go():
                address=url.get().strip()
                if address and "://" not in address: address="https://"+address
                url.set(address); view.load_website(address)
            tk.Button(nav,text="Go",command=go,bg=PANEL).pack(side="left")
            tk.Button(nav,text="Home",command=lambda:(url.set("https://www.wikipedia.org"),go()),bg=PANEL).pack(side="left")
            go()
        except ImportError:
            tk.Label(content,text="Paper Browser\n\nFor an embedded browser, install tkinterweb:\npython3 -m pip install tkinterweb\n\nUntil then, enter a web address and choose Open in browser.",
                     bg="white",font=("Tahoma",12),justify="center").pack(expand=True)
            def go_external():
                address=url.get().strip()
                if address and "://" not in address: address="https://"+address
                if address: webbrowser.open(address)
            tk.Button(nav,text="Open",command=go_external,bg=PANEL).pack(side="left")

    def terminal(self):
        win=self._window("terminal","Terminal","760x480")
        if not win:return
        output=tk.Text(win,bg="#101010",fg="#d8f8d0",insertbackground="white",font=("Courier New",10),bd=2,relief="sunken")
        output.pack(fill="both",expand=True,padx=4,pady=4)
        row=tk.Frame(win,bg=PANEL); row.pack(fill="x",padx=4,pady=(0,4))
        cmd=tk.Entry(row,font=("Courier New",10)); cmd.pack(side="left",fill="x",expand=True)
        cwd=[str(HOME)]
        output.insert("end",f"PaperOS 95 Terminal\nPython {platform.python_version()} on {platform.system()}\nType help for PaperOS commands.\n\n{cwd[0]} > ")
        def run(event=None):
            raw=cmd.get().strip(); cmd.delete(0,"end")
            if not raw:return
            output.insert("end",raw+"\n")
            try:
                parts=shlex.split(raw)
                if parts[0]=="help": result="Commands: help, clear, pwd, cd PATH, ls, exit, or any host command."
                elif parts[0]=="clear": output.delete("1.0","end"); result=""
                elif parts[0]=="pwd": result=cwd[0]
                elif parts[0]=="cd": cwd[0]=str((Path(cwd[0])/ (parts[1] if len(parts)>1 else str(HOME))).expanduser().resolve()); result=""
                elif parts[0]=="ls": result="\n".join(p.name for p in Path(cwd[0]).iterdir())
                elif parts[0]=="exit": self._close_window("terminal",win); return
                else:
                    proc=subprocess.run(raw,shell=True,cwd=cwd[0],capture_output=True,text=True,timeout=15)
                    result=(proc.stdout or "")+(proc.stderr or "")
                if result: output.insert("end",result.rstrip()+"\n")
            except Exception as e: output.insert("end",f"Error: {e}\n")
            output.insert("end",f"\n{cwd[0]} > "); output.see("end")
        cmd.bind("<Return>",run); tk.Button(row,text="Run",command=run,bg=PANEL).pack(side="left",padx=3); cmd.focus_set()

    def mail(self):
        win=self._window("mail","Paper Mail","620x480")
        if not win:return
        tk.Label(win,text="Paper Mail · New message",bg=PANEL,font=("Tahoma",12,"bold")).pack(anchor="w",padx=8,pady=8)
        fields={}
        for label in ("To","Subject"):
            row=tk.Frame(win,bg=PANEL); row.pack(fill="x",padx=8,pady=3)
            tk.Label(row,text=label,width=10,anchor="w",bg=PANEL).pack(side="left")
            e=tk.Entry(row); e.pack(side="left",fill="x",expand=True); fields[label]=e
        body=tk.Text(win,bg="white",font=("Tahoma",10)); body.pack(fill="both",expand=True,padx=8,pady=5)
        def send():
            import urllib.parse
            to=fields["To"].get().strip(); subject=urllib.parse.quote(fields["Subject"].get())
            message=urllib.parse.quote(body.get("1.0","end-1c"))
            webbrowser.open(f"mailto:{to}?subject={subject}&body={message}")
        tk.Button(win,text="Open in email app",bg=PANEL,command=send).pack(anchor="e",padx=8,pady=7)
        tk.Label(win,text="Uses your computer's configured email application; no mail account is stored in PaperOS.",bg=PANEL,fg="#444",font=("Tahoma",8)).pack(anchor="w",padx=8,pady=(0,6))

    def photos(self):
        win=self._window("photos","Photos","760x560")
        if not win:return
        bar=tk.Frame(win,bg=PANEL); bar.pack(fill="x",padx=4,pady=4)
        area=tk.Label(win,text="Open an image to view it",bg="white",fg="#555",font=("Tahoma",12))
        area.pack(fill="both",expand=True,padx=4,pady=(0,4))
        def open_image():
            p=filedialog.askopenfilename(parent=win,filetypes=[("Images","*.png *.jpg *.jpeg *.gif *.bmp *.webp"),("All files","*.*")])
            if not p:return
            try:
                from PIL import Image, ImageTk
                im=Image.open(p); im.thumbnail((720,470)); photo=ImageTk.PhotoImage(im)
                area.configure(image=photo,text=""); area.image=photo
                win.title(f"{Path(p).name} - Photos - PaperOS 95")
            except ImportError: messagebox.showerror("Photos","Install Pillow with: python3 -m pip install pillow",parent=win)
            except Exception as e: messagebox.showerror("Photos",str(e),parent=win)
        tk.Button(bar,text="Open image…",command=open_image,bg=PANEL).pack(side="left")

    def camera(self):
        win=self._window("camera","Camera","640x520")
        if not win:return
        preview=tk.Label(win,text="Camera is not started",bg="black",fg="white",font=("Tahoma",12))
        preview.pack(fill="both",expand=True,padx=5,pady=5)
        controls=tk.Frame(win,bg=PANEL); controls.pack(fill="x",pady=(0,5))
        state={"cap":None,"running":False}
        def stop():
            state["running"]=False
            if state["cap"]: state["cap"].release(); state["cap"]=None
            preview.configure(image="",text="Camera stopped"); preview.image=None
        def tick():
            if not state["running"] or not win.winfo_exists():return
            ok,frame=state["cap"].read()
            if ok:
                from PIL import Image,ImageTk
                frame=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB); im=Image.fromarray(frame); im.thumbnail((620,430))
                pic=ImageTk.PhotoImage(im); preview.configure(image=pic,text=""); preview.image=pic
            win.after(30,tick)
        def start():
            try:
                import cv2 as cv
                from PIL import Image,ImageTk
                state["cap"]=cv.VideoCapture(0)
                if not state["cap"].isOpened(): raise RuntimeError("No camera was detected.")
                state["running"]=True
                globals()["cv2"]=cv
                tick()
            except Exception as e: messagebox.showerror("Camera",f"Camera unavailable. Install opencv-python and Pillow.\n\n{e}",parent=win)
        tk.Button(controls,text="Start camera",command=start,bg=PANEL).pack(side="left",padx=5)
        tk.Button(controls,text="Stop",command=stop,bg=PANEL).pack(side="left")
        win.protocol("WM_DELETE_WINDOW",lambda:(stop(),self._close_window("camera",win)))

    def settings(self):
        win=self._window("settings","Settings","560x440")
        if not win:return
        tk.Label(win,text="PaperOS Control Panel",bg=PANEL,font=("Tahoma",15,"bold")).pack(anchor="w",padx=12,pady=12)
        def set_wall(color):
            self.wallpaper=color; self.desktop.configure(bg=color); self.icon_area.configure(bg=color)
            for child in self.icon_area.winfo_children(): child.configure(bg=color)
        group=tk.LabelFrame(win,text="Desktop color",bg=PANEL,padx=10,pady=8); group.pack(fill="x",padx=12,pady=6)
        for name,color in [("Classic Teal", "#008080"),("Deep Blue","#000080"),("Slate","#526477"),("Paper Cream","#c9c1a7")]:
            tk.Button(group,text=name,bg=color,fg="white",command=lambda c=color:set_wall(c)).pack(side="left",padx=4)
        group2=tk.LabelFrame(win,text="Display",bg=PANEL,padx=10,pady=8); group2.pack(fill="x",padx=12,pady=6)
        tk.Label(group2,text="Desktop size",bg=PANEL).pack(side="left")
        tk.Button(group2,text="1024 × 700",bg=PANEL,command=lambda:self.root.geometry("1024x700")).pack(side="left",padx=6)
        tk.Button(group2,text="1280 × 800",bg=PANEL,command=lambda:self.root.geometry("1280x800")).pack(side="left",padx=6)
        about=tk.LabelFrame(win,text="About PaperOS",bg=PANEL,padx=10,pady=8); about.pack(fill="x",padx=12,pady=6)
        tk.Label(about,text=f"PaperOS 95\nPython {platform.python_version()} · {platform.system()}\nA desktop shell running on your existing operating system.",bg=PANEL,justify="left").pack(anchor="w")

    def shutdown(self):
        if messagebox.askyesno("PaperOS 95","Shut down PaperOS 95?",parent=self.root): self.root.destroy()

def main():
    root=tk.Tk(); PaperOS(root); root.mainloop()

if __name__ == "__main__": main()
