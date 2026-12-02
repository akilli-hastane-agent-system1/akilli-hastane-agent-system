# modul 5.3: centroid durulastirma ve triyaj siniflandirma

from modul5_1_uyelik_fonksiyonlari import (
    CIKIS_KUMELERI,
    EVREN_ARALIKLARI,
    uyelik_hesapla
)


# kesilmis cikis kumelerinin birlesimi uzerinden agirlik merkezi (centroid) hesaplar
def centroid_durulastir(cikis_kuvvetleri, ornek_adimi=0.5):
    alt, ust = EVREN_ARALIKLARI["aciliyet"]
    adim_sayisi = int(round((ust - alt) / ornek_adimi))

    pay = 0.0
    payda = 0.0
    egri_noktalari = []

    for i in range(adim_sayisi + 1):
        z = alt + i * ornek_adimi
        if z > ust:
            z = ust

        # her z noktasinda kesme (min) ve birlestirme (max)
        birlesik_uyelik = 0.0
        for terim, kesim_seviyesi in cikis_kuvvetleri.items():
            if kesim_seviyesi > 0.0:
                kesilmis = min(kesim_seviyesi, uyelik_hesapla(z, CIKIS_KUMELERI[terim]))
                if kesilmis > birlesik_uyelik:
                    birlesik_uyelik = kesilmis

        pay += z * birlesik_uyelik
        payda += birlesik_uyelik
        egri_noktalari.append((round(z, 2), round(birlesik_uyelik, 4)))

    if payda == 0.0:
        return 0.0, {
            "pay": 0.0,
            "payda": 0.0,
            "ornek_sayisi": len(egri_noktalari),
            "egri": egri_noktalari
        }

    aciliyet_skoru = round(pay / payda, 2)
    detay = {
        "pay": round(pay, 4),
        "payda": round(payda, 4),
        "ornek_sayisi": len(egri_noktalari),
        "egri": egri_noktalari
    }
    return aciliyet_skoru, detay


# 0-100 aciliyet skorunu triyaj renk kodu ve alarm bilgisine cevirir
def triyaj_siniflandir(aciliyet_skoru):
    if aciliyet_skoru >= 80.0:
        return {
            "seviye": "Kritik",
            "renk_kodu": "Kırmızı",
            "aciklama": "Anında müdahale / Resüsitasyon önceliği",
            "acil_alarm": True
        }
    if aciliyet_skoru >= 60.0:
        return {
            "seviye": "Yüksek",
            "renk_kodu": "Turuncu",
            "aciklama": "Çok acil müdahale / Hızlı doktor değerlendirmesi",
            "acil_alarm": True
        }
    if aciliyet_skoru >= 30.0:
        return {
            "seviye": "Orta",
            "renk_kodu": "Sarı",
            "aciklama": "Öncelikli gözlem ve muayene",
            "acil_alarm": False
        }
    return {
        "seviye": "Düşük",
        "renk_kodu": "Yeşil",
        "aciklama": "Standart poliklinik / Acil olmayan vaka",
        "acil_alarm": False
    }


# test
if __name__ == "__main__":
    print("=" * 65)
    print(" MODÜL 5.3 - CENTROID DURULAŞTIRMA TESTİ")
    print("=" * 65)
    ornekler = [
        ("Saf Düşük", {"Dusuk": 1.0, "Orta": 0.0, "Yuksek": 0.0, "Kritik": 0.0}),
        ("Saf Orta", {"Dusuk": 0.0, "Orta": 1.0, "Yuksek": 0.0, "Kritik": 0.0}),
        ("Karma Yüksek-Kritik", {"Dusuk": 0.0, "Orta": 0.0, "Yuksek": 0.25, "Kritik": 0.25}),
        ("Saf Kritik", {"Dusuk": 0.0, "Orta": 0.0, "Yuksek": 0.0, "Kritik": 1.0}),
    ]
    for ad, kuvvetler in ornekler:
        skor, detay = centroid_durulastir(kuvvetler)
        sinif = triyaj_siniflandir(skor)
        print(f"  {ad:<20} -> Skor: {skor:>6.2f} | {sinif['seviye']} ({sinif['renk_kodu']})")
