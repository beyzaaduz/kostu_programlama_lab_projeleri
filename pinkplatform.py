import sqlite3, re, tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime, timedelta

THEME = {
    "ana_resmi_bg": "#FFF0F5", "vurgu_pembe": "#FF69B4", "yumusak_pembe": "#FFB6C1",
    "formal_yazi": "#4B0082", "beyaz": "#FFFFFF",
    "font_baslik": ("Georgia", 16, "bold"), "font_standart": ("Verdana", 9)
}

class Database:
    def __init__(self):
        self.conn = sqlite3.connect("pink_netflix_final_v5.db")
        self.cursor = self.conn.cursor()
        self.setup()
        self.seed_expanded_data()

    def setup(self):
        self.cursor.executescript('''
            CREATE TABLE IF NOT EXISTS Rol (id INTEGER PRIMARY KEY, ad TEXT);
            CREATE TABLE IF NOT EXISTS Tur (id INTEGER PRIMARY KEY AUTOINCREMENT, ad TEXT UNIQUE);
            CREATE TABLE IF NOT EXISTS Kullanici (
                id INTEGER PRIMARY KEY AUTOINCREMENT, ad TEXT, soyad TEXT, email TEXT UNIQUE,
                sifre TEXT, dogum_tarihi TEXT, cinsiyet TEXT, ulke TEXT, rol_id INTEGER,
                aktif INTEGER DEFAULT 1, FOREIGN KEY(rol_id) REFERENCES Rol(id));
            CREATE TABLE IF NOT EXISTS Program (
                id INTEGER PRIMARY KEY AUTOINCREMENT, ad TEXT, tip TEXT, aciklama TEXT,
                yayin_yili INTEGER, bolum_sayisi INTEGER, uzunluk INTEGER,
                ortalama_puan REAL DEFAULT 0, izlenme_sayisi INTEGER DEFAULT 0);
            CREATE TABLE IF NOT EXISTS ProgramTur (program_id INTEGER, tur_id INTEGER, PRIMARY KEY(program_id, tur_id));
            CREATE TABLE IF NOT EXISTS KullaniciTur (kullanici_id INTEGER, tur_id INTEGER, PRIMARY KEY(kullanici_id, tur_id));
            CREATE TABLE IF NOT EXISTS Favori (kullanici_id INTEGER, program_id INTEGER, PRIMARY KEY(kullanici_id, program_id));
            CREATE TABLE IF NOT EXISTS IzlemeLog (
                id INTEGER PRIMARY KEY AUTOINCREMENT, kullanici_id INTEGER, program_id INTEGER,
                puan INTEGER, tarih TEXT, izlenen_bolum INTEGER DEFAULT 1,
                izleme_suresi INTEGER DEFAULT 0, tamamlandi INTEGER DEFAULT 0);
            CREATE TABLE IF NOT EXISTS KullaniciIlerleme (
                kullanici_id INTEGER, program_id INTEGER,
                son_bolum INTEGER DEFAULT 1, kalinan_sure INTEGER DEFAULT 0,
                PRIMARY KEY(kullanici_id, program_id));
            CREATE TABLE IF NOT EXISTS KullaniciProgram (kullanici_id INTEGER, program_id INTEGER, PRIMARY KEY(kullanici_id, program_id));
            CREATE TABLE IF NOT EXISTS Bolum (id INTEGER PRIMARY KEY AUTOINCREMENT, program_id INTEGER, bolum_no INTEGER, sure INTEGER DEFAULT 45);
            CREATE TABLE IF NOT EXISTS OturumLog (id INTEGER PRIMARY KEY AUTOINCREMENT, kullanici_id INTEGER, giris_tarihi TEXT, cikis_tarihi TEXT);
        ''')
        self.cursor.execute("INSERT OR IGNORE INTO Rol VALUES (1, 'Yönetici'), (2, 'Kullanıcı')")
        self.conn.commit()

    def seed_expanded_data(self):
        for t in ['Romantik Komedi', 'Drama', 'Bilim Kurgu', 'Aksiyon', 'Belgesel', 'Korku']:
            self.cursor.execute("INSERT OR IGNORE INTO Tur (ad) VALUES (?)", (t,))

        content_data = {
            'Romantik Komedi': [
                ('How to Lose a Guy in 10 Days', 'Film', 'Resmi bir bahis hikayesi.', 2003, 1, 116, 7.4),
                ('Pretty Woman', 'Film', 'Modern bir klasik.', 1990, 1, 119, 7.0),
                ('Clueless', 'Film', 'Lise hayatı ve moda.', 1995, 1, 97, 6.9),
                ('The Proposal', 'Film', 'Ofis içi zorunlu evlilik.', 2009, 1, 108, 6.7),
                ('10 Things I Hate About You', 'Film', 'Shakespeare modernizmi.', 1999, 1, 97, 7.3),
                ('Friends', 'Dizi', '6 arkadaşın hayatı.', 1994, 236, 22, 8.9),
                ('Emily in Paris', 'Dizi', 'Paris ve pazarlama.', 2020, 40, 30, 6.9),
                ('Jane the Virgin', 'Dizi', 'Modern bir telenovela.', 2014, 100, 42, 7.9),
                ('New Girl', 'Dizi', 'Özgün bir ev arkadaşlığı.', 2011, 146, 22, 7.7),
                ('HIMYM', 'Dizi', 'Anlatılan bir aşk hikayesi.', 2005, 208, 22, 8.3),
            ],
            'Drama': [
                ('The Shawshank Redemption', 'Film', 'Umut ve dostluk.', 1994, 1, 142, 9.3),
                ('The Godfather', 'Film', 'Mafya ailesi draması.', 1972, 1, 175, 9.2),
                ('Parasite', 'Film', 'Sınıf farkı eleştirisi.', 2019, 1, 132, 8.5),
                ('Schindler List', 'Film', 'Tarihi bir kurtarış.', 1993, 1, 195, 9.0),
                ('Forrest Gump', 'Film', 'Hayat bir kutu çikolatadır.', 1994, 1, 142, 8.8),
                ('Breaking Bad', 'Dizi', 'Kimya öğretmeninden barona.', 2008, 62, 47, 9.5),
                ('The Crown', 'Dizi', 'Kraliyet ailesinin iç yüzü.', 2016, 60, 58, 8.7),
                ('Succession', 'Dizi', 'Medya imparatorluğu kavgası.', 2018, 39, 60, 8.9),
                ('This Is Us', 'Dizi', 'Duygusal aile bağları.', 2016, 106, 42, 7.9),
                ('Mad Men', 'Dizi', '60lar reklam dünyası.', 2007, 92, 47, 8.6),
            ],
            'Bilim Kurgu': [
                ('Inception', 'Film', 'Rüya içinde rüya.', 2010, 1, 148, 8.8),
                ('Interstellar', 'Film', 'Uzay ve zaman algısı.', 2014, 1, 169, 8.6),
                ('Arrival', 'Film', 'Dilbilim ve temas.', 2016, 1, 116, 7.9),
                ('Blade Runner 2049', 'Film', 'Yapay zeka etiği.', 2017, 1, 164, 8.0),
                ('The Matrix', 'Film', 'Simülasyon teorisi.', 1999, 1, 136, 8.7),
                ('Black Mirror', 'Dizi', 'Teknoloji distopyası.', 2011, 27, 60, 8.8),
                ('Stranger Things', 'Dizi', '80ler gizemi.', 2016, 42, 50, 8.7),
                ('Dark', 'Dizi', 'Zaman döngüsü bilmecesi.', 2017, 26, 60, 8.8),
                ('Westworld', 'Dizi', 'Yapay zeka isyanı.', 2016, 36, 60, 8.6),
                ('The Expanse', 'Dizi', 'Güneş sistemi politikası.', 2015, 62, 45, 8.5),
            ],
            'Aksiyon': [
                ('John Wick', 'Film', 'Emekli suikastçı.', 2014, 1, 101, 7.4),
                ('Mad Max: Fury Road', 'Film', 'Çölde hayatta kalma.', 2015, 1, 120, 8.1),
                ('The Dark Knight', 'Film', 'Batman ve Joker.', 2008, 1, 152, 9.0),
                ('Top Gun: Maverick', 'Film', 'Hava kuvvetleri aksiyonu.', 2022, 1, 130, 8.3),
                ('Gladiator', 'Film', 'Roma arenasında intikam.', 2000, 1, 155, 8.5),
                ('The Boys', 'Dizi', 'Kozmik süper kahramanlar.', 2019, 32, 60, 8.7),
                ('Reacher', 'Dizi', 'Yalnız bir dedektif.', 2022, 16, 50, 7.9),
                ('Daredevil', 'Dizi', 'Adalet kördür.', 2015, 39, 54, 8.6),
                ('Vikings', 'Dizi', 'Kuzeyli savaşçılar.', 2013, 89, 44, 8.5),
                ('Cobra Kai', 'Dizi', 'Eski rakiplerin dönüşü.', 2018, 50, 30, 8.5),
            ],
            'Belgesel': [
                ('Our Planet', 'Film', 'Doğa harikaları.', 2019, 1, 90, 9.3),
                ('13th', 'Film', 'Siyasi adalet analizi.', 2016, 1, 100, 8.2),
                ('My Octopus Teacher', 'Film', 'Bir ahtapotla dostluk.', 2020, 1, 85, 8.1),
                ('Icarus', 'Film', 'Spor dünyasında doping.', 2017, 1, 121, 7.9),
                ('The Social Dilemma', 'Film', 'Sosyal medya etkisi.', 2020, 1, 94, 7.6),
                ('Planet Earth', 'Dizi', 'Dünyanın keşfi.', 2006, 11, 50, 9.4),
                ('The Last Dance', 'Dizi', 'Michael Jordan ve Bulls.', 2020, 10, 50, 9.1),
                ('Formula 1: Drive to Survive', 'Dizi', 'Yarış dünyası.', 2019, 50, 40, 8.2),
                ("Chef's Table", 'Dizi', 'Dünyaca ünlü şefler.', 2015, 30, 50, 8.6),
                ('Wild Wild Country', 'Dizi', 'Bir tarikatın hikayesi.', 2018, 6, 60, 8.2),
            ],
            'Korku': [
                ('The Conjuring', 'Film', 'Paranormal olaylar.', 2013, 1, 112, 7.5),
                ('Get Out', 'Film', 'Psikolojik gerilim.', 2017, 1, 104, 7.7),
                ('Hereditary', 'Film', 'Aile mirası korkusu.', 2018, 1, 127, 7.3),
                ('A Quiet Place', 'Film', 'Sessiz kalma savaşı.', 2018, 1, 90, 7.5),
                ('IT', 'Film', "Pennywise'ın dönüşü.", 2017, 1, 135, 6.9),
                ('The Haunting of Hill House', 'Dizi', 'Hayaletli bir ev.', 2018, 10, 60, 8.6),
                ('Midnight Mass', 'Dizi', 'Gizemli bir ada.', 2021, 7, 60, 7.8),
                ('American Horror Story', 'Dizi', 'Her sezon farklı bir dehşet.', 2011, 120, 50, 8.0),
                ('The Walking Dead', 'Dizi', 'Zombi kıyameti.', 2010, 177, 45, 8.2),
                ('Channel Zero', 'Dizi', 'İnternet korku hikayeleri.', 2016, 24, 45, 7.3),
            ]
        }

        for tur_ad, items in content_data.items():
            tid = self.cursor.execute("SELECT id FROM Tur WHERE ad = ?", (tur_ad,)).fetchone()[0]
            for item in items:
                mevcut = self.cursor.execute("SELECT id FROM Program WHERE ad = ?", (item[0],)).fetchone()
                if not mevcut:
                    self.cursor.execute(
                        "INSERT INTO Program (ad,tip,aciklama,yayin_yili,bolum_sayisi,uzunluk,ortalama_puan) VALUES (?,?,?,?,?,?,?)", item)
                    self.cursor.execute("INSERT OR IGNORE INTO ProgramTur VALUES (?,?)", (self.cursor.lastrowid, tid))
                else:
                    self.cursor.execute("UPDATE Program SET ortalama_puan=? WHERE id=? AND ortalama_puan=0", (item[6], mevcut[0]))
                    self.cursor.execute("INSERT OR IGNORE INTO ProgramTur VALUES (?,?)", (mevcut[0], tid))

        self.cursor.execute("INSERT OR IGNORE INTO Kullanici (ad,email,sifre,rol_id) VALUES (?,?,?,?)", ('Yönetici','admin@pink.com','pink123',1))
        self.conn.commit()


