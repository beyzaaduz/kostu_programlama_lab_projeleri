import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import re, math, os

ABC = "abcçdefgğhıijklmnoöprsştuüvyz"
ORDER = {c: i for i, c in enumerate(ABC)}

TITLE = "TXT Dosyasındaki Kelime Sayılarını Heap ile Sıralama"
INFO = (
    "Ders: Programlama LAB 2  |  Proje 3  |  "
    "Dersi Veren: Dr. \u00d6\u011fr. \u00dcyesi Fulya AKDEN\u0130Z  |  "
    "Tasarlayanlar: Ecem S\u0131la KARAMUS (240501155), Beyza D\u00dcZ (240501023)"
)

C = {
    "bg": "#0b1120", "panel": "#111827", "panel2": "#1f2937",
    "header": "#020617", "text": "#e5e7eb", "muted": "#94a3b8",
    "border": "#243244", "accent": "#38bdf8", "accent2": "#0ea5e9",
    "soft": "#1e293b", "soft2": "#334155", "canvas": "#0f172a",
    "grid": "#1e293b", "node": "#1e3a8a", "node2": "#075985",
    "node_border": "#7dd3fc", "line": "#94a3b8",
    "terminal": "#020617", "terminal_text": "#bbf7d0"
}


def tr_lower(s):
    return s.translate(str.maketrans({"I": "ı", "İ": "i"})).lower()


def tr_upper(c):
    return {"ç": "Ç", "ğ": "Ğ", "ı": "I", "i": "İ", "ö": "Ö", "ş": "Ş", "ü": "Ü"}.get(c, c.upper())


def rank(c):
    c = tr_lower(c)
    return ORDER[c] if c in ORDER else 1000 + ord(c)


def clean_word(w):
    return tr_lower(w.strip().split("'")[0].split("’")[0])


def words_from_text(text):
    return re.findall(r"[A-Za-zÇĞİÖŞÜçğıöşü]+(?:['’][A-Za-zÇĞİÖŞÜçğıöşü]+)?", text)


