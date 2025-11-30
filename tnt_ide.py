# tnt_ide.py
# TNT IDE (Dark theme with bottom output panel)
# Run: python tnt_ide.py

import tkinter as tk
from tkinter import filedialog, simpledialog, scrolledtext, messagebox
import threading, queue, re, os, shutil, pathlib, sys

# ----------------------------
# Simple TNT → Python Translator
# ----------------------------
def translate_tnt_to_python(tnt_code: str) -> str:
    lines = tnt_code.splitlines()
    out = [
        "# Translated from TNT\n",
        "import sys, os, shutil, pathlib, time\n",
        "__tnt_types = {}\n"
    ]

    for line in lines:
        raw = line.rstrip("\n")
        stripped = raw.lstrip()
        indent = raw[:len(raw) - len(stripped)]

        if stripped == "":
            out.append(raw)
            continue
        if stripped.startswith("#"):
            out.append(raw)
            continue

        if m := re.match(r'tnt\s+([A-Za-z_]\w*)\s*=\s*(.+)', stripped):
            name, expr = m.groups()
            out.append(f"{indent}{name} = {expr}")
            out.append(f"{indent}__tnt_types['{name}'] = type({name}).__name__")
            continue

        rules = [
            ("tntprint", "tntprint"),
            ("tnt_for", "for"),
            ("saeed_while", "while"),
            ("tnt_if", "if"),
            ("tnt_elif", "elif"),
            ("tnt_else", "else"),
            ("tnt_try", "try"),
            ("tnt_chatch", "except"),
            ("tnt_catch", "except"),
            ("saeed_class", "class"),
            ("tntFunc", "def"),
        ]
        matched = False
        for tnt_kw, py_kw in rules:
            if stripped.startswith(tnt_kw):
                out.append(f"{indent}{stripped.replace(tnt_kw, py_kw, 1)}")
                matched = True
                break
        if matched:
            continue

        # import rules
        if stripped.startswith("saeed_import "):
            out.append(f"{indent}{stripped.replace('saeed_import', 'import', 1)}")
            continue
        if stripped.startswith("tnt_from "):
            out.append(f"{indent}{re.sub(r'tnt_from\\s+([A-Za-z0-9_\\.]+)\\s+saeed_import\\s+(.+)', r'from \\1 import \\2', stripped)}")
            continue

        out.append(f"{indent}{stripped}")
    return "\n".join(out)

# ----------------------------
# Runtime helpers
# ----------------------------
_IDE_ROOT = None
_OUTPUT_CALLBACK = None
_INPUT_REQUEST_Q = None

def ide_set_globals(root, output_callback, input_queue):
    global _IDE_ROOT, _OUTPUT_CALLBACK, _INPUT_REQUEST_Q
    _IDE_ROOT = root
    _OUTPUT_CALLBACK = output_callback
    _INPUT_REQUEST_Q = input_queue

def tntprint(*args, end="\n"):
    text = " ".join(str(a) for a in args) + end
    if _OUTPUT_CALLBACK and _IDE_ROOT:
        _IDE_ROOT.after(0, lambda: _OUTPUT_CALLBACK(text))
    else:
        print(text, end="")

def tnt_input(prompt=""):
    if not _IDE_ROOT or not _INPUT_REQUEST_Q:
        return input(prompt)
    event = threading.Event()
    container = {"result": ""}
    _INPUT_REQUEST_Q.put((prompt, container, event))
    event.wait()
    return container["result"]

def tnt_mkdir(p): os.makedirs(p, exist_ok=True)
def tnt_rmdir(p): shutil.rmtree(p, ignore_errors=True)
def tnt_touch(p): pathlib.Path(p).touch(exist_ok=True)
def tnt_ls(p='.'): [tntprint(f) for f in os.listdir(p)]
def tnt_rm(p): os.remove(p)

