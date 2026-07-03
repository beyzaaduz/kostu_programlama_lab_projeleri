# -*- coding: utf-8 -*-
from neo4j import GraphDatabase
import json
import os


class FilmVeriTabani:
    def __init__(self, uri, kullanici, sifre):
        try:
            self.surucu = GraphDatabase.driver(uri, auth=(kullanici, sifre))
            self.surucu.verify_connectivity()
            print("✓ Neo4j bağlantısı başarılı!")
        except Exception as hata:
            print(f"✗ Neo4j'ye bağlanılamadı: {hata}")
            self.surucu = None
        self.secili_film = None

    def kapat(self):
        if self.surucu:
            self.surucu.close()

    def film_ara(self, arama_metni):
        if not self.surucu or not arama_metni.strip():
            return []

        sorgu = """
        MATCH (f:Movie)
        WHERE toLower(f.title) CONTAINS toLower($arama)
        RETURN f.title AS baslik, f.released AS yil
        ORDER BY f.released DESC
        """

        try:
            with self.surucu.session() as oturum:
                sonuc = oturum.run(sorgu, arama=arama_metni)
                return [{'baslik': k['baslik'], 'yil': k['yil']} for k in sonuc]
        except Exception as hata:
            print(f"✗ Arama hatası: {hata}")
            return []

    def film_detay_getir(self, film_adi):
        if not self.surucu:
            return None

        sorgu = """
        MATCH (f:Movie {title: $film_adi})
        OPTIONAL MATCH (yonetmen:Person)-[:DIRECTED]->(f)
        OPTIONAL MATCH (oyuncu:Person)-[:ACTED_IN]->(f)
        RETURN f.title AS baslik, f.released AS yil, f.tagline AS slogan,
               collect(DISTINCT yonetmen.name) AS yonetmenler,
               collect(DISTINCT oyuncu.name) AS oyuncular
        """

        try:
            with self.surucu.session() as oturum:
                kayit = oturum.run(sorgu, film_adi=film_adi).single()
                if not kayit:
                    return None

                return {
                    'baslik': kayit['baslik'],
                    'yil': kayit['yil'],
                    'slogan': kayit['slogan'],
                    'yonetmenler': [y for y in kayit['yonetmenler'] if y],
                    'oyuncular': [o for o in kayit['oyuncular'] if o]
                }
        except Exception as hata:
            print(f"✗ Detay hatası: {hata}")
            return None

    def graf_json_olustur(self, film_adi):
        if not self.surucu:
            return False

        sorgu = """
        MATCH (f:Movie {title: $film_adi})
        OPTIONAL MATCH (p:Person)-[r]->(f)
        RETURN f, collect({kisi: p, iliski: type(r)}) AS iliskiler
        """

        try:
            with self.surucu.session() as oturum:
                kayit = oturum.run(sorgu, film_adi=film_adi).single()
                if not kayit:
                    print("✗ Film bulunamadı!")
                    return False

                film = kayit['f']
                dugumler = [{
                    'id': film['title'],
                    'etiket': film['title'],
                    'tip': 'Film',
                    'yil': film.get('released', 'Bilinmiyor')
                }]

                baglantilar = []
                kisi_indeksi = set()

                for iliski in kayit['iliskiler']:
                    if not iliski['kisi']:
                        continue

                    kisi_adi = iliski['kisi']['name']

                    if kisi_adi not in kisi_indeksi:
                        dugumler.append({
                            'id': kisi_adi,
                            'etiket': kisi_adi,
                            'tip': 'Kişi'
                        })
                        kisi_indeksi.add(kisi_adi)

                    baglantilar.append({
                        'kaynak': kisi_adi,
                        'hedef': film['title'],
                        'iliski': iliski['iliski']
                    })

                os.makedirs('exports', exist_ok=True)
                dosya_yolu = 'exports/graph.json'

                with open(dosya_yolu, 'w', encoding='utf-8') as dosya:
                    json.dump({'dugumler': dugumler, 'baglantilar': baglantilar},
                              dosya, ensure_ascii=False, indent=2)

                print(f"✓ Graf JSON dosyası oluşturuldu: {dosya_yolu}")
                return True

        except Exception as hata:
            print(f"✗ Graf hatası: {hata}")
            return False