def read_txt(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except UnicodeDecodeError:
        with open(path, "r", encoding="cp1254") as f:
            return f.read()


class WordItem:
    def __init__(self, key, display, count, order):
        self.key, self.display, self.count, self.order = key, display, count, order

    @property
    def first(self):
        return self.key[0] if self.key else ""


class WordHeap:
    def __init__(self):
        self.data, self.pos, self.order = [], {}, 0

    def better(self, a, b):
        ra, rb = rank(a.first), rank(b.first)
        return ra < rb if ra != rb else a.count > b.count if a.count != b.count else a.order < b.order

    def swap(self, i, j):
        self.data[i], self.data[j] = self.data[j], self.data[i]
        self.pos[self.data[i].key], self.pos[self.data[j].key] = i, j

    def up(self, i):
        while i:
            p = (i - 1) // 2
            if self.better(self.data[i], self.data[p]):
                self.swap(i, p)
                i = p
            else:
                break

    def down(self, i):
        n = len(self.data)
        while True:
            l, r, b = 2 * i + 1, 2 * i + 2, i
            if l < n and self.better(self.data[l], self.data[b]): b = l
            if r < n and self.better(self.data[r], self.data[b]): b = r
            if b == i: break
            self.swap(i, b)
            i = b

    def add(self, raw):
        key = clean_word(raw)
        if not key:
            return "Boş kelime atlandı"

        if key in self.pos:
            i = self.pos[key]
            self.data[i].count += 1
            self.up(i)
            self.down(self.pos[key])
            return "Kelime zaten vardı, tekrar sayısı artırıldı"

        item = WordItem(key, raw.split("'")[0].split("’")[0], 1, self.order)
        self.order += 1
        self.data.append(item)
        self.pos[key] = len(self.data) - 1
        self.up(len(self.data) - 1)
        return "Yeni kelime heap yapısına eklendi"

    def snap(self):
        return [{"display": x.display, "count": x.count, "first": x.first, "key": x.key, "order": x.order} for x in self.data]

    def copy(self):
        h = WordHeap()
        h.data = [WordItem(x.key, x.display, x.count, x.order) for x in self.data]
        h.pos = {x.key: i for i, x in enumerate(h.data)}
        h.order = self.order
        return h

    def pop(self):
        root, last = self.data[0], self.data.pop()
        del self.pos[root.key]
        if self.data:
            self.data[0] = last
            self.pos[last.key] = 0
            self.down(0)
        return root

    def ordered(self):
        h, out = self.copy(), []
        while h.data:
            out.append(h.pop())
        return out


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Programlama LAB 2 - Proje 3 | Heap ile Kelime Sayımı")
        self.geometry("1500x820")
        self.minsize(1120, 700)
        self.configure(bg=C["bg"])

        self.path, self.words, self.steps, self.final = "", [], [], []
        self.idx, self.total, self.unique, self.zoom, self.auto_fit = -1, 0, 0, 1.0, True
        self.terminal = ""

        self.make_icon()
        self.set_style()
        self.ui()
        self.draw_welcome()

    def make_icon(self):
        img = tk.PhotoImage(width=32, height=32)

        for x in range(32):
            for y in range(32):
                img.put("#0f172a", (x, y))

        def dot(cx, cy, r, col):
            for x in range(cx - r, cx + r + 1):
                for y in range(cy - r, cy + r + 1):
                    if (x - cx) ** 2 + (y - cy) ** 2 <= r * r and 0 <= x < 32 and 0 <= y < 32:
                        img.put(col, (x, y))

        def line(x1, y1, x2, y2):
            m = max(abs(x2 - x1), abs(y2 - y1), 1)
            for i in range(m + 1):
                x, y = int(x1 + (x2 - x1) * i / m), int(y1 + (y2 - y1) * i / m)
                if 0 <= x < 32 and 0 <= y < 32:
                    img.put("#e5e7eb", (x, y))

        for a, b, c, d in [(16, 8, 9, 18), (16, 8, 23, 18), (9, 18, 6, 27), (9, 18, 13, 27), (23, 18, 19, 27), (23, 18, 27, 27)]:
            line(a, b, c, d)

        dot(16, 8, 5, "#facc15")
        for x, y in [(9, 18), (23, 18), (6, 27), (13, 27), (19, 27), (27, 27)]:
            dot(x, y, 4 if y == 18 else 3, "#38bdf8")

        self.iconphoto(True, img)
        self.app_icon = img

    def set_style(self):
        s = ttk.Style(self)
        s.theme_use("clam")

        s.configure("TNotebook", background=C["panel"], borderwidth=0)
        s.configure("TNotebook.Tab", background=C["soft"], foreground=C["text"], padding=(11, 6), font=("Segoe UI", 9, "bold"))
        s.map("TNotebook.Tab", background=[("selected", C["accent"])], foreground=[("selected", "#ffffff")])

        for name in ["Vertical.TScrollbar", "Horizontal.TScrollbar"]:
            s.configure(name, background=C["soft"], troughcolor=C["panel"], bordercolor=C["border"], arrowcolor=C["text"])

    def fr(self, p, bg="panel", **kw):
        return tk.Frame(p, bg=C[bg], **kw)

    def lab(self, p, t="", bg="panel", fg="text", font=("Segoe UI", 10), **kw):
        return tk.Label(p, text=t, bg=C[bg], fg=C[fg], font=font, **kw)

    def btn(self, p, t, cmd, kind="soft", w=None):
        bg, ac, fg = (C["accent"], C["accent2"], "#ffffff") if kind == "accent" else (C["soft"], C["soft2"], C["text"])
        return tk.Button(p, text=t, command=cmd, width=w, bd=0, padx=11, pady=7, bg=bg, fg=fg,
                         activebackground=ac, activeforeground=fg, cursor="hand2", font=("Segoe UI", 9, "bold"))

    def scroll(self, p, command, orient="vertical"):
        return tk.Scrollbar(p, orient=orient, command=command, bg=C["soft"], troughcolor=C["panel"],
                            activebackground=C["soft2"], highlightthickness=0, bd=0)

    def card(self, p, title=None):
        o = self.fr(p, "panel", highlightthickness=1, highlightbackground=C["border"])
        if title:
            self.lab(o, title, font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=12, pady=(10, 0))
        b = self.fr(o, "panel")
        b.pack(fill="both", expand=True, padx=12, pady=10)
        return o, b

    def text_area(self, p, font=("Consolas", 9)):
        box = self.fr(p, "panel")
        box.pack(fill="both", expand=True)
        box.grid_rowconfigure(0, weight=1)
        box.grid_columnconfigure(0, weight=1)

        t = tk.Text(box, wrap="word", font=font, bd=0, bg=C["panel2"], fg=C["text"],
                    insertbackground=C["text"], highlightthickness=1, highlightbackground=C["border"])
        sb = self.scroll(box, t.yview)

        t.grid(row=0, column=0, sticky="nsew")
        sb.grid(row=0, column=1, sticky="ns")
        t.config(yscrollcommand=sb.set)
        return t

    def ui(self):
        h = self.fr(self, "header", height=72)
        h.pack(fill="x")
        h.pack_propagate(False)

        hl = self.fr(h, "header")
        hl.pack(fill="both", expand=True, padx=22, pady=9)

        self.lab(hl, TITLE, "header", font=("Segoe UI", 18, "bold")).config(fg="#ffffff")
        hl.winfo_children()[-1].pack(anchor="w")

        info = self.lab(hl, INFO, "header", font=("Segoe UI", 9, "bold"))
        info.config(fg="#dbeafe")
        info.pack(anchor="w", pady=(7, 0))

        main = self.fr(self, "bg")
        main.pack(fill="both", expand=True, padx=14, pady=10)

        fc, fb = self.card(main, "Dosya Seçimi ve İşlem Paneli")
        fc.pack(fill="x", pady=(0, 10))

        row = self.fr(fb)
        row.pack(fill="x")

        self.file_var = tk.StringVar()
        entry = tk.Entry(row, textvariable=self.file_var, state="readonly", bg=C["panel2"], fg=C["text"],
                         readonlybackground=C["panel2"], bd=0, insertbackground=C["text"],
                         highlightthickness=1, highlightbackground=C["border"])
        entry.pack(side="left", fill="x", expand=True, padx=(0, 8), ipady=8)

        self.btn(row, "TXT Dosyası Seç", self.select_file, "accent").pack(side="left", padx=(0, 6))
        self.btn(row, "Analizi Başlat", self.analyze, "accent").pack(side="left", padx=(0, 6))
        self.btn(row, "Terminal Çıktısı", self.open_terminal).pack(side="left")

        cont = self.fr(main, "bg")
        cont.pack(fill="both", expand=True)
        cont.grid_columnconfigure(0, minsize=390)
        cont.grid_columnconfigure(1, weight=1)
        cont.grid_rowconfigure(0, weight=1)

        left, right = self.fr(cont, "bg"), self.fr(cont, "bg")
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        right.grid(row=0, column=1, sticky="nsew")

        left.grid_rowconfigure(0, weight=34)
        left.grid_rowconfigure(1, weight=66)
        left.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=1)
        right.grid_columnconfigure(0, weight=1)

        self.left_panel(left)
        self.right_panel(right)

    def left_panel(self, p):
        c1, b1 = self.card(p, "İşlenen Kelimeler")
        c1.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        b1.grid_rowconfigure(0, weight=1)
        b1.grid_columnconfigure(0, weight=1)

        self.listbox = tk.Listbox(b1, font=("Consolas", 10), bg=C["panel2"], fg=C["text"], bd=0,
                                  highlightthickness=1, highlightbackground=C["border"],
                                  activestyle="none", selectbackground=C["accent"], exportselection=False)
        sb = self.scroll(b1, self.listbox.yview)
        self.listbox.grid(row=0, column=0, sticky="nsew")
        sb.grid(row=0, column=1, sticky="ns")
        self.listbox.config(yscrollcommand=sb.set)
        self.listbox.bind("<<ListboxSelect>>", self.pick_step)

        c2, b2 = self.card(p, "Açıklama ve Sonuç")
        c2.grid(row=1, column=0, sticky="nsew")
        b2.grid_rowconfigure(0, weight=1)
        b2.grid_columnconfigure(0, weight=1)

        tabs = ttk.Notebook(b2)
        tabs.grid(row=0, column=0, sticky="nsew")

        t1, t2 = self.fr(tabs), self.fr(tabs)
        tabs.add(t1, text="Adım Detayı")
        tabs.add(t2, text="Final Sonuç")

        self.detail = self.text_area(t1)
        self.final_text = self.text_area(t2)

    def right_panel(self, p):
        c, b = self.card(p)
        c.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        b.grid_columnconfigure(0, weight=1)

        title = self.fr(b)
        title.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        self.lab(title, "Heap Ağacı Görselleştirmesi", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        self.visual = tk.StringVar(value="Henüz analiz yapılmadı.")
        self.lab(title, "", fg="muted", font=("Segoe UI", 9), textvariable=self.visual).pack(anchor="w", pady=(6, 0))

        ctrl = self.fr(b)
        ctrl.grid(row=0, column=1, sticky="e", padx=(0, 12))

        r1, r2 = self.fr(ctrl), self.fr(ctrl)
        r1.pack(anchor="e")
        r2.pack(anchor="e", pady=(6, 0))

        for t, f in [("İlk", self.first), ("Önceki", self.prev), ("Sonraki", self.next), ("Son", self.last)]:
            self.btn(r1, t, f, w=8).pack(side="left", padx=3)

        for t, f in [("Uzaklaştır -", self.zoom_out), ("Yakınlaştır +", self.zoom_in)]:
            self.btn(r2, t, f).pack(side="left", padx=3)

        info = self.fr(b, "panel2", highlightthickness=1, highlightbackground=C["border"])
        info.grid(row=0, column=2, sticky="e")

        self.lab(info, "Anlık Adım Bilgisi", "panel2", font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=9, pady=(7, 3))

        self.v_step = tk.StringVar(value="Adım: - / -")
        self.v_word = tk.StringVar(value="Kelime: -")
        self.v_action = tk.StringVar(value="İşlem: -")
        self.v_count = tk.StringVar(value="Toplam: - | Farklı: -")

        for v in [self.v_step, self.v_word, self.v_action, self.v_count]:
            self.lab(info, "", "panel2", "muted", ("Segoe UI", 8), textvariable=v).pack(anchor="w", padx=9, pady=1)

        cc, cb = self.card(p, "Ağaç Alanı")
        cc.grid(row=1, column=0, sticky="nsew")

        cb.grid_rowconfigure(0, weight=1)
        cb.grid_columnconfigure(0, weight=1)

        self.canvas = tk.Canvas(cb, bg=C["canvas"], bd=0, highlightthickness=1, highlightbackground=C["border"])
        self.canvas.grid(row=0, column=0, sticky="nsew")

        vs, hs = self.scroll(cb, self.canvas.yview), self.scroll(cb, self.canvas.xview, "horizontal")
        vs.grid(row=0, column=1, sticky="ns")
        hs.grid(row=1, column=0, sticky="ew")

        self.canvas.config(yscrollcommand=vs.set, xscrollcommand=hs.set)
        self.canvas.bind("<Configure>", lambda e: self.redraw())
        self.canvas.bind("<ButtonPress-1>", lambda e: self.canvas.scan_mark(e.x, e.y))
        self.canvas.bind("<B1-Motion>", lambda e: self.canvas.scan_dragto(e.x, e.y, gain=1))
        self.canvas.bind("<MouseWheel>", self.wheel)

    def select_file(self):
        p = filedialog.askopenfilename(title="TXT Dosyasını Seçiniz", initialdir=os.path.expanduser("~"),
                                       filetypes=[("Metin Dosyası", "*.txt"), ("Tüm Dosyalar", "*.*")])
        if p:
            self.path = p
            self.file_var.set(p)

    def analyze(self):
        if not self.path:
            messagebox.showwarning("Uyarı", "Lütfen önce TXT dosyası seçiniz.")
            return

        try:
            self.words = words_from_text(read_txt(self.path))

            if not self.words:
                messagebox.showinfo("Bilgi", "Dosyada işlenecek kelime bulunamadı.")
                return

            h, self.steps = WordHeap(), []

            for i, w in enumerate(self.words, 1):
                act = h.add(w)
                self.steps.append({"step": i, "word": w, "action": act, "snap": h.snap(), "unique": len(h.data)})

            self.total, self.unique, self.final = len(self.words), len(h.data), h.ordered()
            self.fill_list()
            self.fill_final()
            self.make_terminal()

            self.auto_fit = True
            self.show(0)

            messagebox.showinfo("Başarılı", "Analiz tamamlandı.")

        except Exception as e:
            messagebox.showerror("Hata", f"İşlem sırasında hata oluştu:\n{e}")

    def fill_list(self):
        self.listbox.delete(0, tk.END)
        for i, w in enumerate(self.words, 1):
            self.listbox.insert(tk.END, f"{i:>3}. {w}")

    def final_output(self):
        lines = [
            "=" * 68,
            "TXT DOSYASINDAKİ KELİME SAYILARI",
            "=" * 68,
            f"Dosya yolu                  : {self.path}",
            f"Toplam okunan kelime sayısı : {self.total}",
            f"Farklı kelime sayısı        : {self.unique}",
            "=" * 68,
            ""
        ]

        last = None

        for x in self.final:
            if x.first != last:
                lines.append(f"[{tr_upper(x.first)} harfi ile başlayan kelimeler]")
                last = x.first
            lines.append(f"{x.display:<30} {x.count}")

        return "\n".join(lines + ["", "=" * 68])

    def fill_final(self):
        self.final_text.config(state="normal")
        self.final_text.delete("1.0", tk.END)
        self.final_text.insert(tk.END, self.final_output())
        self.final_text.config(state="disabled")

    def make_terminal(self):
        lines = [
            "PROGRAMLAMA LAB 2 - PROJE 3",
            "TXT DOSYASINDAKİ KELİME SAYISINI HEAP YAPISI İLE SIRALAYAN PROGRAM",
            "",
            "Dersi Veren  : Dr. \u00d6\u011fr. \u00dcyesi Fulya AKDEN\u0130Z",
            "Tasarlayanlar: Ecem S\u0131la KARAMUS (240501155), Beyza D\u00dcZ (240501023)",
            "",
            "ADIM ADIM HEAP GÜNCELLEMELERİ",
            "-" * 68
        ]

        for s in self.steps:
            lines += ["", f"{s['step']}. kelime okundu: {s['word']}", f"İşlem: {s['action']}", "Heap seviye gösterimi:"]
            lines += [f"Seviye {i}: " + " | ".join(n) for i, n in enumerate(self.levels(s["snap"]))]

        self.terminal = "\n".join(lines + ["", self.final_output()])

    def open_terminal(self):
        if not self.terminal:
            messagebox.showwarning("Uyarı", "Önce analiz başlatılmalıdır.")
            return

        w = tk.Toplevel(self)
        w.title("Terminal Çıktısı")
        w.geometry("950x650")
        w.config(bg=C["terminal"])

        try:
            w.iconphoto(True, self.app_icon)
        except Exception:
            pass

        top = tk.Frame(w, bg=C["terminal"])
        top.pack(fill="x", padx=12, pady=10)

        tk.Label(top, text="Terminal Çıktısı", bg=C["terminal"], fg=C["terminal_text"],
                 font=("Segoe UI", 14, "bold")).pack(side="left")

        tk.Button(top, text="Kopyala", command=lambda: self.copy_term(w), bg="#2563eb", fg="white", bd=0,
                  padx=12, pady=6, font=("Segoe UI", 9, "bold")).pack(side="right", padx=(6, 0))

        tk.Button(top, text="Kapat", command=w.destroy, bg="#475569", fg="white", bd=0,
                  padx=12, pady=6, font=("Segoe UI", 9, "bold")).pack(side="right")

        box = tk.Frame(w, bg=C["terminal"])
        box.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        box.grid_rowconfigure(0, weight=1)
        box.grid_columnconfigure(0, weight=1)

        t = tk.Text(box, wrap="none", font=("Consolas", 10), bd=0, bg=C["terminal"],
                    fg=C["terminal_text"], insertbackground=C["terminal_text"])
        sb_y = self.scroll(box, t.yview)
        sb_x = self.scroll(box, t.xview, "horizontal")

        t.grid(row=0, column=0, sticky="nsew")
        sb_y.grid(row=0, column=1, sticky="ns")
        sb_x.grid(row=1, column=0, sticky="ew")

        t.config(yscrollcommand=sb_y.set, xscrollcommand=sb_x.set)
        t.insert(tk.END, self.terminal)
        t.config(state="disabled")

    def copy_term(self, w):
        w.clipboard_clear()
        w.clipboard_append(self.terminal)
        messagebox.showinfo("Kopyalandı", "Terminal çıktısı panoya kopyalandı.")

    def show(self, i):
        if not self.steps or i < 0 or i >= len(self.steps):
            return

        self.idx, s = i, self.steps[i]

        self.v_step.set(f"Adım: {s['step']} / {len(self.steps)}")
        self.v_word.set(f"Kelime: {s['word']}")
        self.v_action.set(f"İşlem: {s['action']}")
        self.v_count.set(f"Toplam: {self.total} | Farklı: {s['unique']}")

        self.visual.set(f"Adım {s['step']} | Kelime: {s['word']} | Düğüm sayısı: {len(s['snap'])} | Zoom: %{int(self.zoom * 100)}")

        self.detail_text(s)
        self.draw_tree(s["snap"], s["step"], s["word"])

        self.listbox.selection_clear(0, tk.END)
        self.listbox.selection_set(i)
        self.listbox.see(i)

    def detail_text(self, s):
        lines = [
            "ADIM DETAYI",
            "-" * 45,
            f"Adım No              : {s['step']}",
            f"İşlenen Kelime       : {s['word']}",
            f"Yapılan İşlem        : {s['action']}",
            f"O anki farklı kelime : {s['unique']}",
            "",
            "HEAP SEVİYE GÖRÜNÜMÜ",
            "-" * 45
        ]

        lines += [f"Seviye {i}: " + " | ".join(n) for i, n in enumerate(self.levels(s["snap"]))]
        lines += ["", "Heap önceliği:", "1) İlk harf A-Z sıralaması", "2) Aynı harfte tekrar sayısı büyük olan", "3) Eşitlikte önce eklenen"]

        self.detail.config(state="normal")
        self.detail.delete("1.0", tk.END)
        self.detail.insert(tk.END, "\n".join(lines))
        self.detail.config(state="disabled")

    def levels(self, snap):
        out, i, lv = [], 0, 0

        while i < len(snap):
            row = []

            for _ in range(2 ** lv):
                if i >= len(snap):
                    break
                row.append(f"{snap[i]['display']} ({snap[i]['count']})")
                i += 1

            out.append(row)
            lv += 1

        return out

    def pick_step(self, e):
        s = self.listbox.curselection()
        if s:
            self.show(s[0])

    def first(self):
        self.show(0)

    def last(self):
        self.show(len(self.steps) - 1 if self.steps else -1)

    def prev(self):
        self.show(self.idx - 1)

    def next(self):
        self.show(self.idx + 1)

    def redraw(self):
        if self.auto_fit:
            self.draw_current() if self.idx >= 0 else self.draw_welcome()

    def wheel(self, e):
        if e.state & 0x0004:
            self.zoom_in() if e.delta > 0 else self.zoom_out()
        else:
            self.canvas.yview_scroll(int(-e.delta / 120), "units")

    def grid(self, w, h, g=40):
        for x in range(0, int(w) + g, g):
            self.canvas.create_line(x, 0, x, h, fill=C["grid"])
        for y in range(0, int(h) + g, g):
            self.canvas.create_line(0, y, w, y, fill=C["grid"])

    def draw_welcome(self):
        self.canvas.delete("all")

        w, h = max(self.canvas.winfo_width(), 800), max(self.canvas.winfo_height(), 500)
        self.canvas.config(bg=C["canvas"], scrollregion=(0, 0, w, h))

        self.grid(w, h)

        self.canvas.create_oval(w / 2 - 48, h / 2 - 105, w / 2 + 48, h / 2 - 9,
                                fill=C["node"], outline=C["node_border"], width=3)

        self.canvas.create_text(w / 2, h / 2 - 57, text="H", fill="#ffffff", font=("Segoe UI", 30, "bold"))
        self.canvas.create_text(w / 2, h / 2 + 32, text="Henüz bir TXT dosyası analiz edilmedi.",
                                fill=C["text"], font=("Segoe UI", 17, "bold"))
        self.canvas.create_text(w / 2, h / 2 + 68, text="Soldan dosya seçip Analizi Başlat butonuna basınız.",
                                fill=C["muted"], font=("Segoe UI", 12))

    def positions(self, snap):
        n = len(snap)
        d = int(math.log2(n)) + 1 if n else 1
        bw, bh = max(900, 2 ** (d - 1) * 227), max(520, 125 + d * 110 + 70)

        pos = {}

        for i in range(n):
            lv = int(math.log2(i + 1))
            first = 2 ** lv - 1
            inside = i - first
            cnt = 2 ** lv
            pos[i] = (bw * (inside + 1) / (cnt + 1), 125 + lv * 110)

        return pos, bw, bh

    def draw_current(self):
        if self.idx < 0:
            self.draw_welcome()
            return

        s = self.steps[self.idx]
        self.draw_tree(s["snap"], s["step"], s["word"])

    def draw_tree(self, snap, step, word):
        self.canvas.delete("all")

        pos, bw, bh = self.positions(snap)

        if self.auto_fit:
            self.zoom = max(min((self.canvas.winfo_width() - 60) / bw, (self.canvas.winfo_height() - 70) / bh, 1.15), 0.25)

        z = self.zoom
        cw, ch = self.canvas.winfo_width(), self.canvas.winfo_height()
        W, H = max(bw * z + 60, cw), max(bh * z + 60, ch)

        self.canvas.config(bg=C["canvas"], scrollregion=(0, 0, W, H))
        self.grid(W, H, 35 if z < .7 else int(45 * z))

        ox, oy = max((cw - bw * z) / 2, 30), 10
        nw, nh = max(90, 155 * z), max(38, 54 * z)

        self.canvas.create_text(W / 2, 26, text="Heap Ağacı - Adım Adım Görselleştirme",
                                fill=C["text"], font=("Segoe UI", max(11, int(17 * z)), "bold"))

        self.canvas.create_text(W / 2, 52, text=f"Adım {step} | İşlenen kelime: {word} | Zoom: %{int(z * 100)}",
                                fill=C["muted"], font=("Segoe UI", max(8, int(10 * z)), "italic"))

        for i in range(1, len(snap)):
            p = (i - 1) // 2
            x1, y1 = pos[p]
            x2, y2 = pos[i]
            self.canvas.create_line(x1 * z + ox, y1 * z + oy + nh / 2,
                                    x2 * z + ox, y2 * z + oy - nh / 2,
                                    fill=C["line"], width=max(1, int(2 * z)))

        for i, item in enumerate(snap):
            x, y = pos[i]
            x, y = x * z + ox, y * z + oy
            x1, y1, x2, y2 = x - nw / 2, y - nh / 2, x + nw / 2, y + nh / 2

            fill = C["node"] if int(math.log2(i + 1)) % 2 == 0 else C["node2"]
            self.round_rect(x1, y1, x2, y2, max(8, int(13 * z)), fill)

            self.canvas.create_oval(x1 - 10, y1 - 10, x1 + 10, y1 + 10, fill=C["panel"], outline=C["border"])
            self.canvas.create_text(x1, y1, text=str(i), fill=C["muted"], font=("Segoe UI", max(8, int(9 * z)), "bold"))
            self.canvas.create_text(x, y - 6 * z, text=f"{item['display']} ({item['count']})",
                                    fill="#ffffff", font=("Segoe UI", max(8, int(10 * z)), "bold"))
            self.canvas.create_text(x, y + 13 * z, text=f"ilk harf: {tr_upper(item['first'])}",
                                    fill=C["muted"], font=("Segoe UI", max(7, int(8 * z))))

        self.visual.set(f"Adım {step} | Kelime: {word} | Düğüm sayısı: {len(snap)} | Zoom: %{int(self.zoom * 100)}")

    def round_rect(self, x1, y1, x2, y2, r, fill):
        p = [
            x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
            x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
            x1, y2, x1, y2 - r, x1, y1 + r, x1, y1
        ]
        self.canvas.create_polygon(p, smooth=True, fill=fill, outline=C["node_border"], width=2)

    def zoom_in(self):
        self.auto_fit = False
        self.zoom = min(2.5, self.zoom + .12)
        self.draw_current()

    def zoom_out(self):
        self.auto_fit = False
        self.zoom = max(.25, self.zoom - .12)
        self.draw_current()


if __name__ == "__main__":
    App().mainloop()