# ----------------------------
# IDE Class
# ----------------------------
class TntIDE(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("saeedtnt IDLE")
        self.geometry("1000x700")
        self.configure(bg="#1e1e1e")

        self.input_request_q = queue.Queue()
        ide_set_globals(self, self.append_output, self.input_request_q)

        self.create_toolbar()
        self.create_editor()
        self.create_output_panel()

        self.after(100, self._process_inputs)
        self.current_file = None

    # Toolbar
    def create_toolbar(self):
        tb = tk.Frame(self, bg="#1e1e1e")
        tb.pack(fill="x", side="top")
        def b(txt, cmd, color="#333"):
            return tk.Button(tb, text=txt, command=cmd, bg=color, fg="white")
        b("Open", self.open_file).pack(side="left", padx=4, pady=6)
        b("Save", self.save_file).pack(side="left", padx=4)
        b("Run ▶", self.run_code, "#4CAF50").pack(side="left", padx=4)
        b("Clear Output", self.clear_output, "#555").pack(side="left", padx=4)
        b("Hide Output", self.toggle_output, "#800").pack(side="left", padx=4)

    # Editor
    def create_editor(self):
        self.editor = scrolledtext.ScrolledText(self, bg="#1e1e1e", fg="white",
                                                insertbackground="white", font=("Consolas", 13))
        self.editor.pack(fill="both", expand=True, padx=5, pady=(0,0))
        self.editor.insert("1.0", "# Write TNT code here\n")

    # Output Panel (Bottom)
    def create_output_panel(self):
        self.output_frame = tk.Frame(self, bg="#111")
        self.output_box = scrolledtext.ScrolledText(self.output_frame, height=10,
                                                    bg="#111", fg="#00ff9f", font=("Consolas", 12))
        self.output_box.pack(fill="both", expand=True, padx=5, pady=3)
        self.output_visible = False

    def show_output(self):
        if not self.output_visible:
            self.output_frame.pack(fill="x", side="bottom")
            self.output_visible = True

    def toggle_output(self):
        if self.output_visible:
            self.output_frame.forget()
            self.output_visible = False
        else:
            self.show_output()

    def append_output(self, text):
        self.show_output()
        self.output_box.insert("end", text)
        self.output_box.see("end")

    def clear_output(self):
        self.output_box.delete("1.0", "end")

    # File ops
    def open_file(self):
        f = filedialog.askopenfilename(filetypes=[("TNT Files","*.tnt")])
        if f:
            self.editor.delete("1.0","end")
            self.editor.insert("1.0", open(f,encoding="utf8").read())
            self.current_file = f
            self.title(f"TNT IDE - {os.path.basename(f)}")

    def save_file(self):
        if not self.current_file:
            f = filedialog.asksaveasfilename(defaultextension=".tnt")
            if not f: return
            self.current_file = f
        open(self.current_file,"w",encoding="utf8").write(self.editor.get("1.0","end"))
        self.title(f"TNT IDE - {os.path.basename(self.current_file)}")

    # Input dialog handler
    def _process_inputs(self):
        while not self.input_request_q.empty():
            prompt, container, event = self.input_request_q.get_nowait()
            val = simpledialog.askstring("Input", prompt, parent=self)
            container["result"] = val or ""
            event.set()
        self.after(100, self._process_inputs)

    # Run Code
    def run_code(self):
        code = self.editor.get("1.0", "end")
        self.show_output()
        threading.Thread(target=self._run_worker, args=(code,), daemon=True).start()

    def _run_worker(self, code):
        try:
            py = translate_tnt_to_python(code)
            g = {
                "tntprint": tntprint,
                "tnt_input": tnt_input,
                "tnt_mkdir": tnt_mkdir,
                "tnt_rmdir": tnt_rmdir,
                "tnt_touch": tnt_touch,
                "tnt_ls": tnt_ls,
                "tnt_rm": tnt_rm,
            }
            exec(py, g, g)
        except Exception as e:
            tntprint("[Runtime Error]", e)

# ----------------------------
def main():
    app = TntIDE()
    app.mainloop()

if __name__ == "__main__":
    main()
