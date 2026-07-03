"""
╔══════════════════════════════════════════════════════════════╗
║       AKILLI SPORCU KART LİGİ SİMÜLASYONU                  ║
║  Kocaeli Sağlık ve Teknoloji Üniversitesi                   ║
║  Programlama Lab II – Proje 1                               ║
╚══════════════════════════════════════════════════════════════╝
"""

import sys, csv, random
from abc import ABC, abstractmethod
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QDialog, QComboBox, QFrame, QScrollArea,
    QMessageBox, QProgressBar, QFileDialog, QGraphicsDropShadowEffect,
    QButtonGroup, QRadioButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QGridLayout, QStackedWidget, QSpacerItem, QSizePolicy,
    QTextEdit, QDesktopWidget
)
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QRect, QSize, pyqtSignal
from PyQt5.QtGui import (
    QFont, QColor, QPalette, QLinearGradient, QPainter, QBrush,
    QPen, QPixmap, QRadialGradient, QFontDatabase, QIcon
)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  TEMA & RENK SİSTEMİ
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

C = {
    # Ana arka plan
    "bg":            "#FBF0F8",
    "bg2":           "#F5E6F4",
    "bg_card":       "#FFFFFF",
    "bg_dark":       "#2D1135",
    "bg_mid":        "#4A1A5C",

    # Pembe/Gül ailesi
    "rose":          "#E8547A",
    "rose_light":    "#FF85A1",
    "rose_pale":     "#FFB6C8",
    "rose_ghost":    "#FFE4EE",

    # Mor ailesi
    "violet":        "#7C3AED",
    "violet_mid":    "#9D5CF0",
    "violet_light":  "#C4B5FD",
    "violet_pale":   "#EDE9FE",

    # Lila & lavanta
    "lilac":         "#D8A0D8",
    "lavender":      "#BFA3DA",
    "lavender_pale": "#EFE8FF",

    # Nötr
    "white":         "#FFFFFF",
    "text_h":        "#1F0A2E",
    "text_b":        "#4A2860",
    "text_s":        "#8A6898",
    "text_xs":       "#B8A0C0",
    "border":        "#E8D0EC",
    "border_s":      "#F0E4F4",

    # Durum renkleri
    "success":       "#6DC67A",
    "warning":       "#F5A623",
    "danger":        "#FF4B6E",
    "info":          "#5BBFEA",

    # Branş renkleri
    "futbol":        "#6DC67A",
    "basketbol":     "#E8547A",
    "voleybol":      "#7C3AED",

    # Altın
    "gold":          "#FFD166",
    "gold_dark":     "#E8B840",
}

# Branş renk + gradyan haritası
BRANS_TEMA = {
    "Futbol":    {"ana": C["futbol"],    "arka": "#E8F7EA", "emoji": "⚽", "gradient": ("#6DC67A", "#3DA85A")},
    "Basketbol": {"ana": C["basketbol"], "arka": "#FDEDF2", "emoji": "🏀", "gradient": ("#E8547A", "#C0304A")},
    "Voleybol":  {"ana": C["voleybol"],  "arka": "#EEE8FF", "emoji": "🏐", "gradient": ("#7C3AED", "#5B1FC8")},
}

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  STİL ŞABLONLARI
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

GLOBAL_STYLE = f"""
* {{
    font-family: 'Segoe UI', 'Arial', sans-serif;
    outline: none;
}}
QMainWindow, QWidget {{
    background-color: {C['bg']};
    color: {C['text_b']};
}}
QScrollArea {{ border: none; background: transparent; }}
QScrollBar:vertical {{
    background: {C['border_s']};
    width: 6px;
    border-radius: 3px;
    margin: 0;
}}
QScrollBar::handle:vertical {{
    background: {C['lilac']};
    border-radius: 3px;
    min-height: 30px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar:horizontal {{
    background: {C['border_s']};
    height: 6px;
    border-radius: 3px;
}}
QScrollBar::handle:horizontal {{
    background: {C['lilac']};
    border-radius: 3px;
}}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}
QToolTip {{
    background: {C['bg_dark']};
    color: white;
    border: 1px solid {C['violet_light']};
    border-radius: 6px;
    padding: 5px 10px;
    font-size: 11px;
}}
QMessageBox {{
    background: {C['bg']};
}}
QDialog {{
    background: {C['bg']};
}}
"""

def btn_primary(text="", size=13, radius=22, h=44):
    return f"""
        QPushButton {{
            background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 {C['rose']}, stop:1 {C['violet']});
            color: white;
            border: none;
            border-radius: {radius}px;
            font-size: {size}px;
            font-weight: 700;
            letter-spacing: 0.8px;
            min-height: {h}px;
            padding: 0 28px;
        }}
        QPushButton:hover {{
            background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 {C['rose_light']}, stop:1 {C['violet_mid']});
        }}
        QPushButton:pressed {{
            background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 #C03060, stop:1 #5B1FC8);
        }}
        QPushButton:disabled {{
            background: {C['border']};
            color: {C['text_xs']};
        }}
    """

def btn_ghost(color=None, radius=18, size=12):
    c = color or C['rose']
    return f"""
        QPushButton {{
            background: transparent;
            color: {c};
            border: 1.5px solid {c};
            border-radius: {radius}px;
            font-size: {size}px;
            font-weight: 600;
            padding: 6px 18px;
        }}
        QPushButton:hover {{
            background: {c};
            color: white;
        }}
        QPushButton:disabled {{
            border-color: {C['border']};
            color: {C['text_xs']};
        }}
    """

def card_style(border_color=None, bg=None, radius=16, border_w=1):
    bc = border_color or C['border']
    bg_ = bg or C['bg_card']
    return f"""
        QFrame {{
            background: {bg_};
            border: {border_w}px solid {bc};
            border-radius: {radius}px;
        }}
    """

def shadow(widget, blur=18, dx=0, dy=4, color="#00000018"):
    eff = QGraphicsDropShadowEffect()
    eff.setBlurRadius(blur)
    eff.setOffset(dx, dy)
    eff.setColor(QColor(color))
    widget.setGraphicsEffect(eff)
    return eff

def pill_label(text, bg, fg="white", size=9, radius=10):
    lbl = QLabel(text)
    lbl.setStyleSheet(f"""
        background: {bg};
        color: {fg};
        border-radius: {radius}px;
        padding: 2px 8px;
        font-size: {size}px;
        font-weight: 700;
        letter-spacing: 0.3px;
    """)
    return lbl

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  ÖZEL YETENEK SİSTEMİ
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class OzelYetenek(ABC):
    def __init__(self, ad: str, aciklama: str, aktif_mi: bool = False):
        self.ad = ad
        self.aciklama = aciklama
        self.aktif_mi = aktif_mi
        self.kullanildi_mi = False

    @abstractmethod
    def uygula(self, kart, oyun_durumu: dict) -> int:
        pass

    def __str__(self):
        return f"{self.ad}: {self.aciklama}"


class ClutchPlayer(OzelYetenek):
    def __init__(self):
        super().__init__("Clutch Player", "Son 3 turda +10 bonus")

    def uygula(self, kart, oyun_durumu: dict) -> int:
        t, m = oyun_durumu.get("toplam_tur", 12), oyun_durumu.get("mevcut_tur", 0)
        return 10 if m >= t - 3 else 0


class Captain(OzelYetenek):
    def __init__(self):
        super().__init__("Captain", "Aynı branştaki takım kartlarına +5 moral etkisi")

    def uygula(self, kart, oyun_durumu: dict) -> int:
        return 5


class Legend(OzelYetenek):
    def __init__(self):
        super().__init__("Legend", "Bir maçta bir kez özelliği iki kat etkiler", aktif_mi=True)

    def uygula(self, kart, oyun_durumu: dict) -> int:
        if not self.kullanildi_mi:
            self.kullanildi_mi = True
            return oyun_durumu.get("temel_ozellik", 0)
        return 0


class Defender(OzelYetenek):
    def __init__(self):
        super().__init__("Defender", "Rakibin özel yetenek bonusunu yarıya düşürür")

    def uygula(self, kart, oyun_durumu: dict) -> int:
        return 0


class Veteran(OzelYetenek):
    def __init__(self):
        super().__init__("Veteran", "Enerji kaybını %50 azaltır")

    def uygula(self, kart, oyun_durumu: dict) -> int:
        return 3


class Finisher(OzelYetenek):
    def __init__(self):
        super().__init__("Finisher", "Enerjisi düşükken +8 ek bonus alır")

    def uygula(self, kart, oyun_durumu: dict) -> int:
        return 8 if kart.enerji < 40 else 0