class App:
    def __init__(self, root):
        self.db = Database()
        self.root = root
        self.root.title("Pink Platform | Kurumsal İçerik Sistemi ✨")
        self.root.geometry("1200x850")
        self.root.configure(bg=THEME["ana_resmi_bg"])
        self.current_user = None
        self.temp_selected_genres = []
        self.show_login()

    def clear(self):
        for w in self.root.winfo_children(): w.destroy()

    def formal_btn(self, master, text, command, primary=True):
        color = THEME["vurgu_pembe"] if primary else THEME["yumusak_pembe"]
        return tk.Button(master, text=text, command=command, bg=color, fg=THEME["beyaz"],
                         font=THEME["font_standart"], relief=tk.FLAT, padx=15, pady=6, cursor="hand2")

    def lbl(self, master, text, **kw):
        return tk.Label(master, text=text, bg=kw.pop("bg", THEME["beyaz"]), **kw)

    def scrolled_canvas(self, master):
        canvas = tk.Canvas(master, bg=THEME["beyaz"])
        scroll = tk.Scrollbar(master, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=THEME["beyaz"])
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        return canvas, inner

    def finalize_canvas(self, canvas, inner):
        inner.update_idletasks()
        canvas.config(scrollregion=canvas.bbox("all"))

    def show_login(self):
        self.clear()
        c = tk.Frame(self.root, bg=THEME["beyaz"], padx=50, pady=50, bd=1, relief=tk.SOLID)
        c.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        tk.Label(c, text="SİSTEME GİRİŞ YAPIN", font=THEME["font_baslik"], bg=THEME["beyaz"], fg=THEME["vurgu_pembe"]).pack(pady=20)
        tk.Label(c, text="E-Posta Adresi:", bg=THEME["white"] if "white" in THEME else THEME["beyaz"]).pack(anchor=tk.W)
        email_ent = tk.Entry(c, width=35); email_ent.pack(pady=5)
        tk.Label(c, text="Şifre:", bg=THEME["beyaz"]).pack(anchor=tk.W)
        pass_ent = tk.Entry(c, width=35, show="●"); pass_ent.pack(pady=5)

        def login_process():
            email, password = email_ent.get().strip(), pass_ent.get()
            if not email or not password:
                return messagebox.showwarning("Eksik Bilgi", "E-posta ve şifre alanları boş bırakılamaz.")
            if not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email):
                return messagebox.showerror("Hatalı Format", "Geçerli bir e-posta adresi giriniz.")
            u = self.db.cursor.execute("SELECT * FROM Kullanici WHERE email=?", (email,)).fetchone()
            if not u: messagebox.showerror("Hatalı Veri", "E-posta adresi kayıtlı değil.")
            elif u[4] != password: messagebox.showerror("Hatalı Şifre", "Şifre hatalıdır.")
            elif u[9] == 0: messagebox.showerror("Hesap Pasif", "Hesabınız pasif durumda. Yönetici ile iletişime geçin.")
            else:
                self.current_user = u
                self.db.cursor.execute("INSERT INTO OturumLog (kullanici_id,giris_tarihi) VALUES (?,?)", (u[0], datetime.now().strftime("%d.%m.%Y %H:%M")))
                self.db.conn.commit()
                self.show_admin_panel() if u[8] == 1 else self.show_home()

        self.formal_btn(c, "OTURUM AÇ", login_process).pack(pady=15)
        tk.Button(c, text="Kayıt Ol ✨", command=self.show_register, bg=THEME["beyaz"], bd=0).pack()

    def show_register(self):
        self.clear()
        c = tk.Frame(self.root, bg=THEME["beyaz"], padx=40, pady=30, bd=1, relief=tk.SOLID)
        c.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        tk.Label(c, text="RESMİ KAYIT FORMU", font=THEME["font_baslik"], bg=THEME["beyaz"], fg=THEME["vurgu_pembe"]).pack(pady=10)

        self.reg_entries = {}
        for l, t in [("Ad","entry"),("Soyad","entry"),("E-mail","entry"),("Şifre","pass"),("Şifre Tekrar","pass"),("Doğum Tarihi (GG.AA.YYYY)","entry")]:
            tk.Label(c, text=f"{l}:", bg=THEME["beyaz"]).pack(anchor=tk.W)
            e = tk.Entry(c, width=40, show="●" if t=="pass" else None); e.pack(pady=2)
            self.reg_entries[l] = e

        tk.Label(c, text="Cinsiyet:", bg=THEME["beyaz"]).pack(anchor=tk.W)
        self.cinsiyet_cb = ttk.Combobox(c, values=["Kadın","Erkek","Diğer"], width=37); self.cinsiyet_cb.pack(pady=2)
        tk.Label(c, text="Ülke:", bg=THEME["beyaz"]).pack(anchor=tk.W)
        self.country_cb = ttk.Combobox(c, values=["Türkiye","Almanya","ABD","İngiltere","Fransa"], width=37); self.country_cb.pack(pady=2)

        self.formal_btn(c, "Tür Seçimi (En Az 3)", self.open_genre_selection).pack(pady=10)
        self.genre_status_lbl = tk.Label(c, text="Seçilen: 0", bg=THEME["beyaz"]); self.genre_status_lbl.pack()
        self.formal_btn(c, "KAYDI TAMAMLA", self.process_registration).pack(pady=10)
        tk.Button(c, text="← Giriş Ekranına Dön", command=self.show_login, bg=THEME["beyaz"], bd=0).pack()

    def open_genre_selection(self):
        win = tk.Toplevel(self.root)
        win.title("Tür Seçimi"); win.geometry("300x480"); win.resizable(False, False)
        win.configure(bg=THEME["ana_resmi_bg"]); win.grab_set()
        tk.Label(win, text="En az 3 tür seçiniz:", bg=THEME["ana_resmi_bg"], font=("Verdana",9,"bold")).pack(pady=15)
        self._genre_bool_vars = {}
        for tid, tname in self.db.cursor.execute("SELECT MIN(id), ad FROM Tur GROUP BY ad ORDER BY ad").fetchall():
            bv = tk.BooleanVar(master=win, value=(tid in self.temp_selected_genres))
            self._genre_bool_vars[tid] = bv
            tk.Checkbutton(win, text=tname, variable=bv, bg=THEME["ana_resmi_bg"], anchor=tk.W).pack(anchor=tk.W, padx=60)
        def save():
            self.temp_selected_genres = [tid for tid, bv in self._genre_bool_vars.items() if bv.get()]
            self.genre_status_lbl.config(text=f"Seçilen: {len(self.temp_selected_genres)}")
            win.grab_release(); win.destroy()
        self.formal_btn(win, "ONAYLA", save).pack(pady=20)

    def process_registration(self):
        d = {k: v.get() for k, v in self.reg_entries.items()}
        u, c = self.country_cb.get(), self.cinsiyet_cb.get()
        if any(not v for v in d.values()) or not u or not c:
            return messagebox.showwarning("Hata", "Tüm alanları doldurun.")
        if not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', d["E-mail"]):
            return messagebox.showerror("Hatalı Format", "Geçerli bir e-posta adresi giriniz.")
        if len(d["Şifre"]) < 6:
            return messagebox.showwarning("Güvenlik", "Şifre en az 6 karakter olmalıdır.")
        if d["Şifre"] != d["Şifre Tekrar"]:
            return messagebox.showwarning("Hata", "Şifreler uyuşmuyor.")
        if len(self.temp_selected_genres) < 3:
            return messagebox.showwarning("Hata", "En az 3 tür seçiniz.")
        try:
            b = datetime.strptime(d["Doğum Tarihi (GG.AA.YYYY)"], "%d.%m.%Y")
            if b > datetime.now(): return messagebox.showerror("Hata", "Doğum tarihi bugünden büyük olamaz.")
        except: return messagebox.showerror("Hata", "Format: GG.AA.YYYY olmalıdır.")
        try:
            self.db.cursor.execute(
                "INSERT INTO Kullanici (ad,soyad,email,sifre,dogum_tarihi,cinsiyet,ulke,rol_id) VALUES (?,?,?,?,?,?,?,?)",
                (d["Ad"],d["Soyad"],d["E-mail"],d["Şifre"],d["Doğum Tarihi (GG.AA.YYYY)"],c,u,2))
            uid = self.db.cursor.lastrowid
            for tid in self.temp_selected_genres:
                self.db.cursor.execute("INSERT OR IGNORE INTO KullaniciTur VALUES (?,?)", (uid, tid))
            self.db.conn.commit()
            messagebox.showinfo("Başarılı", "Kayıt başarıyla tamamlandı.")
            self.show_registration_recommendations(uid, self.temp_selected_genres)
            self.temp_selected_genres = []
        except Exception as e:
            messagebox.showerror("Hata", "Bu e-posta adresi zaten kullanımda." if "UNIQUE" in str(e) else str(e))

    def show_registration_recommendations(self, uid, selected_genres):
        win = tk.Toplevel(self.root)
        win.title("Sizin İçin Öneriler ✨"); win.geometry("600x500"); win.configure(bg=THEME["beyaz"])
        tk.Label(win, text="SİZİN İÇİN ÖNERİLER ✨", font=THEME["font_baslik"], bg=THEME["beyaz"], fg=THEME["vurgu_pembe"]).pack(pady=15)
        tk.Label(win, text="Seçtiğiniz türlere göre en yüksek puanlı içerikler:", bg=THEME["beyaz"], font=("Verdana",9,"italic")).pack()
        frame = tk.Frame(win, bg=THEME["beyaz"]); frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        for tid in selected_genres[:3]:
            tur_ad = self.db.cursor.execute("SELECT ad FROM Tur WHERE id=?", (tid,)).fetchone()[0]
            icerikler = self.db.cursor.execute(
                "SELECT p.ad,p.tip,p.ortalama_puan FROM Program p JOIN ProgramTur pt ON p.id=pt.program_id WHERE pt.tur_id=? ORDER BY p.ortalama_puan DESC LIMIT 2", (tid,)).fetchall()
            tk.Label(frame, text=f"🎬 {tur_ad}", font=("Verdana",9,"bold"), bg=THEME["beyaz"], fg=THEME["formal_yazi"]).pack(anchor=tk.W, pady=(8,2))
            for ic in icerikler:
                tk.Label(frame, text=f"  • {ic[0]} ({ic[1]}) - ⭐ {ic[2]:.1f}", bg=THEME["beyaz"]).pack(anchor=tk.W)
        self.formal_btn(win, "GİRİŞ SAYFASINA GİT", lambda: [win.destroy(), self.show_login()]).pack(pady=20)

    def show_home(self):
        self.clear()
        top = tk.Frame(self.root, bg=THEME["vurgu_pembe"], height=70); top.pack(fill=tk.X)
        tk.Label(top, text="PINK PLATFORM", bg=THEME["vurgu_pembe"], fg="white", font=THEME["font_baslik"]).pack(side=tk.LEFT, padx=30)
        for txt, cmd in [("ÖNERİLER 💡", self.show_recommendations), ("GEÇMİŞ 📜", self.show_history),
                          ("FAVORİLER ✨", self.show_favorites), ("PROFİL 👤", self.show_profile)]:
            self.formal_btn(top, txt, cmd, False).pack(side=tk.RIGHT, padx=5)

        f_bar = tk.Frame(self.root, bg=THEME["yumusak_pembe"], pady=8); f_bar.pack(fill=tk.X)
        row1 = tk.Frame(f_bar, bg=THEME["yumusak_pembe"]); row1.pack(fill=tk.X, padx=10)

        tk.Label(row1, text="Ad:", bg=THEME["yumusak_pembe"]).pack(side=tk.LEFT)
        self.search_ent = tk.Entry(row1, width=12); self.search_ent.pack(side=tk.LEFT, padx=3)
        tk.Label(row1, text="Tip:", bg=THEME["yumusak_pembe"]).pack(side=tk.LEFT)
        self.type_cb = ttk.Combobox(row1, values=["Hepsi","Film","Dizi"], width=6); self.type_cb.set("Hepsi"); self.type_cb.pack(side=tk.LEFT, padx=3)
        turs = ["Tüm Türler"] + [t[1] for t in self.db.cursor.execute("SELECT * FROM Tur").fetchall()]
        tk.Label(row1, text="Tür:", bg=THEME["yumusak_pembe"]).pack(side=tk.LEFT)
        self.genre_cb = ttk.Combobox(row1, values=turs, width=12); self.genre_cb.set("Tüm Türler"); self.genre_cb.pack(side=tk.LEFT, padx=3)
        tk.Label(row1, text="Yıl:", bg=THEME["yumusak_pembe"]).pack(side=tk.LEFT)
        self.year_ent = tk.Entry(row1, width=6); self.year_ent.pack(side=tk.LEFT, padx=3)
        tk.Label(row1, text="Min Puan:", bg=THEME["yumusak_pembe"]).pack(side=tk.LEFT)
        self.min_puan_ent = tk.Entry(row1, width=4); self.min_puan_ent.pack(side=tk.LEFT, padx=3)
        self.formal_btn(row1, "FİLTRELE", self.apply_filters).pack(side=tk.LEFT, padx=5)
        self.formal_btn(row1, "EN YÜKSEK PUANLILAR ⭐", self.load_top_rated).pack(side=tk.LEFT, padx=3)
        self.formal_btn(row1, "EN ÇOK İZLENENLER 👁", self.load_most_watched).pack(side=tk.LEFT, padx=3)

        self.content_container = tk.Frame(self.root, bg=THEME["ana_resmi_bg"]); self.content_container.pack(fill=tk.BOTH, expand=True)
        self.load_contents()

    def apply_filters(self):
        query = "SELECT p.*, GROUP_CONCAT(DISTINCT t.ad) as turler FROM Program p LEFT JOIN ProgramTur pt ON p.id=pt.program_id LEFT JOIN Tur t ON pt.tur_id=t.id"
        params, cond = [], []
        term, ptype, genre, year, min_puan = self.search_ent.get(), self.type_cb.get(), self.genre_cb.get(), self.year_ent.get(), self.min_puan_ent.get()
        if term:
            cond.append("(p.ad LIKE ? OR p.aciklama LIKE ? OR t.ad LIKE ?)")
            params.extend([f"%{term}%", f"%{term}%", f"%{term}%"])
        if ptype != "Hepsi": cond.append("p.tip = ?"); params.append(ptype)
        if genre != "Tüm Türler": cond.append("t.ad = ?"); params.append(genre)
        if year.strip():
            try: cond.append("p.yayin_yili = ?"); params.append(int(year.strip()))
            except: pass
        if min_puan.strip():
            try: cond.append("p.ortalama_puan >= ?"); params.append(float(min_puan.strip()))
            except: pass
        if cond: query += " WHERE " + " AND ".join(cond)
        self.load_contents(query + " GROUP BY p.id", params)

    def load_top_rated(self):
        self.load_contents("SELECT p.*, GROUP_CONCAT(DISTINCT t.ad) as turler FROM Program p LEFT JOIN ProgramTur pt ON p.id=pt.program_id LEFT JOIN Tur t ON pt.tur_id=t.id GROUP BY p.id ORDER BY ortalama_puan DESC LIMIT 10")

    def load_most_watched(self):
        self.load_contents("SELECT p.*, GROUP_CONCAT(DISTINCT t.ad) as turler FROM Program p LEFT JOIN ProgramTur pt ON p.id=pt.program_id LEFT JOIN Tur t ON pt.tur_id=t.id GROUP BY p.id ORDER BY izlenme_sayisi DESC LIMIT 10")

    def load_contents(self, query=None, params=()):
        if query is None:
            query = "SELECT p.*, GROUP_CONCAT(DISTINCT t.ad) as turler FROM Program p LEFT JOIN ProgramTur pt ON p.id=pt.program_id LEFT JOIN Tur t ON pt.tur_id=t.id GROUP BY p.id"
        for w in self.content_container.winfo_children(): w.destroy()
        canvas = tk.Canvas(self.content_container, bg=THEME["ana_resmi_bg"])
        scroll = tk.Scrollbar(self.content_container, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=THEME["ana_resmi_bg"])
        canvas.create_window((0,0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True); scroll.pack(side=tk.RIGHT, fill=tk.Y)
        for p in self.db.cursor.execute(query, params).fetchall():
            f = tk.Frame(inner, bg=THEME["beyaz"], bd=1, relief=tk.SOLID, padx=15, pady=10); f.pack(fill=tk.X, padx=50, pady=5)
            tk.Label(f, text=f"{p[1].upper()} ({p[2]})", font=("Verdana",10,"bold"), bg=THEME["beyaz"], fg=THEME["formal_yazi"]).pack(anchor=tk.W)
            tk.Label(f, text=f"Tür: {p[9]} | Yayın: {p[4]} | Bölüm: {p[5]} | Süre: {p[6]} dk | İzlenme: {p[8]}", bg=THEME["beyaz"], font=("Verdana",8,"italic")).pack(anchor=tk.W)
            tk.Label(f, text=f"⭐ {p[7]:.1f}", bg=THEME["beyaz"], font=("Verdana",8,"bold"), fg=THEME["vurgu_pembe"]).pack(anchor=tk.W)
            self.formal_btn(f, "DETAY / İZLE 🎬", lambda x=p: self.show_content_detail(x)).pack(side=tk.RIGHT, padx=5)
        inner.update_idletasks(); canvas.config(scrollregion=canvas.bbox("all"))

    def show_content_detail(self, p):
        win = tk.Toplevel(self.root)
        win.title(f"{p[1]} - İçerik Detayı"); win.geometry("650x750"); win.configure(bg=THEME["beyaz"])
        tk.Label(win, text=p[1].upper(), font=THEME["font_baslik"], bg=THEME["beyaz"], fg=THEME["vurgu_pembe"]).pack(pady=15)
        info_frame = tk.Frame(win, bg=THEME["beyaz"], padx=20); info_frame.pack(fill=tk.X)
        for lbl, val in [("Açıklama:",p[3]),("Program Tipi:",p[2]),("Türler:",p[9]),("Bölüm Sayısı:",p[5]),
                          ("Bölüm Uzunluğu:",f"{p[6]} Dakika"),("Yayın Yılı:",p[4]),
                          ("Ortalama Puan:",f"⭐ {p[7]:.1f}"),("Toplam İzlenme:",f"👁 {p[8]}")]:
            row = tk.Frame(info_frame, bg=THEME["beyaz"]); row.pack(fill=tk.X, pady=2)
            tk.Label(row, text=lbl, font=("Verdana",9,"bold"), bg=THEME["beyaz"], width=15, anchor=tk.W).pack(side=tk.LEFT)
            tk.Label(row, text=str(val), font=("Verdana",9), bg=THEME["beyaz"], wraplength=400, justify=tk.LEFT).pack(side=tk.LEFT)
        tk.Frame(win, height=2, bg=THEME["ana_resmi_bg"]).pack(fill=tk.X, pady=10)
        user_log = self.db.cursor.execute("SELECT puan,tarih FROM IzlemeLog WHERE kullanici_id=? AND program_id=? ORDER BY id DESC", (self.current_user[0],p[0])).fetchone()
        tk.Label(win, text="Daha önce izlediniz ✅" if user_log else "Henüz izlemediniz ❌", font=("Verdana",9,"italic"), bg=THEME["beyaz"]).pack()
        if user_log:
            tk.Label(win, text=f"Sizin Puanınız: ⭐ {user_log[0]} (Tarih: {user_log[1]})", bg=THEME["beyaz"], fg=THEME["formal_yazi"]).pack()
        if p[2] == "Dizi":
            tk.Label(win, text="--- Dizi İlerleme Durumu ---", font=("Verdana",9,"bold"), bg=THEME["beyaz"]).pack(pady=(10,0))
            progress = self.db.cursor.execute("SELECT son_bolum,kalinan_sure FROM KullaniciIlerleme WHERE kullanici_id=? AND program_id=?", (self.current_user[0],p[0])).fetchone()
            last_ep = progress[0] if progress else 1
            last_min = progress[1] if progress else 0
            tk.Label(win, text=f"Kaldığınız Bölüm: {last_ep}. Bölüm | Süre: {last_min}. dakika", bg=THEME["beyaz"]).pack()
            ep_frame = tk.Frame(win, bg=THEME["beyaz"]); ep_frame.pack(pady=5)
            tk.Label(ep_frame, text="Bölüm Seç:", bg=THEME["beyaz"]).pack(side=tk.LEFT)
            ep_cb = ttk.Combobox(ep_frame, values=list(range(1, p[5]+1)), width=5); ep_cb.set(last_ep); ep_cb.pack(side=tk.LEFT, padx=5)
            self.formal_btn(win, "KALDIĞIM YERDEN DEVAM ET", lambda: self.watch_content(p, ep_cb.get(), last_min)).pack(pady=5)
        btn_frame = tk.Frame(win, bg=THEME["beyaz"]); btn_frame.pack(pady=20)
        is_fav = self.is_favorite(p[0])
        self.formal_btn(btn_frame, "FAVORİDEN ÇIKAR 💔" if is_fav else "FAVORİYE EKLE ✨",
                        lambda: [self.toggle_favorite(p), win.destroy(), self.show_content_detail(p)], False).pack(side=tk.LEFT, padx=5)
        self.formal_btn(btn_frame, "İÇERİĞİ İZLE 🎬", lambda: self.watch_content(p)).pack(side=tk.LEFT, padx=5)

    def is_favorite(self, pid):
        return self.db.cursor.execute("SELECT 1 FROM Favori WHERE kullanici_id=? AND program_id=?", (self.current_user[0], pid)).fetchone()

    def toggle_favorite(self, p):
        if self.is_favorite(p[0]):
            self.db.cursor.execute("DELETE FROM Favori WHERE kullanici_id=? AND program_id=?", (self.current_user[0], p[0]))
        else:
            self.db.cursor.execute("INSERT INTO Favori VALUES (?,?)", (self.current_user[0], p[0]))
        self.db.conn.commit(); self.load_contents()

    def watch_content(self, p, start_ep=1, start_min=0):
        if p[2] == "Dizi":
            progress = self.db.cursor.execute("SELECT son_bolum,kalinan_sure FROM KullaniciIlerleme WHERE kullanici_id=? AND program_id=?", (self.current_user[0],p[0])).fetchone()
            if progress and (progress[0] > 1 or progress[1] > 0):
                if messagebox.askyesno("Kaldığınız Yerden Devam", f"{progress[0]}. bölüm {progress[1]}. dakikadan devam etmek ister misiniz?"):
                    start_ep, start_min = progress[0], progress[1]
        self.db.cursor.execute("UPDATE Program SET izlenme_sayisi=izlenme_sayisi+1 WHERE id=?", (p[0],)); self.db.conn.commit()
        win = tk.Toplevel(self.root); win.geometry("450x520"); win.configure(bg=THEME["beyaz"])
        tk.Label(win, text=f"İZLENİYOR: {p[1]}", font=THEME["font_baslik"], bg=THEME["beyaz"], fg=THEME["vurgu_pembe"]).pack(pady=20)
        if p[2] == "Dizi":
            tk.Label(win, text=f"Oynatılan: {start_ep}. Bölüm / Toplam: {p[5]} Bölüm", font=("Verdana",10,"bold"), bg=THEME["beyaz"]).pack()
            tk.Label(win, text=f"Başlangıç Dakikası: {start_min}", bg=THEME["beyaz"]).pack()
        else:
            tk.Label(win, text=f"Toplam Süre: {p[6]} Dakika", font=("Verdana",10), bg=THEME["beyaz"]).pack()
        tk.Label(win, text="Kaçıncı dakikada kaldınız?", bg=THEME["beyaz"]).pack(pady=(15,0))
        progress_scale = tk.Scale(win, from_=0, to=p[6], orient=tk.HORIZONTAL, bg=THEME["beyaz"], length=300)
        progress_scale.set(p[6]); progress_scale.pack(pady=5)
        tk.Label(win, text="Lütfen içeriği puanlayın (1-10):", bg=THEME["beyaz"]).pack(pady=5)
        score_scale = tk.Scale(win, from_=1, to=10, orient=tk.HORIZONTAL, bg=THEME["beyaz"], length=300)
        score_scale.set(10); score_scale.pack(pady=5)
        tamamlandi_var = tk.BooleanVar(value=True)
        tk.Checkbutton(win, text="İzlemeyi tamamladım", variable=tamamlandi_var, bg=THEME["beyaz"]).pack(pady=5)

        def save_and_stay():
            if p[2] == "Dizi":
                self.db.cursor.execute("INSERT OR REPLACE INTO KullaniciIlerleme (kullanici_id,program_id,son_bolum,kalinan_sure) VALUES (?,?,?,?)",
                                       (self.current_user[0],p[0],int(start_ep),progress_scale.get()))
                self.db.conn.commit()
                messagebox.showinfo("Kaydedildi", f"{start_ep}. bölüm {progress_scale.get()}. dakika kaydedildi.")

        def save_watch():
            puan, tarih, tamamlandi, kalinan = score_scale.get(), datetime.now().strftime("%d.%m.%Y %H:%M"), 1 if tamamlandi_var.get() else 0, progress_scale.get()
            mevcut = self.db.cursor.execute("SELECT id FROM IzlemeLog WHERE kullanici_id=? AND program_id=?", (self.current_user[0],p[0])).fetchone()
            if mevcut:
                self.db.cursor.execute("UPDATE IzlemeLog SET puan=?,tarih=?,izlenen_bolum=?,izleme_suresi=?,tamamlandi=? WHERE id=?",
                                       (puan,tarih,int(start_ep),kalinan,tamamlandi,mevcut[0]))
            else:
                self.db.cursor.execute("INSERT INTO IzlemeLog (kullanici_id,program_id,puan,tarih,izlenen_bolum,izleme_suresi,tamamlandi) VALUES (?,?,?,?,?,?,?)",
                                       (self.current_user[0],p[0],puan,tarih,int(start_ep),kalinan,tamamlandi))
            self.db.cursor.execute("INSERT OR IGNORE INTO KullaniciProgram VALUES (?,?)", (self.current_user[0],p[0]))
            if p[2] == "Dizi":
                self.db.cursor.execute("INSERT OR REPLACE INTO KullaniciIlerleme (kullanici_id,program_id,son_bolum,kalinan_sure) VALUES (?,?,?,?)",
                                       (self.current_user[0],p[0],int(start_ep),kalinan))
            avg = self.db.cursor.execute("SELECT AVG(puan) FROM IzlemeLog WHERE program_id=?", (p[0],)).fetchone()[0]
            self.db.cursor.execute("UPDATE Program SET ortalama_puan=? WHERE id=?", (avg,p[0]))
            self.db.conn.commit()
            messagebox.showinfo("Pink Platform", "İzleme tamamlandı ve bilgiler kaydedildi.")
            win.destroy(); self.load_contents()

        btn_f = tk.Frame(win, bg=THEME["beyaz"]); btn_f.pack(pady=15)
        if p[2] == "Dizi":
            self.formal_btn(btn_f, "💾 KALDIĞIM YERE KAYDET", save_and_stay, False).pack(side=tk.LEFT, padx=5)
        self.formal_btn(btn_f, "✅ İZLEMEYİ BİTİR VE KAYDET", save_watch).pack(side=tk.LEFT, padx=5)

    def show_history(self):
        win = tk.Toplevel(self.root); win.geometry("750x500"); win.configure(bg=THEME["beyaz"])
        tk.Label(win, text="İZLEME GEÇMİŞİNİZ 📜", font=THEME["font_baslik"], bg=THEME["beyaz"]).pack(pady=10)
        cols = ("İçerik","Tarih","Bölüm","Süre(dk)","Puan","Tamamlandı")
        tree = ttk.Treeview(win, columns=cols, show="headings", height=18)
        for c in cols: tree.heading(c, text=c); tree.column(c, width=110)
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        for row in self.db.cursor.execute(
            "SELECT p.ad,i.tarih,i.izlenen_bolum,i.izleme_suresi,i.puan,i.tamamlandi FROM IzlemeLog i JOIN Program p ON i.program_id=p.id WHERE i.kullanici_id=? ORDER BY i.id DESC",
                (self.current_user[0],)).fetchall():
            tree.insert("", tk.END, values=(*row[:5], "✅ Evet" if row[5]==1 else "❌ Hayır"))

    def show_favorites(self):
        win = tk.Toplevel(self.root); win.geometry("900x600"); win.configure(bg=THEME["beyaz"])
        tk.Label(win, text="FAVORİLERİNİZ ✨", font=THEME["font_baslik"], bg=THEME["beyaz"]).pack(pady=10)
        f_bar = tk.Frame(win, bg=THEME["yumusak_pembe"], pady=5); f_bar.pack(fill=tk.X)
        tk.Label(f_bar, text="Türe göre filtrele:", bg=THEME["yumusak_pembe"]).pack(side=tk.LEFT, padx=5)
        turs = ["Tüm Türler"] + [t[1] for t in self.db.cursor.execute("SELECT * FROM Tur").fetchall()]
        fav_genre_cb = ttk.Combobox(f_bar, values=turs, width=15); fav_genre_cb.set("Tüm Türler"); fav_genre_cb.pack(side=tk.LEFT, padx=5)
        list_frame = tk.Frame(win, bg=THEME["beyaz"]); list_frame.pack(fill=tk.BOTH, expand=True)

        def load_favs(genre="Tüm Türler"):
            for w in list_frame.winfo_children(): w.destroy()
            if genre == "Tüm Türler":
                rows = self.db.cursor.execute(
                    "SELECT p.*,GROUP_CONCAT(DISTINCT t.ad) FROM Program p JOIN Favori f ON p.id=f.program_id LEFT JOIN ProgramTur pt ON p.id=pt.program_id LEFT JOIN Tur t ON pt.tur_id=t.id WHERE f.kullanici_id=? GROUP BY p.id",
                    (self.current_user[0],)).fetchall()
            else:
                rows = self.db.cursor.execute(
                    "SELECT p.*,GROUP_CONCAT(DISTINCT t.ad) FROM Program p JOIN Favori f ON p.id=f.program_id JOIN ProgramTur pt ON p.id=pt.program_id JOIN Tur t ON pt.tur_id=t.id WHERE f.kullanici_id=? AND t.ad=? GROUP BY p.id",
                    (self.current_user[0], genre)).fetchall()
            canvas = tk.Canvas(list_frame, bg=THEME["beyaz"])
            scroll = tk.Scrollbar(list_frame, orient="vertical", command=canvas.yview)
            inner = tk.Frame(canvas, bg=THEME["beyaz"])
            canvas.create_window((0,0), window=inner, anchor="nw"); canvas.configure(yscrollcommand=scroll.set)
            canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True); scroll.pack(side=tk.RIGHT, fill=tk.Y)
            for p in rows:
                f = tk.Frame(inner, bg=THEME["ana_resmi_bg"], bd=1, relief=tk.SOLID, padx=10, pady=8); f.pack(fill=tk.X, padx=20, pady=3)
                tk.Label(f, text=f"{p[1]} ({p[2]})", font=("Verdana",9,"bold"), bg=THEME["ana_resmi_bg"]).pack(anchor=tk.W)
                tk.Label(f, text=f"⭐ {p[7]:.1f} | {p[9]}", bg=THEME["ana_resmi_bg"], font=("Verdana",8)).pack(anchor=tk.W)
                def remove_fav(pid=p[0]):
                    self.db.cursor.execute("DELETE FROM Favori WHERE kullanici_id=? AND program_id=?", (self.current_user[0],pid))
                    self.db.conn.commit(); load_favs(fav_genre_cb.get())
                self.formal_btn(f, "💔 Kaldır", remove_fav, False).pack(side=tk.RIGHT)
            inner.update_idletasks(); canvas.config(scrollregion=canvas.bbox("all"))

        self.formal_btn(f_bar, "FİLTRELE", lambda: load_favs(fav_genre_cb.get())).pack(side=tk.LEFT)
        load_favs()

    def show_profile(self):
        win = tk.Toplevel(self.root); win.geometry("500x620"); win.configure(bg=THEME["beyaz"])
        tk.Label(win, text="PROFİL BİLGİLERİ", font=THEME["font_baslik"], bg=THEME["beyaz"]).pack(pady=20)
        u = self.current_user
        fav_turler = self.db.cursor.execute("SELECT t.ad FROM Tur t JOIN KullaniciTur kt ON t.id=kt.tur_id WHERE kt.kullanici_id=?", (u[0],)).fetchall()
        fav_tur_str = ", ".join([t[0] for t in fav_turler]) if fav_turler else "Belirtilmemiş"
        izleme_stats = self.db.cursor.execute("SELECT COUNT(*),COALESCE(SUM(izleme_suresi),0),COALESCE(AVG(puan),0) FROM IzlemeLog WHERE kullanici_id=?", (u[0],)).fetchone()
        info_frame = tk.Frame(win, bg=THEME["beyaz"], padx=30); info_frame.pack(fill=tk.X)
        for lbl, val in [("Ad Soyad:",f"{u[1]} {u[2] or ''}"),("E-posta:",u[3]),("Doğum Tarihi:",u[5] or "-"),
                          ("Cinsiyet:",u[6] or "-"),("Ülke:",u[7] or "-"),("Favori Türler:",fav_tur_str),
                          ("İzlenen İçerik:",str(izleme_stats[0])),("Toplam İzleme Süresi:",f"{izleme_stats[1]} dakika"),
                          ("Ortalama Verilen Puan:",f"{izleme_stats[2]:.1f}" if izleme_stats[2] else "-")]:
            row = tk.Frame(info_frame, bg=THEME["beyaz"]); row.pack(fill=tk.X, pady=2)
            tk.Label(row, text=lbl, font=("Verdana",9,"bold"), bg=THEME["beyaz"], width=20, anchor=tk.W).pack(side=tk.LEFT)
            tk.Label(row, text=val, font=("Verdana",9), bg=THEME["beyaz"], wraplength=250, justify=tk.LEFT).pack(side=tk.LEFT)
        tk.Label(win, text="Yeni Şifre:", bg=THEME["beyaz"]).pack(pady=(15,0))
        np_ent = tk.Entry(win, show="●", width=30); np_ent.pack()
        def up():
            if len(np_ent.get()) < 6: return messagebox.showwarning("Hata", "Şifre en az 6 karakter olmalıdır.")
            self.db.cursor.execute("UPDATE Kullanici SET sifre=? WHERE id=?", (np_ent.get(), u[0]))
            self.db.conn.commit(); messagebox.showinfo("Başarılı", "Şifre güncellendi."); win.destroy()
        self.formal_btn(win, "ŞİFRE GÜNCELLE", up).pack(pady=10)
        self.formal_btn(win, "ÇIKIŞ YAP", self.show_login, False).pack(pady=5)

    def show_recommendations(self):
        win = tk.Toplevel(self.root); win.title("Sizin İçin Öneriler 💡"); win.geometry("650x600"); win.configure(bg=THEME["beyaz"])
        tk.Label(win, text="SİZİN İÇİN ÖNERİLER 💡", font=THEME["font_baslik"], bg=THEME["beyaz"], fg=THEME["vurgu_pembe"]).pack(pady=15)
        uid = self.current_user[0]
        izlenen_ids = [r[0] for r in self.db.cursor.execute("SELECT program_id FROM IzlemeLog WHERE kullanici_id=?", (uid,)).fetchall()]
        fav_tur_ids = [r[0] for r in self.db.cursor.execute("SELECT tur_id FROM KullaniciTur WHERE kullanici_id=?", (uid,)).fetchall()]
        yuksek_puan_tur_ids = [r[0] for r in self.db.cursor.execute(
            "SELECT DISTINCT pt.tur_id FROM IzlemeLog il JOIN ProgramTur pt ON il.program_id=pt.program_id WHERE il.kullanici_id=? AND il.puan>=8", (uid,)).fetchall()]
        izlenen_tur_ids = [r[0] for r in self.db.cursor.execute(
            "SELECT DISTINCT pt.tur_id FROM IzlemeLog il JOIN ProgramTur pt ON il.program_id=pt.program_id WHERE il.kullanici_id=?", (uid,)).fetchall()]
        all_tur_ids = list(dict.fromkeys(fav_tur_ids + yuksek_puan_tur_ids + izlenen_tur_ids))
        canvas = tk.Canvas(win, bg=THEME["beyaz"])
        scroll = tk.Scrollbar(win, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=THEME["beyaz"])
        canvas.create_window((0,0), window=inner, anchor="nw"); canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True); scroll.pack(side=tk.RIGHT, fill=tk.Y)
        onerildi = set()
        if all_tur_ids:
            for tid in all_tur_ids[:4]:
                tur_ad = self.db.cursor.execute("SELECT ad FROM Tur WHERE id=?", (tid,)).fetchone()[0]
                exclude = tuple(izlened_ids) if (izlened_ids := izlenen_ids) else (0,)
                oneri_q = f"SELECT p.id,p.ad,p.tip,p.ortalama_puan FROM Program p JOIN ProgramTur pt ON p.id=pt.program_id WHERE pt.tur_id=? AND p.id NOT IN ({','.join(['?']*len(exclude))}) AND p.id NOT IN ({','.join(['?']*len(onerildi)) if onerildi else '0'}) ORDER BY p.ortalama_puan DESC LIMIT 3"
                icerikler = self.db.cursor.execute(oneri_q, [tid]+list(exclude)+list(onerildi)).fetchall()
                if icerikler:
                    tk.Label(inner, text=f"🎬 {tur_ad} Türünden Öneriler", font=("Verdana",9,"bold"), bg=THEME["beyaz"], fg=THEME["formal_yazi"]).pack(anchor=tk.W, padx=20, pady=(8,2))
                    for ic in icerikler:
                        onerildi.add(ic[0])
                        tk.Label(inner, text=f"  • {ic[1]} ({ic[2]}) - ⭐ {ic[3]:.1f}", bg=THEME["beyaz"]).pack(anchor=tk.W, padx=30)
        exclude = tuple(izlenen_ids) if izlenen_ids else (0,)
        populer = self.db.cursor.execute(f"SELECT id,ad,tip,ortalama_puan,izlenme_sayisi FROM Program WHERE id NOT IN ({','.join(['?']*len(exclude))}) ORDER BY izlenme_sayisi DESC LIMIT 5", list(exclude)).fetchall()
        if populer:
            tk.Label(inner, text="🔥 En Çok İzlenen İçerikler", font=("Verdana",9,"bold"), bg=THEME["beyaz"], fg=THEME["formal_yazi"]).pack(anchor=tk.W, padx=20, pady=(8,2))
            for ic in populer:
                tk.Label(inner, text=f"  • {ic[1]} ({ic[2]}) - ⭐ {ic[3]:.1f} - 👁 {ic[4]}", bg=THEME["beyaz"]).pack(anchor=tk.W, padx=30)
        inner.update_idletasks(); canvas.config(scrollregion=canvas.bbox("all"))

    def show_admin_panel(self):
        self.clear()
        top = tk.Frame(self.root, bg="#4B0082", height=70); top.pack(fill=tk.X)
        tk.Label(top, text="YÖNETİCİ PANELİ 🛠", bg="#4B0082", fg="white", font=THEME["font_baslik"]).pack(side=tk.LEFT, padx=30)
        self.formal_btn(top, "ÇIKIŞ YAP", self.show_login, False).pack(side=tk.RIGHT, padx=10)
        nb = ttk.Notebook(self.root); nb.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.tab_icerik = tk.Frame(nb, bg=THEME["ana_resmi_bg"])
        self.tab_tur = tk.Frame(nb, bg=THEME["ana_resmi_bg"])
        self.tab_kullanici = tk.Frame(nb, bg=THEME["ana_resmi_bg"])
        self.tab_rapor = tk.Frame(nb, bg=THEME["ana_resmi_bg"])
        nb.add(self.tab_icerik, text="📽 İçerik Yönetimi")
        nb.add(self.tab_tur, text="🏷 Tür Yönetimi")
        nb.add(self.tab_kullanici, text="👥 Kullanıcı Yönetimi")
        nb.add(self.tab_rapor, text="📊 Raporlama")
        self.build_icerik_tab(); self.build_tur_tab(); self.build_kullanici_tab(); self.build_rapor_tab()

    def build_icerik_tab(self):
        tab = self.tab_icerik
        for w in tab.winfo_children(): w.destroy()
        btn_f = tk.Frame(tab, bg=THEME["ana_resmi_bg"]); btn_f.pack(fill=tk.X, padx=10, pady=5)
        self.formal_btn(btn_f, "➕ Yeni İçerik Ekle", self.admin_add_content).pack(side=tk.LEFT, padx=5)
        cols = ("ID","Ad","Tip","Yayın Yılı","Bölüm","Süre","Puan","İzlenme","Türler")
        self.icerik_tree = ttk.Treeview(tab, columns=cols, show="headings", height=22)
        for c, w in zip(cols, [40,200,60,80,60,60,60,80,150]):
            self.icerik_tree.heading(c, text=c); self.icerik_tree.column(c, width=w)
        scroll = ttk.Scrollbar(tab, orient="vertical", command=self.icerik_tree.yview)
        self.icerik_tree.configure(yscrollcommand=scroll.set)
        self.icerik_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=5); scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.icerik_tree.bind("<Double-1>", self.admin_edit_content_dialog)
        self.icerik_tree.bind("<Delete>", self.admin_delete_content)
        self.refresh_icerik_tree()
        tk.Label(tab, text="Çift tıklayarak düzenle | Delete tuşu ile sil", bg=THEME["ana_resmi_bg"], font=("Verdana",8,"italic")).pack()

    def refresh_icerik_tree(self):
        for row in self.icerik_tree.get_children(): self.icerik_tree.delete(row)
        for p in self.db.cursor.execute(
            "SELECT p.id,p.ad,p.tip,p.yayin_yili,p.bolum_sayisi,p.uzunluk,p.ortalama_puan,p.izlenme_sayisi,GROUP_CONCAT(DISTINCT t.ad) FROM Program p LEFT JOIN ProgramTur pt ON p.id=pt.program_id LEFT JOIN Tur t ON pt.tur_id=t.id GROUP BY p.id").fetchall():
            self.icerik_tree.insert("", tk.END, values=(p[0],p[1],p[2],p[3],p[4],p[5],f"{p[6]:.1f}",p[7],p[8] or ""))

    def admin_add_content(self): self._admin_content_form(None)

    def admin_edit_content_dialog(self, event):
        sel = self.icerik_tree.selection()
        if not sel: return
        pid = self.icerik_tree.item(sel[0])["values"][0]
        self._admin_content_form(self.db.cursor.execute("SELECT * FROM Program WHERE id=?", (pid,)).fetchone())

    def _admin_content_form(self, p=None):
        win = tk.Toplevel(self.root); win.title("İçerik Ekle/Düzenle"); win.geometry("500x550"); win.configure(bg=THEME["beyaz"])
        tk.Label(win, text="İÇERİK DÜZENLE" if p else "YENİ İÇERİK EKLE", font=THEME["font_baslik"], bg=THEME["beyaz"], fg=THEME["vurgu_pembe"]).pack(pady=10)
        entries, defaults = {}, [p[1],p[3],p[4],p[5],p[6]] if p else ["","","","",""]
        form_f = tk.Frame(win, bg=THEME["beyaz"], padx=20); form_f.pack(fill=tk.X)
        for (lbl, _), default in zip([("Ad",0),("Açıklama",1),("Yayın Yılı",2),("Bölüm Sayısı",3),("Uzunluk (dk)",4)], defaults):
            tk.Label(form_f, text=f"{lbl}:", bg=THEME["beyaz"]).pack(anchor=tk.W)
            e = tk.Entry(form_f, width=45); e.insert(0, str(default) if default else ""); e.pack(pady=2); entries[lbl] = e
        tk.Label(form_f, text="Tip:", bg=THEME["beyaz"]).pack(anchor=tk.W)
        tip_cb = ttk.Combobox(form_f, values=["Film","Dizi"], width=42); tip_cb.set(p[2] if p else "Film"); tip_cb.pack(pady=2)
        tk.Label(form_f, text="Türler (seç):", bg=THEME["beyaz"]).pack(anchor=tk.W)
        tur_frame = tk.Frame(form_f, bg=THEME["beyaz"]); tur_frame.pack(fill=tk.X)
        mevcut_turler = [r[0] for r in self.db.cursor.execute("SELECT tur_id FROM ProgramTur WHERE program_id=?", (p[0],)).fetchall()] if p else []
        tur_vars = {}
        for i, (tid, tad) in enumerate(self.db.cursor.execute("SELECT id,ad FROM Tur").fetchall()):
            v = tk.BooleanVar(value=(tid in mevcut_turler))
            tk.Checkbutton(tur_frame, text=tad, variable=v, bg=THEME["beyaz"]).grid(row=i//3, column=i%3, sticky=tk.W)
            tur_vars[tid] = v
        def save():
            ad, acik = entries["Ad"].get().strip(), entries["Açıklama"].get().strip()
            yil, bolum, uzunluk, tip = entries["Yayın Yılı"].get().strip(), entries["Bölüm Sayısı"].get().strip(), entries["Uzunluk (dk)"].get().strip(), tip_cb.get()
            if not ad or not tip: return messagebox.showwarning("Hata", "Ad ve Tip alanları zorunludur.")
            try: yil_int, bolum_int, uzunluk_int = int(yil) if yil else 0, int(bolum) if bolum else 1, int(uzunluk) if uzunluk else 0
            except: return messagebox.showerror("Hata", "Sayısal alanlar geçerli bir sayı olmalıdır.")
            sec_turler = [tid for tid, v in tur_vars.items() if v.get()]
            if p:
                self.db.cursor.execute("UPDATE Program SET ad=?,tip=?,aciklama=?,yayin_yili=?,bolum_sayisi=?,uzunluk=? WHERE id=?", (ad,tip,acik,yil_int,bolum_int,uzunluk_int,p[0]))
                self.db.cursor.execute("DELETE FROM ProgramTur WHERE program_id=?", (p[0],))
                for tid in sec_turler: self.db.cursor.execute("INSERT OR IGNORE INTO ProgramTur VALUES (?,?)", (p[0],tid))
            else:
                self.db.cursor.execute("INSERT INTO Program (ad,tip,aciklama,yayin_yili,bolum_sayisi,uzunluk) VALUES (?,?,?,?,?,?)", (ad,tip,acik,yil_int,bolum_int,uzunluk_int))
                pid_new = self.db.cursor.lastrowid
                for tid in sec_turler: self.db.cursor.execute("INSERT OR IGNORE INTO ProgramTur VALUES (?,?)", (pid_new,tid))
            self.db.conn.commit(); messagebox.showinfo("Başarılı", "İçerik başarıyla kaydedildi."); win.destroy(); self.refresh_icerik_tree()
        self.formal_btn(win, "KAYDET", save).pack(pady=15)

    def admin_delete_content(self, event):
        sel = self.icerik_tree.selection()
        if not sel: return
        pid, ad = self.icerik_tree.item(sel[0])["values"][0], self.icerik_tree.item(sel[0])["values"][1]
        if messagebox.askyesno("Silme Onayı", f'"{ad}" içeriğini silmek istediğinize emin misiniz?'):
            for q in ["DELETE FROM Program WHERE id=?","DELETE FROM ProgramTur WHERE program_id=?",
                      "DELETE FROM Favori WHERE program_id=?","DELETE FROM IzlemeLog WHERE program_id=?",
                      "DELETE FROM KullaniciIlerleme WHERE program_id=?"]:
                self.db.cursor.execute(q, (pid,))
            self.db.conn.commit(); self.refresh_icerik_tree()

    def build_tur_tab(self):
        tab = self.tab_tur
        for w in tab.winfo_children(): w.destroy()
        left = tk.Frame(tab, bg=THEME["ana_resmi_bg"], padx=20, pady=20, width=300); left.pack(side=tk.LEFT, fill=tk.Y)
        tk.Label(left, text="Yeni Tür Ekle / Güncelle", font=("Verdana",9,"bold"), bg=THEME["ana_resmi_bg"]).pack(anchor=tk.W, pady=5)
        tk.Label(left, text="Tür Adı:", bg=THEME["ana_resmi_bg"]).pack(anchor=tk.W)
        tur_ent = tk.Entry(left, width=25); tur_ent.pack(pady=3)
        selected_tur_id = [None]
        right = tk.Frame(tab, bg=THEME["ana_resmi_bg"], padx=10, pady=20); right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tk.Label(right, text="Mevcut Türler:", font=("Verdana",9,"bold"), bg=THEME["ana_resmi_bg"]).pack(anchor=tk.W)
        all_turs = []
        tur_list = tk.Listbox(right, width=40, height=25); tur_list.pack(fill=tk.BOTH, expand=True)
        def refresh_tur_list():
            nonlocal all_turs; tur_list.delete(0, tk.END)
            all_turs = self.db.cursor.execute("SELECT id,ad FROM Tur ORDER BY ad").fetchall()
            for _, tad in all_turs: tur_list.insert(tk.END, tad)
        def add_tur():
            ad = tur_ent.get().strip()
            if not ad: return
            if selected_tur_id[0]: self.db.cursor.execute("UPDATE Tur SET ad=? WHERE id=?", (ad, selected_tur_id[0])); selected_tur_id[0] = None
            else: self.db.cursor.execute("INSERT OR IGNORE INTO Tur (ad) VALUES (?)", (ad,))
            self.db.conn.commit(); tur_ent.delete(0, tk.END); refresh_tur_list()
        def delete_tur():
            sel = tur_list.curselection()
            if not sel: return
            tid, tad = all_turs[sel[0]]
            count = self.db.cursor.execute("SELECT COUNT(*) FROM ProgramTur WHERE tur_id=?", (tid,)).fetchone()[0]
            if count > 0: return messagebox.showwarning("Uyarı", f'"{tad}" türüne bağlı {count} içerik var. Silinemez.')
            if messagebox.askyesno("Sil", f'"{tad}" silinsin mi?'):
                self.db.cursor.execute("DELETE FROM Tur WHERE id=?", (tid,)); self.db.conn.commit(); refresh_tur_list()
        def on_select(event):
            sel = tur_list.curselection()
            if sel:
                tid, tad = all_turs[sel[0]]; selected_tur_id[0] = tid
                tur_ent.delete(0, tk.END); tur_ent.insert(0, tad)
        tur_list.bind("<<ListboxSelect>>", on_select)
        self.formal_btn(left, "➕ Ekle / Güncelle", add_tur).pack(pady=5)
        self.formal_btn(left, "🗑 Seçili Türü Sil", delete_tur, False).pack(pady=5)
        refresh_tur_list()

    def build_kullanici_tab(self):
        tab = self.tab_kullanici
        for w in tab.winfo_children(): w.destroy()
        cols = ("ID","Ad","Soyad","E-posta","Ülke","Rol","Aktif","İzlenme")
        tree = ttk.Treeview(tab, columns=cols, show="headings", height=20)
        for c, w in zip(cols, [40,100,100,180,80,80,60,80]):
            tree.heading(c, text=c); tree.column(c, width=w)
        scroll = ttk.Scrollbar(tab, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5); scroll.pack(side=tk.RIGHT, fill=tk.Y)
        def refresh():
            for row in tree.get_children(): tree.delete(row)
            for u in self.db.cursor.execute(
                "SELECT k.id,k.ad,k.soyad,k.email,k.ulke,r.ad,k.aktif,COUNT(il.id) FROM Kullanici k LEFT JOIN Rol r ON k.rol_id=r.id LEFT JOIN IzlemeLog il ON k.id=il.kullanici_id GROUP BY k.id").fetchall():
                tree.insert("", tk.END, values=(u[0],u[1] or "",u[2] or "",u[3],u[4] or "",u[5],"Aktif" if u[6]==1 else "Pasif",u[7]))
        refresh()
        btn_f = tk.Frame(tab, bg=THEME["ana_resmi_bg"]); btn_f.pack(fill=tk.X, padx=10)
        def toggle_active():
            sel = tree.selection()
            if not sel: return
            uid = tree.item(sel[0])["values"][0]
            current = self.db.cursor.execute("SELECT aktif FROM Kullanici WHERE id=?", (uid,)).fetchone()[0]
            self.db.cursor.execute("UPDATE Kullanici SET aktif=? WHERE id=?", (0 if current==1 else 1, uid))
            self.db.conn.commit(); refresh()
        def show_user_history():
            sel = tree.selection()
            if not sel: return
            uid, uname = tree.item(sel[0])["values"][0], tree.item(sel[0])["values"][1]
            win = tk.Toplevel(self.root); win.title(f"{uname} - İzleme Geçmişi"); win.geometry("700x400"); win.configure(bg=THEME["beyaz"])
            tk.Label(win, text=f"{uname} - İzleme Geçmişi", font=THEME["font_baslik"], bg=THEME["beyaz"]).pack(pady=10)
            stats = self.db.cursor.execute("SELECT COUNT(*),COALESCE(SUM(izleme_suresi),0) FROM IzlemeLog WHERE kullanici_id=?", (uid,)).fetchone()
            tk.Label(win, text=f"Toplam: {stats[0]} içerik | {stats[1]} dakika", bg=THEME["beyaz"], font=("Verdana",9,"bold")).pack()
            h_cols = ("İçerik","Tarih","Bölüm","Süre(dk)","Puan")
            h_tree = ttk.Treeview(win, columns=h_cols, show="headings", height=14)
            for c in h_cols: h_tree.heading(c, text=c); h_tree.column(c, width=130)
            h_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
            for r in self.db.cursor.execute("SELECT p.ad,i.tarih,i.izlenen_bolum,i.izleme_suresi,i.puan FROM IzlemeLog i JOIN Program p ON i.program_id=p.id WHERE i.kullanici_id=? ORDER BY i.id DESC", (uid,)).fetchall():
                h_tree.insert("", tk.END, values=r)
        self.formal_btn(btn_f, "👁 İzleme Geçmişini Gör", show_user_history).pack(side=tk.LEFT, padx=5, pady=5)
        self.formal_btn(btn_f, "🔄 Aktif/Pasif Yap", toggle_active, False).pack(side=tk.LEFT, padx=5)

    def build_rapor_tab(self):
        tab = self.tab_rapor
        for w in tab.winfo_children(): w.destroy()
        nb = ttk.Notebook(tab); nb.pack(fill=tk.BOTH, expand=True)
        def make_tree_tab(title, cols, query, params=()):
            frame = tk.Frame(nb, bg=THEME["ana_resmi_bg"]); nb.add(frame, text=title)
            tree = ttk.Treeview(frame, columns=cols, show="headings", height=20)
            for c in cols: tree.heading(c, text=c); tree.column(c, width=max(80, 600//len(cols)))
            tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            for r in self.db.cursor.execute(query, params).fetchall(): tree.insert("", tk.END, values=r)
        make_tree_tab("En Çok İzlenen 10", ("Ad","Tip","İzlenme"), "SELECT ad,tip,izlenme_sayisi FROM Program ORDER BY izlenme_sayisi DESC LIMIT 10")
        make_tree_tab("En Yüksek Puanlı 10", ("Ad","Tip","Puan"), "SELECT ad,tip,ROUND(ortalama_puan,2) FROM Program ORDER BY ortalama_puan DESC LIMIT 10")
        make_tree_tab("En Çok İzlenen Türler", ("Tür","İzlenme Sayısı"), "SELECT t.ad,COUNT(il.id) as cnt FROM IzlemeLog il JOIN ProgramTur pt ON il.program_id=pt.program_id JOIN Tur t ON pt.tur_id=t.id GROUP BY t.id ORDER BY cnt DESC")
        make_tree_tab("En Aktif Kullanıcılar", ("Ad","E-posta","İzlenme"), "SELECT k.ad,k.email,COUNT(il.id) as cnt FROM IzlemeLog il JOIN Kullanici k ON il.kullanici_id=k.id GROUP BY k.id ORDER BY cnt DESC LIMIT 10")
        make_tree_tab("Son 7 Gün", ("İçerik","Kullanıcı","Tarih"),
                      "SELECT p.ad,k.ad,il.tarih FROM IzlemeLog il JOIN Program p ON il.program_id=p.id JOIN Kullanici k ON il.kullanici_id=k.id WHERE il.tarih>=? ORDER BY il.tarih DESC",
                      ((datetime.now()-timedelta(days=7)).strftime("%d.%m.%Y"),))
        stat_frame = tk.Frame(nb, bg=THEME["beyaz"]); nb.add(stat_frame, text="📈 Genel İstatistikler")
        for lbl, val in [
            ("👥 Kayıtlı Kullanıcı Sayısı:", str(self.db.cursor.execute("SELECT COUNT(*) FROM Kullanici WHERE rol_id=2").fetchone()[0])),
            ("👁 Toplam İzlenme Sayısı:", str(self.db.cursor.execute("SELECT COALESCE(SUM(izlenme_sayisi),0) FROM Program").fetchone()[0])),
            ("⭐ Toplam Verilen Puan Sayısı:", str(self.db.cursor.execute("SELECT COUNT(*) FROM IzlemeLog WHERE puan IS NOT NULL").fetchone()[0]))]:
            f = tk.Frame(stat_frame, bg=THEME["beyaz"]); f.pack(pady=20, padx=40, anchor=tk.W)
            tk.Label(f, text=lbl, font=("Verdana",12,"bold"), bg=THEME["beyaz"], fg=THEME["formal_yazi"]).pack(side=tk.LEFT)
            tk.Label(f, text=val, font=("Verdana",14), bg=THEME["beyaz"], fg=THEME["vurgu_pembe"]).pack(side=tk.LEFT, padx=10)

if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()