def menu_goster():
    print("\n" + "=" * 50)
    print("          FİLM VERİTABANI UYGULAMASI")
    print("=" * 50)
    print("1. Film Ara\n2. Film Detayı Göster\n3. Seçili Film için graph.json Oluştur\n4. Çıkış")
    print("=" * 50)


def film_ara_menu(vt):
    print("\n--- FİLM ARAMA ---")
    arama_metni = input("Aranacak film adı: ").strip()
    filmler = vt.film_ara(arama_metni)

    if not filmler:
        print("\n✗ Sonuç bulunamadı.")
        return None

    print(f"\n{len(filmler)} film bulundu:\n" + "-" * 50)
    for i, film in enumerate(filmler, 1):
        yil = film['yil'] if film['yil'] else 'Bilinmiyor'
        print(f"{i}) {film['baslik']} ({yil})")

    return filmler


def film_detay_menu(vt, filmler):
    if not filmler:
        print("\n✗ Önce film araması yapmalısınız!")
        return

    print("\n--- FİLM DETAYI ---")

    while True:
        try:
            secim = input(f"Film numarası seçin (1-{len(filmler)}): ").strip()
            if not secim:
                print("✗ Boş giriş yapılamaz!")
                continue

            secim = int(secim)
            if 1 <= secim <= len(filmler):
                break
            print(f"✗ Lütfen 1 ile {len(filmler)} arasında bir sayı girin!")
        except ValueError:
            print("✗ Lütfen geçerli bir sayı girin!")

    secili_film = filmler[secim - 1]
    vt.secili_film = secili_film['baslik']
    detay = vt.film_detay_getir(secili_film['baslik'])

    if not detay:
        print("\n✗ Film detayları alınamadı!")
        return

    print("\n" + "=" * 50)
    print(f"Film: {detay['baslik']}")
    print(f"Yıl: {detay['yil'] if detay['yil'] else 'Bilinmiyor'}")
    if detay['slogan']:
        print(f"Slogan: {detay['slogan']}")

    print(f"\nYönetmen(ler):")
    print("  " + "\n  ".join(f"• {y}" for y in detay['yonetmenler']) if detay['yonetmenler'] else "  (Bilgi yok)")

    print(f"\nOyuncular:")
    if detay['oyuncular']:
        gosterilecek = detay['oyuncular'][:max(5, len(detay['oyuncular']))]
        print("  " + "\n  ".join(f"• {o}" for o in gosterilecek))
        if len(detay['oyuncular']) > 5:
            print(f"  ... ve {len(detay['oyuncular']) - 5} oyuncu daha")
    else:
        print("  (Bilgi yok)")
    print("=" * 50)


def graf_olustur_menu(vt):
    if not vt.secili_film:
        print("\n✗ Önce bir film seçmelisiniz!\n  (Film Ara > Film Detayı Göster menüsünden film seçin)")
        return

    print(f"\n--- GRAF OLUŞTURMA ---\nSeçili film: {vt.secili_film}")

    if input("Graph.json dosyası oluşturulsun mu? (E/H): ").strip().upper() == 'E':
        vt.graf_json_olustur(vt.secili_film)
    else:
        print("İşlem iptal edildi.")


def main():
    print("FİLM VERİTABANI UYGULAMASINA HOŞGELDİNİZ\n" + "=" * 50)

    uri = input("\nURI (varsayılan: bolt://localhost:7687): ").strip() or "bolt://localhost:7687"
    kullanici = input("Kullanıcı adı (varsayılan: neo4j): ").strip() or "neo4j"
    sifre = input("Şifre: ").strip()

    if not sifre:
        print("✗ Şifre boş olamaz!")
        return

    vt = FilmVeriTabani(uri, kullanici, sifre)
    if not vt.surucu:
        print("\n✗ Veritabanı bağlantısı kurulamadı. Program sonlandırılıyor.")
        return

    filmler = None

    while True:
        menu_goster()
        secim = input("\nSeçiminiz (1-4): ").strip()

        if secim == '1':
            filmler = film_ara_menu(vt)
        elif secim == '2':
            film_detay_menu(vt, filmler)
        elif secim == '3':
            graf_olustur_menu(vt)
        elif secim == '4':
            print("\nProgram sonlandırılıyor...")
            vt.kapat()
            print("Güle güle!")
            break
        else:
            print("\n✗ Geçersiz seçim! Lütfen 1-4 arası bir sayı girin.")

        input("\nDevam etmek için Enter'a basın...")


if __name__ == "__main__":
    main()