YETENEK_FABRIKASI = {
    "Clutch Player": ClutchPlayer,
    "Captain": Captain,
    "Legend": Legend,
    "Defender": Defender,
    "Veteran": Veteran,
    "Finisher": Finisher,
}

def yetenek_olustur(ad: str) -> OzelYetenek:
    cls = YETENEK_FABRIKASI.get(ad)
    return cls() if cls else None

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SPORCU (ABSTRACT)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class Sporcu(ABC):
    _id_sayaci = 1

    def __init__(self, ad, takim, dayaniklilik, enerji, ozel_yetenek_adi):
        self.sporcu_id       = Sporcu._id_sayaci; Sporcu._id_sayaci += 1
        self.sporcu_adi      = ad
        self.sporcu_takim    = takim
        self.dayaniklilik    = dayaniklilik
        self.max_enerji      = enerji
        self.enerji          = enerji
        self.seviye          = 1
        self.deneyim_puani   = 0
        self.kart_kullanildi_mi = False
        self.kazanma_sayisi  = 0
        self.kaybetme_sayisi = 0
        self.kullanim_sayisi = 0
        self.ozel_yetenek    = yetenek_olustur(ozel_yetenek_adi)
        self.moral           = 50

    @abstractmethod
    def performans_hesapla(self, ozellik_adi: str, oyun_durumu: dict) -> float:
        pass

    @abstractmethod
    def brans(self) -> str:
        pass

    @abstractmethod
    def ozellikler(self) -> dict:
        pass

    def _moral_bonusu(self) -> int:
        if self.moral >= 80: return 10
        if self.moral >= 50: return 5
        return -5

    def _enerji_cezasi(self, temel: float) -> float:
        if self.enerji > 70:  return 0
        if self.enerji >= 40: return temel * 0.10
        if self.enerji > 0:   return temel * 0.20
        return 0

    def _seviye_bonusu(self) -> int:
        return (self.seviye - 1) * 5

    def ozel_yetenek_uygula(self, oyun_durumu: dict) -> int:
        return self.ozel_yetenek.uygula(self, oyun_durumu) if self.ozel_yetenek else 0

    def enerji_guncelle(self, sonuc: str, ozel_kullanildi: bool = False):
        kayip = {"kazandı": 5, "kaybetti": 10, "beraberlik": 3}.get(sonuc, 3)
        if ozel_kullanildi: kayip += 5
        if isinstance(self.ozel_yetenek, Veteran): kayip = max(1, kayip // 2)
        self.enerji = max(0, self.enerji - kayip)

    def seviye_atla_kontrol(self) -> bool:
        if self.seviye >= 3: return False
        es  = 4 if self.seviye == 1 else 8
        gal = 2 if self.seviye == 1 else 4
        if self.deneyim_puani >= es or self.kazanma_sayisi >= gal:
            self.seviye    += 1
            self.max_enerji += 10
            self.enerji     = min(self.enerji + 10, self.max_enerji)
            self.dayaniklilik += 5
            for k in list(self.ozellikler().keys()):
                self._ozellik_artir(k, 5)
            return True
        return False

    def _ozellik_artir(self, ozellik_adi: str, miktar: int): pass

    def sporcu_puani_goster(self) -> str:
        ozellik_str = ", ".join(f"{k}: {v}" for k, v in self.ozellikler().items())
        return f"[{self.brans()}] {self.sporcu_adi} | {ozellik_str}"

    def kart_bilgisi_yazdir(self) -> str:
        y = self.ozel_yetenek.ad if self.ozel_yetenek else "—"
        return (f"{self.sporcu_adi} ({self.sporcu_takim})\n"
                f"Enerji: {self.enerji}/{self.max_enerji}  Seviye: {self.seviye}\n"
                f"Dayanıklılık: {self.dayaniklilik}  Deneyim: {self.deneyim_puani}\n"
                f"Yetenek: {y}\n"
                + "\n".join(f"  {k}: {v}" for k, v in self.ozellikler().items()))


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SOMUT SPORCU SINIFLARI
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class Futbolcu(Sporcu):
    def __init__(self, ad, takim, penalti, serbest_vurus, kaleci_karsi, dayaniklilik, enerji, yetenek_adi):
        super().__init__(ad, takim, dayaniklilik, enerji, yetenek_adi)
        self.penalti = penalti
        self.serbest_vurus = serbest_vurus
        self.kaleci_karsi_karsiya = kaleci_karsi

    def brans(self): return "Futbol"

    def ozellikler(self):
        return {"Penaltı": self.penalti, "SerbestVuruş": self.serbest_vurus, "KaleciKarşıKarşıya": self.kaleci_karsi_karsiya}

    def _ozellik_artir(self, ad, m):
        if ad == "Penaltı":            self.penalti = min(99, self.penalti + m)
        elif ad == "SerbestVuruş":     self.serbest_vurus = min(99, self.serbest_vurus + m)
        elif ad == "KaleciKarşıKarşıya": self.kaleci_karsi_karsiya = min(99, self.kaleci_karsi_karsiya + m)

    def performans_hesapla(self, ozellik_adi, oyun_durumu):
        temel = self.ozellikler().get(ozellik_adi, list(self.ozellikler().values())[0])
        return temel - self._enerji_cezasi(temel) + self._moral_bonusu() + self._seviye_bonusu() + self.ozel_yetenek_uygula(oyun_durumu)


class Basketbolcu(Sporcu):
    def __init__(self, ad, takim, ucluk, ikilik, serbest_atis, dayaniklilik, enerji, yetenek_adi):
        super().__init__(ad, takim, dayaniklilik, enerji, yetenek_adi)
        self.ucluk = ucluk
        self.ikilik = ikilik
        self.serbest_atis = serbest_atis

    def brans(self): return "Basketbol"

    def ozellikler(self):
        return {"Üçlük": self.ucluk, "İkilik": self.ikilik, "SerbestAtış": self.serbest_atis}

    def _ozellik_artir(self, ad, m):
        if ad == "Üçlük":      self.ucluk = min(99, self.ucluk + m)
        elif ad == "İkilik":   self.ikilik = min(99, self.ikilik + m)
        elif ad == "SerbestAtış": self.serbest_atis = min(99, self.serbest_atis + m)

    def performans_hesapla(self, ozellik_adi, oyun_durumu):
        temel = self.ozellikler().get(ozellik_adi, list(self.ozellikler().values())[0])
        return temel - self._enerji_cezasi(temel) + self._moral_bonusu() + self._seviye_bonusu() + self.ozel_yetenek_uygula(oyun_durumu)


class Voleybolcu(Sporcu):
    def __init__(self, ad, takim, servis, blok, smac, dayaniklilik, enerji, yetenek_adi):
        super().__init__(ad, takim, dayaniklilik, enerji, yetenek_adi)
        self.servis = servis
        self.blok = blok
        self.smac = smac

    def brans(self): return "Voleybol"

    def ozellikler(self):
        return {"Servis": self.servis, "Blok": self.blok, "Smaç": self.smac}

    def _ozellik_artir(self, ad, m):
        if ad == "Servis":  self.servis = min(99, self.servis + m)
        elif ad == "Blok":  self.blok = min(99, self.blok + m)
        elif ad == "Smaç":  self.smac = min(99, self.smac + m)

    def performans_hesapla(self, ozellik_adi, oyun_durumu):
        temel = self.ozellikler().get(ozellik_adi, list(self.ozellikler().values())[0])
        return temel - self._enerji_cezasi(temel) + self._moral_bonusu() + self._seviye_bonusu() + self.ozel_yetenek_uygula(oyun_durumu)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  VERİ OKUYUCU
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class VeriOkuyucu:
    @staticmethod
    def dosyadan_oku(dosya_yolu: str) -> list:
        sporcular = []
        try:
            with open(dosya_yolu, newline='', encoding='utf-8') as f:
                for satir in csv.DictReader(f):
                    try:
                        tur = satir["tür"].strip()
                        ad, takim = satir["ad"].strip(), satir["takım"].strip()
                        o1, o2, o3 = int(satir["özellik1"]), int(satir["özellik2"]), int(satir["özellik3"])
                        day, enerji = int(satir["dayanıklılık"]), int(satir["enerji"])
                        yetenek = satir["özelYetenek"].strip()
                        if tur == "Futbolcu":
                            sporcular.append(Futbolcu(ad, takim, o1, o2, o3, day, enerji, yetenek))
                        elif tur == "Basketbolcu":
                            sporcular.append(Basketbolcu(ad, takim, o1, o2, o3, day, enerji, yetenek))
                        elif tur == "Voleybolcu":
                            sporcular.append(Voleybolcu(ad, takim, o1, o2, o3, day, enerji, yetenek))
                    except (ValueError, KeyError) as e:
                        print(f"Hatalı satır atlandı: {e}")
        except FileNotFoundError:
            raise FileNotFoundError(f"Dosya bulunamadı: {dosya_yolu}")
        return sporcular


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  STRATEJİLER
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class KartSecmeStratejisi(ABC):
    @abstractmethod
    def kart_sec(self, kartlar: list, oyun_durumu: dict) -> Sporcu:
        pass


class KolayStrateji(KartSecmeStratejisi):
    def kart_sec(self, kartlar, oyun_durumu):
        uygun = [k for k in kartlar if k.enerji > 0]
        return random.choice(uygun) if uygun else None


class OrtaStrateji(KartSecmeStratejisi):
    def kart_sec(self, kartlar, oyun_durumu):
        uygun = [k for k in kartlar if k.enerji > 0]
        if not uygun: return None
        def ort(k): return sum(k.performans_hesapla(o, oyun_durumu) for o in k.ozellikler()) / len(k.ozellikler())
        return max(uygun, key=ort)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  OYUNCU SOYUT SINIFI
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class Oyuncu(ABC):
    def __init__(self, oyuncu_adi: str):
        self.oyuncu_adi          = oyuncu_adi
        self.skor                = 0
        self.moral               = 50
        self.kart_listesi        = []
        self.galibiyet_serisi    = 0
        self.kaybetme_serisi     = 0
        self.toplam_galibiyet    = 0
        self.toplam_maglubiyet   = 0
        self.toplam_beraberlik   = 0
        self.ozel_yetenek_galibiyeti = 0

    def brans_kartlari(self, brans):
        return [k for k in self.kart_listesi if k.brans() == brans and k.enerji > 0]

    def moral_guncelle(self, sonuc):
        if sonuc == "kazandı":
            self.galibiyet_serisi += 1; self.kaybetme_serisi = 0
            if   self.galibiyet_serisi >= 3: self.moral = min(100, self.moral + 15)
            elif self.galibiyet_serisi >= 2: self.moral = min(100, self.moral + 10)
        elif sonuc == "kaybetti":
            self.kaybetme_serisi += 1; self.galibiyet_serisi = 0
            self.moral = max(0, self.moral - 10)

    @abstractmethod
    def kart_sec(self, brans, oyun_durumu) -> Sporcu:
        pass


class Kullanici(Oyuncu):
    def __init__(self):
        super().__init__("Kullanıcı")
        self._secilen_kart = None

    def kart_sec(self, brans, oyun_durumu): return self._secilen_kart
    def kart_ata(self, kart): self._secilen_kart = kart


class Bilgisayar(Oyuncu):
    def __init__(self, strateji: KartSecmeStratejisi):
        super().__init__("Bilgisayar")
        self.strateji = strateji

    def kart_sec(self, brans, oyun_durumu):
        uygun = self.brans_kartlari(brans)
        return self.strateji.kart_sec(uygun, oyun_durumu) if uygun else None


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  MAÇ İSTATİSTİK
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class MacIstatistik:
    def __init__(self):
        self.tur_kayitlari = []

    def tur_ekle(self, tur_no, brans, k_kart, b_kart, ozellik, sonuc, k_puan, b_puan, k_skor, b_skor):
        self.tur_kayitlari.append({
            "tur": tur_no, "branş": brans,
            "k_kart": k_kart, "b_kart": b_kart,
            "özellik": ozellik, "sonuç": sonuc,
            "k_puan": k_puan, "b_puan": b_puan,
            "k_skor": k_skor, "b_skor": b_skor,
        })

    def rapor_olustur(self) -> str:
        lines = ["═"*60, "  MAÇ RAPORU", "═"*60]
        for r in self.tur_kayitlari:
            lines.append(f"Tur {r['tur']:2d} | {r['branş']:10s} | {r['k_kart']:20s} vs {r['b_kart']:20s} | {r['özellik']:20s} | {str(r['sonuç']):12s} | Puan: {r['k_puan']} - {r['b_puan']} | Skor: {r['k_skor']} - {r['b_skor']}")
        return "\n".join(lines)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  OYUN YÖNETİCİ
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

BRANS_SIRASI      = ["Futbol", "Basketbol", "Voleybol"]
BRANS_OZELLİKLERİ = {
    "Futbol":    ["Penaltı", "SerbestVuruş", "KaleciKarşıKarşıya"],
    "Basketbol": ["Üçlük", "İkilik", "SerbestAtış"],
    "Voleybol":  ["Servis", "Blok", "Smaç"],
}

class OyunYonetici:
    def __init__(self, kullanici: Kullanici, bilgisayar: Bilgisayar):
        self.kullanici   = kullanici
        self.bilgisayar  = bilgisayar
        self.mevcut_tur  = 0
        self.toplam_tur  = 12
        self.istatistik  = MacIstatistik()
        self.oyun_bitti  = False

    def mevcut_brans(self): return BRANS_SIRASI[self.mevcut_tur % 3]

    def oyun_durumu(self):
        return {"toplam_tur": self.toplam_tur, "mevcut_tur": self.mevcut_tur}

    def hukmen_kontrol(self, brans):
        k = bool(self.kullanici.brans_kartlari(brans))
        b = bool(self.bilgisayar.brans_kartlari(brans))
        if not k and not b: return "atla"
        if not k: return "hukmen_bilgisayar"
        if not b: return "hukmen_kullanici"
        return None

    def tur_oyna(self, kullanici_kart: Sporcu) -> dict:
        brans = self.mevcut_brans()
        bilgisayar_kart = self.bilgisayar.kart_sec(brans, self.oyun_durumu())
        ozellik = random.choice(BRANS_OZELLİKLERİ[brans])

        k_perf = kullanici_kart.performans_hesapla(ozellik, self.oyun_durumu())
        b_perf = bilgisayar_kart.performans_hesapla(ozellik, self.oyun_durumu())

        # Defender etkisi
        if bilgisayar_kart.ozel_yetenek and isinstance(bilgisayar_kart.ozel_yetenek, Defender): k_perf *= 0.5
        if kullanici_kart.ozel_yetenek  and isinstance(kullanici_kart.ozel_yetenek,  Defender): b_perf *= 0.5

        kazanan = self._kazan_belirle(kullanici_kart, bilgisayar_kart, k_perf, b_perf, ozellik, brans)

        k_ozel = kullanici_kart.ozel_yetenek  and kullanici_kart.ozel_yetenek.ad  in ["Legend", "Clutch Player"]
        b_ozel = bilgisayar_kart.ozel_yetenek and bilgisayar_kart.ozel_yetenek.ad in ["Legend", "Clutch Player"]

        k_puan, b_puan = self._puan_hesapla(kazanan, kullanici_kart, bilgisayar_kart, k_ozel, b_ozel)
        self.kullanici.skor  += k_puan
        self.bilgisayar.skor += b_puan

        if kazanan == "kullanıcı":
            kullanici_kart.enerji_guncelle("kazandı", k_ozel)
            bilgisayar_kart.enerji_guncelle("kaybetti", b_ozel)
            kullanici_kart.kazanma_sayisi  += 1; bilgisayar_kart.kaybetme_sayisi += 1
            self.kullanici.moral_guncelle("kazandı"); self.bilgisayar.moral_guncelle("kaybetti")
            self.kullanici.toplam_galibiyet  += 1; self.bilgisayar.toplam_maglubiyet += 1
        elif kazanan == "bilgisayar":
            kullanici_kart.enerji_guncelle("kaybetti", k_ozel)
            bilgisayar_kart.enerji_guncelle("kazandı", b_ozel)
            bilgisayar_kart.kazanma_sayisi += 1; kullanici_kart.kaybetme_sayisi += 1
            self.bilgisayar.moral_guncelle("kazandı"); self.kullanici.moral_guncelle("kaybetti")
            self.bilgisayar.toplam_galibiyet += 1; self.kullanici.toplam_maglubiyet += 1
        else:
            kullanici_kart.enerji_guncelle("beraberlik")
            bilgisayar_kart.enerji_guncelle("beraberlik")
            self.kullanici.toplam_beraberlik += 1; self.bilgisayar.toplam_beraberlik += 1

        kullanici_kart.deneyim_puani  += (2 if kazanan == "kullanıcı"  else 1 if kazanan == "beraberlik" else 0)
        bilgisayar_kart.deneyim_puani += (2 if kazanan == "bilgisayar" else 1 if kazanan == "beraberlik" else 0)
        kullanici_kart.kullanim_sayisi  += 1
        bilgisayar_kart.kullanim_sayisi += 1

        k_sev = kullanici_kart.seviye_atla_kontrol()
        b_sev = bilgisayar_kart.seviye_atla_kontrol()

        kullanici_kart.moral  = self.kullanici.moral
        bilgisayar_kart.moral = self.bilgisayar.moral

        self.istatistik.tur_ekle(
            self.mevcut_tur + 1, brans,
            kullanici_kart.sporcu_adi, bilgisayar_kart.sporcu_adi,
            ozellik, kazanan, k_puan, b_puan,
            self.kullanici.skor, self.bilgisayar.skor
        )

        self.mevcut_tur += 1
        if self.mevcut_tur >= self.toplam_tur or not self._kart_var_mi():
            self.oyun_bitti = True

        return {
            "brans": brans, "ozellik": ozellik,
            "kullanici_kart": kullanici_kart, "bilgisayar_kart": bilgisayar_kart,
            "k_puan_hesabi": round(k_perf, 1), "b_puan_hesabi": round(b_perf, 1),
            "kazanan": kazanan,
            "k_tur_puan": k_puan, "b_tur_puan": b_puan,
            "k_seviye_atladi": k_sev, "b_seviye_atladi": b_sev,
        }

    def _kazan_belirle(self, k, b, kp, bp, ana_oz, brans):
        if kp > bp: return "kullanıcı"
        if bp > kp: return "bilgisayar"
        for oz in [o for o in BRANS_OZELLİKLERİ[brans] if o != ana_oz]:
            kv = k.performans_hesapla(oz, self.oyun_durumu())
            bv = b.performans_hesapla(oz, self.oyun_durumu())
            if kv > bv: return "kullanıcı"
            if bv > kv: return "bilgisayar"
        ky, by = k.ozel_yetenek_uygula(self.oyun_durumu()), b.ozel_yetenek_uygula(self.oyun_durumu())
        if ky > by: return "kullanıcı"
        if by > ky: return "bilgisayar"
        if k.dayaniklilik > b.dayaniklilik: return "kullanıcı"
        if b.dayaniklilik > k.dayaniklilik: return "bilgisayar"
        if k.enerji > b.enerji: return "kullanıcı"
        if b.enerji > k.enerji: return "bilgisayar"
        if k.seviye > b.seviye: return "kullanıcı"
        if b.seviye > k.seviye: return "bilgisayar"
        return "beraberlik"

    def _puan_hesapla(self, kazanan, kk, bk, k_oz, b_oz):
        kp = bp = 0
        if kazanan == "kullanıcı":
            kp = 15 if k_oz else 10
            if kk.enerji < 30: kp += 5
            if self.kullanici.galibiyet_serisi >= 5: kp += 20
            elif self.kullanici.galibiyet_serisi >= 3: kp += 10
            self.kullanici.ozel_yetenek_galibiyeti += (1 if k_oz else 0)
        elif kazanan == "bilgisayar":
            bp = 15 if b_oz else 10
            if bk.enerji < 30: bp += 5
            if self.bilgisayar.galibiyet_serisi >= 5: bp += 20
            elif self.bilgisayar.galibiyet_serisi >= 3: bp += 10
        return kp, bp

    def _kart_var_mi(self):
        return any(k.enerji > 0 for k in self.kullanici.kart_listesi) or \
               any(k.enerji > 0 for k in self.bilgisayar.kart_listesi)

    def kazanani_belirle(self) -> str:
        k, b = self.kullanici, self.bilgisayar
        if k.skor != b.skor: return k.oyuncu_adi if k.skor > b.skor else b.oyuncu_adi
        if k.toplam_galibiyet != b.toplam_galibiyet:
            return k.oyuncu_adi if k.toplam_galibiyet > b.toplam_galibiyet else b.oyuncu_adi
        ke = sum(c.enerji for c in k.kart_listesi)
        be = sum(c.enerji for c in b.kart_listesi)
        if ke != be: return k.oyuncu_adi if ke > be else b.oyuncu_adi
        ks = sum(1 for c in k.kart_listesi if c.seviye == 3)
        bs = sum(1 for c in b.kart_listesi if c.seviye == 3)
        if ks != bs: return k.oyuncu_adi if ks > bs else b.oyuncu_adi
        if k.ozel_yetenek_galibiyeti != b.ozel_yetenek_galibiyeti:
            return k.oyuncu_adi if k.ozel_yetenek_galibiyeti > b.ozel_yetenek_galibiyeti else b.oyuncu_adi
        if k.toplam_beraberlik != b.toplam_beraberlik:
            return k.oyuncu_adi if k.toplam_beraberlik < b.toplam_beraberlik else b.oyuncu_adi
        return "Beraberlik"


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  UI BİLEŞENLERİ
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class GradientBar(QWidget):
    """Üst başlık gradyan bandı."""
    def __init__(self, h=5, parent=None):
        super().__init__(parent)
        self.setFixedHeight(h)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        g = QLinearGradient(0, 0, self.width(), 0)
        g.setColorAt(0.0,  QColor(C['rose']))
        g.setColorAt(0.4,  QColor(C['violet']))
        g.setColorAt(0.7,  QColor(C['lilac']))
        g.setColorAt(1.0,  QColor(C['rose_light']))
        p.fillRect(self.rect(), QBrush(g))


class StatBadge(QFrame):
    """Küçük istatistik rozeti."""
    def __init__(self, ikon, deger, etiket, renk, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background: white;
                border: 1px solid {C['border_s']};
                border-radius: 12px;
            }}
        """)
        shadow(self, blur=12, dy=2, color="#00000010")
        lo = QVBoxLayout(self)
        lo.setContentsMargins(14, 10, 14, 10)
        lo.setSpacing(2)
        top = QHBoxLayout()
        icon_lbl = QLabel(ikon)
        icon_lbl.setStyleSheet(f"font-size:18px; background:transparent; border:none;")
        top.addWidget(icon_lbl)
        top.addStretch()
        self.val_lbl = QLabel(str(deger))
        self.val_lbl.setStyleSheet(f"font-size:20px; font-weight:800; color:{renk}; background:transparent; border:none;")
        lo.addLayout(top)
        lo.addWidget(self.val_lbl)
        etk = QLabel(etiket)
        etk.setStyleSheet(f"font-size:9px; color:{C['text_xs']}; background:transparent; border:none; letter-spacing:0.5px;")
        lo.addWidget(etk)

    def set_value(self, v):
        self.val_lbl.setText(str(v))


class SkorBandi(QFrame):
    """Üst skor & durum bandı."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(90)
        self.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 {C['bg_dark']}, stop:0.5 {C['bg_mid']}, stop:1 #6B2080);
                border-radius: 18px;
            }}
        """)
        shadow(self, blur=20, dy=4, color="#00000030")
        lo = QHBoxLayout(self)
        lo.setContentsMargins(24, 0, 24, 0)

        def oyuncu_blok(isim, renk, align=Qt.AlignLeft):
            col = QVBoxLayout()
            col.setSpacing(2)
            n = QLabel(isim)
            n.setStyleSheet(f"color:rgba(255,255,255,0.7); font-size:11px; font-weight:600; background:transparent;")
            n.setAlignment(align)
            s = QLabel("0")
            s.setStyleSheet(f"color:{renk}; font-size:32px; font-weight:900; background:transparent;")
            s.setAlignment(align)
            m = QLabel("💭 Moral: 50")
            m.setStyleSheet(f"color:rgba(255,255,255,0.45); font-size:9px; background:transparent;")
            m.setAlignment(align)
            col.addWidget(n); col.addWidget(s); col.addWidget(m)
            return col, s, m

        # Sol – kullanıcı
        k_col, self.k_skor_lbl, self.k_moral_lbl = oyuncu_blok("👤  OYUNCU", C['gold'])
        lo.addLayout(k_col)
        lo.addStretch()

        # Orta
        mid = QVBoxLayout()
        mid.setAlignment(Qt.AlignCenter)
        vs = QLabel("VS")
        vs.setStyleSheet(f"color:{C['rose_pale']}; font-size:22px; font-weight:900; background:transparent;")
        vs.setAlignment(Qt.AlignCenter)
        self.tur_lbl = QLabel("Tur 1 / 12")
        self.tur_lbl.setStyleSheet(f"color:rgba(255,255,255,0.55); font-size:10px; background:transparent;")
        self.tur_lbl.setAlignment(Qt.AlignCenter)
        self.brans_lbl = QLabel("⚽  Futbol")
        self.brans_lbl.setStyleSheet(f"color:white; font-size:13px; font-weight:700; background:transparent;")
        self.brans_lbl.setAlignment(Qt.AlignCenter)
        mid.addWidget(vs); mid.addWidget(self.tur_lbl); mid.addWidget(self.brans_lbl)
        lo.addLayout(mid)
        lo.addStretch()

        # Sağ – bilgisayar
        b_col, self.b_skor_lbl, self.b_moral_lbl = oyuncu_blok("🤖  BİLGİSAYAR", C['violet_light'], Qt.AlignRight)
        lo.addLayout(b_col)

    def guncelle(self, tur, brans, k_skor, b_skor, k_moral, b_moral):
        e = {"Futbol":"⚽","Basketbol":"🏀","Voleybol":"🏐"}.get(brans,"🎮")
        self.tur_lbl.setText(f"Tur {tur} / 12")
        self.brans_lbl.setText(f"{e}  {brans}")
        self.k_skor_lbl.setText(str(k_skor))
        self.b_skor_lbl.setText(str(b_skor))
        self.k_moral_lbl.setText(f"💭 Moral: {k_moral}")
        self.b_moral_lbl.setText(f"💭 Moral: {b_moral}")


class KartKarti(QFrame):
    """Profesyonel kart widget'ı."""
    tikla = pyqtSignal(object)

    BOYUT = QSize(160, 238)

    def __init__(self, sporcu: Sporcu, secili=False, tiklanabilir=True, parent=None):
        super().__init__(parent)
        self.sporcu = sporcu
        self.secili = secili
        self._tiklanabilir = tiklanabilir
        self.setFixedSize(self.BOYUT)
        if tiklanabilir: self.setCursor(Qt.PointingHandCursor)
        self._ciz()

    def _ciz(self):
        s = self.sporcu
        tema = BRANS_TEMA.get(s.brans(), BRANS_TEMA["Futbol"])
        ana_renk = tema["ana"]
        arka_renk = tema["arka"]
        g1, g2 = tema["gradient"]

        oynanamaz = s.enerji == 0
        kritik    = 0 < s.enerji < 20

        # Çerçeve stili
        if self.secili:
            self.setStyleSheet(f"""
                QFrame {{
                    background: {arka_renk};
                    border: 2.5px solid {C['gold']};
                    border-radius: 16px;
                }}
            """)
            shadow(self, blur=22, dy=0, color=C['gold'] + "80")
        elif oynanamaz:
            self.setStyleSheet(f"QFrame {{ background: {C['bg2']}; border: 1.5px solid {C['border']}; border-radius: 16px; }}")
        elif kritik:
            self.setStyleSheet(f"QFrame {{ background: #FFF0F2; border: 2px dashed {C['danger']}; border-radius: 16px; }}")
            shadow(self, blur=12, dy=2, color="#FF4B6E30")
        elif self._tiklanabilir:
            self.setStyleSheet(f"QFrame {{ background: {arka_renk}; border: 1.5px solid {ana_renk}40; border-radius: 16px; }}")
            shadow(self, blur=10, dy=3, color="#00000015")
        else:
            self.setStyleSheet(f"QFrame {{ background: {C['bg2']}; border: 1px solid {C['border']}; border-radius: 16px; }}")

        # Eski layout temizle
        if self.layout():
            QWidget().setLayout(self.layout())

        lo = QVBoxLayout(self)
        lo.setContentsMargins(0, 0, 0, 0)
        lo.setSpacing(0)

        # ── Üst renkli başlık şeridi ──
        header = QFrame()
        header.setFixedHeight(52)
        header.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                    stop:0 {g1}, stop:1 {g2});
                border-top-left-radius: 14px;
                border-top-right-radius: 14px;
            }}
        """)
        h_lo = QHBoxLayout(header)
        h_lo.setContentsMargins(10, 6, 10, 6)

        brans_lbl = QLabel(f"{tema['emoji']} {s.brans()}")
        brans_lbl.setStyleSheet("color:rgba(255,255,255,0.9); font-size:9px; font-weight:700; background:transparent;")
        h_lo.addWidget(brans_lbl)
        h_lo.addStretch()

        stars = "★" * s.seviye + "☆" * (3 - s.seviye)
        sev_lbl = QLabel(stars)
        sev_lbl.setStyleSheet(f"color:{C['gold']}; font-size:9px; background:transparent;")
        h_lo.addWidget(sev_lbl)

        lo.addWidget(header)

        # ── İçerik ──
        body = QWidget()
        body.setStyleSheet("background:transparent;")
        b_lo = QVBoxLayout(body)
        b_lo.setContentsMargins(10, 8, 10, 8)
        b_lo.setSpacing(4)

        # İsim
        isim = QLabel(s.sporcu_adi)
        isim.setStyleSheet(f"font-size:11px; font-weight:800; color:{C['text_h']}; background:transparent;")
        isim.setWordWrap(True)
        b_lo.addWidget(isim)

        # Takım
        takim = QLabel(s.sporcu_takim)
        takim.setStyleSheet(f"font-size:8px; color:{C['text_xs']}; background:transparent;")
        b_lo.addWidget(takim)

        # Ayraç
        line = QFrame(); line.setFrameShape(QFrame.HLine)
        line.setStyleSheet(f"background:{C['border_s']}; max-height:1px;")
        b_lo.addWidget(line)

        # Özellikler
        for oz, val in s.ozellikler().items():
            r = QHBoxLayout()
            r.setSpacing(0)
            oz_l = QLabel(oz[:10])
            oz_l.setStyleSheet(f"font-size:8px; color:{C['text_s']}; background:transparent;")
            val_l = QLabel(str(val))
            val_l.setStyleSheet(f"font-size:9px; font-weight:800; color:{ana_renk}; background:transparent;")
            r.addWidget(oz_l); r.addStretch(); r.addWidget(val_l)
            b_lo.addLayout(r)

        # Enerji bar
        bar = QProgressBar()
        bar.setRange(0, s.max_enerji); bar.setValue(s.enerji)
        bar.setTextVisible(False); bar.setFixedHeight(5)
        bc = C['danger'] if kritik else (C['warning'] if s.enerji < 50 else C['success'])
        if oynanamaz: bc = C['border']
        bar.setStyleSheet(f"QProgressBar {{background:{C['border_s']};border-radius:2px;}} QProgressBar::chunk {{background:{bc};border-radius:2px;}}")
        b_lo.addWidget(bar)

        e_lbl = QLabel(f"⚡ {s.enerji}/{s.max_enerji}")
        color_ = C['danger'] if kritik else (C['warning'] if s.enerji < 50 else C['text_s'])
        if oynanamaz: e_lbl.setText("💀 Tükendi"); color_ = C['text_xs']
        e_lbl.setStyleSheet(f"font-size:8px; color:{color_}; font-weight:600; background:transparent;")
        b_lo.addWidget(e_lbl)

        # Yetenek
        if s.ozel_yetenek:
            yet = QLabel(f"✨  {s.ozel_yetenek.ad}")
            yet.setStyleSheet(f"font-size:7px; color:{C['violet']}; font-style:italic; background:transparent;")
            b_lo.addWidget(yet)

        # Uyarı rozeti
        if oynanamaz:
            w = pill_label("OYNANAMAZ", C['text_xs'], "white", 8, 6)
            b_lo.addWidget(w)
        elif kritik:
            w = pill_label("⚠ KRİTİK", C['danger'], "white", 8, 6)
            b_lo.addWidget(w)

        lo.addWidget(body)

        # Opaklık – oynanamaz veya pasif branş
        if oynanamaz or (not self._tiklanabilir and self.parent() is None):
            pass  # opacity via style

    def mousePressEvent(self, e):
        if self._tiklanabilir and self.sporcu.enerji > 0:
            self.tikla.emit(self.sporcu)

    def set_secili(self, secili: bool):
        self.secili = secili
        self._ciz()


class SonucPaneli(QFrame):
    """Tur sonuç kartı."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background: white;
                border: 1px solid {C['border_s']};
                border-radius: 16px;
            }}
        """)
        shadow(self, blur=16, dy=3, color="#00000012")
        lo = QVBoxLayout(self)
        lo.setContentsMargins(16, 14, 16, 14)
        lo.setSpacing(8)

        self.baslik = QLabel("Tur Bekleniyor")
        self.baslik.setStyleSheet(f"font-size:14px; font-weight:800; color:{C['text_h']};")
        self.baslik.setAlignment(Qt.AlignCenter)
        lo.addWidget(self.baslik)

        line = QFrame(); line.setFrameShape(QFrame.HLine)
        line.setStyleSheet(f"background:{C['border_s']}; max-height:1px;")
        lo.addWidget(line)

        self.icerik = QLabel("Bir kart seçin ve oynayın.")
        self.icerik.setStyleSheet(f"font-size:11px; color:{C['text_s']}; line-height:1.6;")
        self.icerik.setWordWrap(True)
        self.icerik.setAlignment(Qt.AlignCenter)
        lo.addWidget(self.icerik)

    def guncelle(self, sonuc: dict):
        kazanan = sonuc.get("kazanan", "")
        if kazanan == "kullanıcı":
            self.baslik.setText("🏆  Turu Kazandınız!")
            self.baslik.setStyleSheet(f"font-size:14px; font-weight:800; color:{C['success']};")
        elif kazanan == "bilgisayar":
            self.baslik.setText("🤖  Bilgisayar Kazandı")
            self.baslik.setStyleSheet(f"font-size:14px; font-weight:800; color:{C['rose']};")
        else:
            self.baslik.setText("🤝  Beraberlik")
            self.baslik.setStyleSheet(f"font-size:14px; font-weight:800; color:{C['text_s']};")

        kk = sonuc.get("kullanici_kart"); bk = sonuc.get("bilgisayar_kart")
        oz = sonuc.get("ozellik",""); kp = sonuc.get("k_puan_hesabi",0); bp = sonuc.get("b_puan_hesabi",0)
        ktp = sonuc.get("k_tur_puan",0); btp = sonuc.get("b_tur_puan",0)

        txt = (f"<b>Branş:</b> {sonuc.get('brans','')}<br>"
               f"<b>Özellik:</b> {oz}<br><br>"
               f"<b>👤</b> {kk.sporcu_adi if kk else '—'}  →  <b style='color:{C['success']}'>{kp}</b><br>"
               f"<b>🤖</b> {bk.sporcu_adi if bk else '—'}  →  <b style='color:{C['rose']}'>{bp}</b>")

        if ktp: txt += f"<br><br>✨ +<b>{ktp}</b> puan kazandınız!"
        if sonuc.get("k_seviye_atladi"): txt += f"<br>⬆️ <b>{kk.sporcu_adi}</b> seviye atladı!"
        if sonuc.get("b_seviye_atladi"): txt += f"<br>⬆️ <b>{bk.sporcu_adi}</b> seviye atladı!"

        self.icerik.setText(txt)


class KartAlani(QScrollArea):
    """Kart listesini grid biçiminde gösteren scroll alanı."""
    kart_secildi = pyqtSignal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setStyleSheet("border:none; background:transparent;")
        self._container = QWidget(); self._container.setStyleSheet("background:transparent;")
        self._grid = QGridLayout(self._container)
        self._grid.setSpacing(10)
        self._grid.setContentsMargins(4, 4, 4, 4)
        self._grid.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.setWidget(self._container)
        self._widgets = {}

    def goster(self, kartlar: list, aktif_brans: str = None,
               tiklanabilir: bool = True, secili: Sporcu = None):
        # Temizle
        while self._grid.count():
            w = self._grid.takeAt(0).widget()
            if w: w.deleteLater()
        self._widgets.clear()

        r = c = 0
        for k in kartlar:
            s = (secili is not None and k.sporcu_id == secili.sporcu_id)
            tik = tiklanabilir and (aktif_brans is None or k.brans() == aktif_brans) and k.enerji > 0
            kw = KartKarti(k, secili=s, tiklanabilir=tik)
            if tiklanabilir and (aktif_brans is None or k.brans() == aktif_brans):
                kw.tikla.connect(self.kart_secildi)
            # Soluklaştır – pasif branş veya tükendi
            if not tik:
                from PyQt5.QtWidgets import QGraphicsOpacityEffect
                eff = QGraphicsOpacityEffect(); eff.setOpacity(0.38)
                kw.setGraphicsEffect(eff)
            self._grid.addWidget(kw, r, c)
            self._widgets[k.sporcu_id] = kw
            c += 1
            if c >= 2: c = 0; r += 1


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  EKRANLAR
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class BaslangicEkrani(QWidget):
    baslat = pyqtSignal(str, str)   # zorluk, dosya

    def __init__(self, parent=None):
        super().__init__(parent)
        self._kur()

    def _kur(self):
        lo = QVBoxLayout(self)
        lo.setAlignment(Qt.AlignCenter)
        lo.setContentsMargins(0, 0, 0, 0)
        lo.setSpacing(0)

        # Tam sayfa gradyan arka plan
        self.setStyleSheet(f"""
            QWidget {{
                background: qradialgradient(cx:0.5, cy:0.35, radius:0.75,
                    stop:0 #FFEAF5, stop:0.55 #F0E0FF, stop:1 #E8D5FF);
            }}
        """)

        # İçerik kartı
        kart = QFrame()
        kart.setStyleSheet(f"""
            QFrame {{
                background: rgba(255,255,255,0.72);
                border: 1px solid {C['border']};
                border-radius: 28px;
            }}
        """)
        kart.setFixedWidth(480)
        shadow(kart, blur=40, dy=8, color="#00000020")

        k_lo = QVBoxLayout(kart)
        k_lo.setContentsMargins(48, 44, 48, 44)
        k_lo.setSpacing(20)

        # Logo + başlık
        logo = QLabel("🏆")
        logo.setStyleSheet("font-size:64px; background:transparent;")
        logo.setAlignment(Qt.AlignCenter)
        k_lo.addWidget(logo)

        baslik = QLabel("AKILLI SPORCU\nKART LİGİ")
        baslik.setStyleSheet(f"""
            font-size:28px; font-weight:900; color:{C['text_h']};
            letter-spacing:3px; line-height:1.25; background:transparent;
        """)
        baslik.setAlignment(Qt.AlignCenter)
        k_lo.addWidget(baslik)

        alt = QLabel("Kocaeli Sağlık ve Teknoloji Üniversitesi\nProgramlama Lab II  ·  Proje 1")
        alt.setStyleSheet(f"font-size:11px; color:{C['text_s']}; letter-spacing:0.5px; background:transparent;")
        alt.setAlignment(Qt.AlignCenter)
        k_lo.addWidget(alt)

        # Ayraç
        bar = GradientBar(3)
        k_lo.addWidget(bar)

        # Dosya seçimi
        dosya_frame = self._input_frame("📂  Sporcu Veri Dosyası")
        dosya_row = QHBoxLayout()
        self.dosya_edit = self._line_edit("sporcular.csv")
        goz = QPushButton("Gözat")
        goz.setStyleSheet(btn_ghost(C['violet'], 14, 11))
        goz.setFixedWidth(64)
        goz.clicked.connect(self._dosya_sec)
        dosya_row.addWidget(self.dosya_edit)
        dosya_row.addWidget(goz)
        dosya_frame.layout().addLayout(dosya_row)
        k_lo.addWidget(dosya_frame)

        # Zorluk
        zorluk_frame = self._input_frame("🎮  Zorluk Seviyesi")
        self.zorluk_group = QButtonGroup()
        z_row = QHBoxLayout()
        for z, e in [("Kolay","😊"), ("Orta","🔥")]:
            rb = QRadioButton(f"{e}  {z}")
            rb.setStyleSheet(f"font-size:13px; color:{C['text_b']}; background:transparent;")
            if z == "Orta": rb.setChecked(True)
            self.zorluk_group.addButton(rb)
            z_row.addWidget(rb)
        zorluk_frame.layout().addLayout(z_row)
        k_lo.addWidget(zorluk_frame)

        # Başlat
        btn = QPushButton("🚀   LİGİ BAŞLAT")
        btn.setStyleSheet(btn_primary(size=15, radius=26, h=52))
        btn.clicked.connect(self._baslat)
        shadow(btn, blur=16, dy=4, color=C['rose'] + "50")
        k_lo.addWidget(btn)

        lo.addWidget(kart, 0, Qt.AlignCenter)

    def _input_frame(self, title):
        f = QFrame()
        f.setStyleSheet(f"QFrame {{ background:rgba(255,255,255,0.6); border:1px solid {C['border_s']}; border-radius:14px; }}")
        fl = QVBoxLayout(f)
        fl.setContentsMargins(16, 12, 16, 12)
        fl.setSpacing(8)
        t = QLabel(title)
        t.setStyleSheet(f"font-size:11px; font-weight:700; color:{C['text_s']}; letter-spacing:0.5px; background:transparent;")
        fl.addWidget(t)
        return f

    def _line_edit(self, placeholder=""):
        from PyQt5.QtWidgets import QLineEdit
        le = QLineEdit(placeholder)
        le.setStyleSheet(f"""
            QLineEdit {{
                border: 1.5px solid {C['border']};
                border-radius: 10px;
                padding: 7px 12px;
                font-size: 12px;
                background: white;
                color: {C['text_b']};
            }}
            QLineEdit:focus {{ border-color: {C['violet']}; }}
        """)
        return le

    def _dosya_sec(self):
        d, _ = QFileDialog.getOpenFileName(self, "Sporcu Dosyası", "", "CSV (*.csv);;TXT (*.txt)")
        if d: self.dosya_edit.setText(d)

    def _baslat(self):
        for rb in self.zorluk_group.buttons():
            if rb.isChecked():
                zorluk = rb.text().split()[-1]
                break
        self.baslat.emit(zorluk, self.dosya_edit.text().strip())


class OyunEkrani(QWidget):
    def __init__(self, oy: OyunYonetici, parent=None):
        super().__init__(parent)
        self.oy = oy
        self.secilen = None
        self._bil_gizli = True
        self._kur()
        self._guncelle()

    def _kur(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(18, 14, 18, 14)
        root.setSpacing(12)

        # ── Gradient üst çubuk ──
        root.addWidget(GradientBar(4))

        # ── Başlık satırı ──
        baslik_row = QHBoxLayout()
        t = QLabel("✦  AKILLI SPORCU KART LİGİ")
        t.setStyleSheet(f"font-size:16px; font-weight:900; color:{C['text_h']}; letter-spacing:2px;")
        baslik_row.addWidget(t)
        baslik_row.addStretch()

        self.goster_btn = QPushButton("👁  Rakip Kartlarını Göster")
        self.goster_btn.setStyleSheet(btn_ghost(C['violet'], 16, 11))
        self.goster_btn.clicked.connect(self._toggle_bil)
        baslik_row.addWidget(self.goster_btn)
        root.addLayout(baslik_row)

        # ── Skor bandı ──
        self.skor_bandi = SkorBandi()
        root.addWidget(self.skor_bandi)

        # ── İçerik alanı ──
        icerik = QHBoxLayout()
        icerik.setSpacing(14)

        # Sol – kullanıcı kartları
        sol_frame = QFrame()
        sol_frame.setStyleSheet(f"QFrame {{ background: rgba(255,255,255,0.5); border: 1px solid {C['border_s']}; border-radius: 16px; }}")
        shadow(sol_frame, blur=12, dy=3, color="#00000010")
        sol_lo = QVBoxLayout(sol_frame)
        sol_lo.setContentsMargins(12, 12, 12, 12)
        sol_lo.setSpacing(8)
        sol_baslik = QLabel("👤  Kartlarım")
        sol_baslik.setStyleSheet(f"font-size:12px; font-weight:700; color:{C['text_b']};")
        sol_lo.addWidget(sol_baslik)
        self.k_alan = KartAlani()
        self.k_alan.kart_secildi.connect(self._kart_sec)
        sol_lo.addWidget(self.k_alan)
        icerik.addWidget(sol_frame, 5)

        # Orta – kontrol paneli
        orta = QVBoxLayout()
        orta.setSpacing(10)
        orta.setAlignment(Qt.AlignTop)

        # Seçili kart bilgisi
        self.secili_frame = QFrame()
        self.secili_frame.setStyleSheet(f"""
            QFrame {{
                background: {C['violet_pale']};
                border: 1.5px dashed {C['violet_light']};
                border-radius: 14px;
            }}
        """)
        self.secili_frame.setMinimumHeight(68)
        sf_lo = QVBoxLayout(self.secili_frame)
        sf_lo.setContentsMargins(12, 10, 12, 10)
        self.secili_lbl = QLabel("← Kart seçin")
        self.secili_lbl.setStyleSheet(f"font-size:11px; color:{C['text_s']}; background:transparent;")
        self.secili_lbl.setAlignment(Qt.AlignCenter)
        self.secili_lbl.setWordWrap(True)
        sf_lo.addWidget(self.secili_lbl)
        orta.addWidget(self.secili_frame)

        # Oyna butonu
        self.oyna_btn = QPushButton("▶   TURU OYNA")
        self.oyna_btn.setStyleSheet(btn_primary(size=14, radius=24, h=50))
        self.oyna_btn.setEnabled(False)
        self.oyna_btn.clicked.connect(self._oyna)
        shadow(self.oyna_btn, blur=14, dy=4, color=C['rose'] + "40")
        orta.addWidget(self.oyna_btn)

        # Sonuç paneli
        self.sonuc_p = SonucPaneli()
        self.sonuc_p.setMinimumHeight(160)
        orta.addWidget(self.sonuc_p)

        # İstatistik butonu
        ist_btn = QPushButton("📊  İstatistikler")
        ist_btn.setStyleSheet(btn_ghost(C['rose'], 18, 11))
        ist_btn.clicked.connect(self._istatistik)
        orta.addWidget(ist_btn)
        orta.addStretch()

        icerik.addLayout(orta, 3)

        # Sağ – bilgisayar kartları
        sag_frame = QFrame()
        sag_frame.setStyleSheet(sol_frame.styleSheet())
        shadow(sag_frame, blur=12, dy=3, color="#00000010")
        sag_lo = QVBoxLayout(sag_frame)
        sag_lo.setContentsMargins(12, 12, 12, 12)
        sag_lo.setSpacing(8)
        sag_baslik = QLabel("🤖  Rakip Kartları")
        sag_baslik.setStyleSheet(f"font-size:12px; font-weight:700; color:{C['text_b']};")
        sag_lo.addWidget(sag_baslik)
        self.b_alan = KartAlani()
        sag_lo.addWidget(self.b_alan)
        self.b_gizli_lbl = QLabel("🔒  Rakip kartları gizlendi")
        self.b_gizli_lbl.setStyleSheet(f"color:{C['text_xs']}; font-size:12px; padding:20px;")
        self.b_gizli_lbl.setAlignment(Qt.AlignCenter)
        sag_lo.addWidget(self.b_gizli_lbl)
        icerik.addWidget(sag_frame, 5)

        root.addLayout(icerik, 1)

    def _toggle_bil(self):
        self._bil_gizli = not self._bil_gizli
        self.goster_btn.setText(
            "🙈  Rakip Kartlarını Gizle" if not self._bil_gizli
            else "👁  Rakip Kartlarını Göster"
        )
        self._guncelle()

    def _guncelle(self):
        brans = self.oy.mevcut_brans()
        self.skor_bandi.guncelle(
            self.oy.mevcut_tur + 1, brans,
            self.oy.kullanici.skor, self.oy.bilgisayar.skor,
            self.oy.kullanici.moral, self.oy.bilgisayar.moral
        )
        # Kullanıcı kartları
        self.k_alan.goster(
            self.oy.kullanici.kart_listesi,
            aktif_brans=brans,
            tiklanabilir=True,
            secili=self.secilen
        )
        # Bilgisayar kartları
        self.b_alan.setVisible(not self._bil_gizli)
        self.b_gizli_lbl.setVisible(self._bil_gizli)
        if not self._bil_gizli:
            self.b_alan.goster(self.oy.bilgisayar.kart_listesi, tiklanabilir=False)

    def _kart_sec(self, sporcu: Sporcu):
        brans = self.oy.mevcut_brans()
        if sporcu.brans() != brans:
            QMessageBox.warning(self, "Hatalı Seçim",
                f"Bu tur için <b>{brans}</b> branşı kartı gerekiyor!")
            return
        self.secilen = sporcu
        self.oy.kullanici.kart_ata(sporcu)
        self.oyna_btn.setEnabled(True)
        self.secili_lbl.setText(
            f"<b>{sporcu.sporcu_adi}</b><br>"
            f"<span style='color:{C['text_xs']}'>{sporcu.sporcu_takim}  ·  ⚡{sporcu.enerji}</span>"
        )
        self._guncelle()

    def _oyna(self):
        if not self.secilen: return
        sonuc = self.oy.tur_oyna(self.secilen)
        self.secilen = None
        self.oy.kullanici.kart_ata(None)
        self.oyna_btn.setEnabled(False)
        self.secili_lbl.setText("← Kart seçin")
        self.sonuc_p.guncelle(sonuc)
        self._guncelle()
        if self.oy.oyun_bitti:
            QTimer.singleShot(600, self._oyun_sonu)

    def _istatistik(self):
        IstatistikDlg(self.oy.istatistik, self).exec_()

    def _oyun_sonu(self):
        OyunSonuDlg(self.oy, self).exec_()


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  DİALOGLAR
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class IstatistikDlg(QDialog):
    def __init__(self, ist: MacIstatistik, parent=None):
        super().__init__(parent)
        self.setWindowTitle("📊 Maç İstatistikleri")
        self.setMinimumSize(960, 520)
        self.setStyleSheet(GLOBAL_STYLE + f"QDialog {{ background:{C['bg']}; }}")
        lo = QVBoxLayout(self)
        lo.setContentsMargins(20, 16, 20, 16)
        lo.setSpacing(12)

        lo.addWidget(GradientBar(3))

        h = QLabel("📊  Detaylı Maç İstatistikleri")
        h.setStyleSheet(f"font-size:17px; font-weight:800; color:{C['text_h']};")
        lo.addWidget(h)

        tablo = QTableWidget(len(ist.tur_kayitlari), 9)
        tablo.setHorizontalHeaderLabels(["Tur","Branş","Kullanıcı","Bilgisayar","Özellik","K Puan","B Puan","Sonuç","Skor"])
        tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        tablo.setShowGrid(False)
        tablo.setAlternatingRowColors(True)
        tablo.verticalHeader().setVisible(False)
        tablo.setStyleSheet(f"""
            QTableWidget {{
                background: white;
                border: 1px solid {C['border_s']};
                border-radius: 12px;
                font-size: 11px;
            }}
            QHeaderView::section {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 {C['rose']}, stop:1 {C['violet']});
                color: white;
                font-weight: 700;
                font-size: 10px;
                padding: 8px 4px;
                border: none;
                letter-spacing: 0.3px;
            }}
            QTableWidget::item {{ padding: 5px 8px; }}
            QTableWidget::item:alternate {{ background: {C['bg']}; }}
            QTableWidget::item:selected {{ background: {C['violet_pale']}; color:{C['text_h']}; }}
        """)

        sonuc_renk = {"kullanıcı": "#E8F7EA", "bilgisayar": "#FDEDF2", "beraberlik": "#FFF8E1"}
        for i, r in enumerate(ist.tur_kayitlari):
            s_ikon = {"kullanıcı":"🏆","bilgisayar":"🤖","beraberlik":"🤝"}.get(r["sonuç"],"")
            vals = [str(r["tur"]), r["branş"], r["k_kart"], r["b_kart"],
                    r["özellik"], str(r["k_puan"]), str(r["b_puan"]),
                    f"{s_ikon} {r['sonuç']}", f"{r['k_skor']} – {r['b_skor']}"]
            bg = QColor(sonuc_renk.get(r["sonuç"], "white"))
            for j, v in enumerate(vals):
                itm = QTableWidgetItem(v)
                itm.setTextAlignment(Qt.AlignCenter)
                itm.setBackground(bg)
                tablo.setItem(i, j, itm)

        lo.addWidget(tablo)

        kapat = QPushButton("Kapat")
        kapat.setStyleSheet(btn_ghost(C['rose'], 18, 12))
        kapat.setFixedWidth(120)
        kapat.clicked.connect(self.accept)
        lo.addWidget(kapat, 0, Qt.AlignRight)


class OyunSonuDlg(QDialog):
    def __init__(self, oy: OyunYonetici, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🏁 Lig Sona Erdi!")
        self.setMinimumSize(540, 460)
        self.setStyleSheet(GLOBAL_STYLE + f"QDialog {{ background:{C['bg']}; }}")
        lo = QVBoxLayout(self)
        lo.setContentsMargins(36, 28, 36, 28)
        lo.setSpacing(16)

        lo.addWidget(GradientBar(3))

        kazanan = oy.kazanani_belirle()
        k, b = oy.kullanici, oy.bilgisayar

        if kazanan == k.oyuncu_adi:
            emoji, renk, mesaj = "🏆", C['success'],  f"Tebrikler! {k.oyuncu_adi} Kazandı!"
        elif kazanan == b.oyuncu_adi:
            emoji, renk, mesaj = "🤖", C['violet'],   "Bilgisayar Kazandı!"
        else:
            emoji, renk, mesaj = "🤝", C['text_s'],   "Beraberlik!"

        ikn = QLabel(emoji); ikn.setStyleSheet("font-size:72px; background:transparent;"); ikn.setAlignment(Qt.AlignCenter)
        lo.addWidget(ikn)

        msg = QLabel(mesaj)
        msg.setStyleSheet(f"font-size:22px; font-weight:900; color:{renk}; background:transparent;")
        msg.setAlignment(Qt.AlignCenter)
        lo.addWidget(msg)

        # Skor kartları
        skor_row = QHBoxLayout()
        skor_row.setSpacing(12)
        for oyuncu, r in [(k, C['gold']), (b, C['violet_light'])]:
            f = QFrame()
            f.setStyleSheet(f"""
                QFrame {{
                    background: white;
                    border: 1px solid {C['border_s']};
                    border-radius: 16px;
                }}
            """)
            shadow(f, blur=14, dy=3)
            fl = QVBoxLayout(f)
            fl.setContentsMargins(20, 16, 20, 16)
            isim = QLabel(f"{'👤' if oyuncu == k else '🤖'}  {oyuncu.oyuncu_adi}")
            isim.setStyleSheet(f"font-size:12px; font-weight:700; color:{C['text_b']};")
            isim.setAlignment(Qt.AlignCenter)
            fl.addWidget(isim)
            puan = QLabel(str(oyuncu.skor))
            puan.setStyleSheet(f"font-size:38px; font-weight:900; color:{r};")
            puan.setAlignment(Qt.AlignCenter)
            fl.addWidget(puan)
            det = QLabel(f"✅ {oyuncu.toplam_galibiyet} galibiyet  |  ❌ {oyuncu.toplam_maglubiyet} mağlubiyet")
            det.setStyleSheet(f"font-size:9px; color:{C['text_xs']};")
            det.setAlignment(Qt.AlignCenter)
            fl.addWidget(det)
            skor_row.addWidget(f)
        lo.addLayout(skor_row)

        btns = QHBoxLayout(); btns.setSpacing(10)
        ist = QPushButton("📊 Tam Rapor")
        ist.setStyleSheet(btn_ghost(C['violet'], 18, 12))
        ist.clicked.connect(lambda: IstatistikDlg(oy.istatistik, self).exec_())

        yen = QPushButton("🔄 Yeni Oyun")
        yen.setStyleSheet(btn_primary(size=12, radius=20, h=40))
        yen.clicked.connect(lambda: (self.accept(), parent._baslangic() if hasattr(parent, '_baslangic') else None))

        cik = QPushButton("🚪 Çıkış")
        cik.setStyleSheet(btn_ghost(C['rose'], 18, 12))
        cik.clicked.connect(QApplication.quit)

        btns.addWidget(ist); btns.addStretch(); btns.addWidget(yen); btns.addWidget(cik)
        lo.addLayout(btns)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  ANA PENCERE
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class AnaPencere(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("✦ Akıllı Sporcu Kart Ligi Simülasyonu")
        self.setMinimumSize(1260, 800)
        self.setStyleSheet(GLOBAL_STYLE)
        self._merkeze_al()
        self._baslangic()

    def _merkeze_al(self):
        geo = QDesktopWidget().availableGeometry()
        self.move(geo.center() - self.rect().center())

    def _baslangic(self):
        e = BaslangicEkrani()
        e.baslat.connect(self._oyunu_baslat)
        self.setCentralWidget(e)

    def _oyunu_baslat(self, zorluk: str, dosya: str):
        try:
            sporcular = VeriOkuyucu.dosyadan_oku(dosya)
        except Exception as e:
            QMessageBox.critical(self, "Dosya Hatası", str(e)); return

        futb = [s for s in sporcular if s.brans() == "Futbol"]
        bask = [s for s in sporcular if s.brans() == "Basketbol"]
        voly = [s for s in sporcular if s.brans() == "Voleybol"]
        for g in [futb, bask, voly]: random.shuffle(g)

        k_kartlar = futb[:4] + bask[:4] + voly[:4]
        b_kartlar = futb[4:] + bask[4:] + voly[4:]

        strateji = KolayStrateji() if zorluk == "Kolay" else OrtaStrateji()
        kul = Kullanici(); kul.kart_listesi = k_kartlar
        bil = Bilgisayar(strateji); bil.kart_listesi = b_kartlar

        oy = OyunYonetici(kul, bil)
        oyun_ekrani = OyunEkrani(oy)
        oyun_ekrani._baslangic = self._baslangic   # Yeni oyun için referans
        self.setCentralWidget(oyun_ekrani)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  GİRİŞ NOKTASI
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    p = QPalette()
    p.setColor(QPalette.Window,      QColor(C['bg']))
    p.setColor(QPalette.WindowText,  QColor(C['text_b']))
    p.setColor(QPalette.Base,        QColor(C['bg_card']))
    p.setColor(QPalette.Text,        QColor(C['text_b']))
    p.setColor(QPalette.Button,      QColor(C['rose_pale']))
    p.setColor(QPalette.ButtonText,  QColor(C['text_h']))
    p.setColor(QPalette.Highlight,   QColor(C['violet_light']))
    app.setPalette(p)
    w = AnaPencere()
    w.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()