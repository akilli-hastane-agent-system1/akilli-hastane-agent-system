# -*- coding: utf-8 -*-

# ISE 315 - Yapay Zekaya Giris Donem Projesi
# Modul 3 (Ek): Hastaya Gore Slot Degerleri
#
# Sorun: SAAT_DEGERLERİ sabit oldugu icin hangi hasta gelirse gelsin oyun agaci
# ayniydi; secilen slot, puan ve budanan dugum sayisi hic degismiyordu.
#
# Cozum: Acil servisin (MAX) bir slottan elde ettigi fayda hastanin Modul 5
# bulanik aciliyet skoruna baglanir. Planli operasyonun (MIN) degerleri ayni kalir.
#
#   MAX degeri(slot) = aciliyet_katsayisi * zaman_agirligi(slot) - kaynak_maliyeti(slot)
#   aciliyet_katsayisi = aciliyet_skoru / 100   (0..1)
#
# - zaman_agirligi: slot ne kadar erkense hasta icin o kadar faydali
#   (A = hemen, D = en gec).
# - kaynak_maliyeti: erken slotlar kit kaynaktir; acil olmayan bir hastanin
#   erken slotu doldurmasinin bir bedeli vardir.
#
# Boylece kritik hastada erken slot (A) cok degerli olur; dusuk aciliyetli
# hastada erken slotun faydasi maliyetini karsilamaz ve gec slot secilir.
# Derinlik 2'de: Dusuk -> D, Orta -> C, Yuksek -> B, Kritik -> A
# (agirlik ve maliyetler bu siralamayi verecek sekilde secildi).

from modul3_minimax_algoritmasi import SAAT_DEGERLERİ


SLOT_BILGISI = {
    "A": {"zaman": "0-1 saat", "zaman_agirligi": 14, "kaynak_maliyeti": 7},
    "B": {"zaman": "1-3 saat", "zaman_agirligi": 10, "kaynak_maliyeti": 2},
    "C": {"zaman": "3-6 saat", "zaman_agirligi": 8, "kaynak_maliyeti": 1},
    "D": {"zaman": "6+ saat", "zaman_agirligi": 2, "kaynak_maliyeti": 0},
}


def hastaya_gore_slot_degerleri(aciliyet_skoru):

    if aciliyet_skoru is None:
        return dict(SAAT_DEGERLERİ)

    if not 0 <= aciliyet_skoru <= 100:
        raise ValueError("Aciliyet skoru 0-100 arasinda olmalidir.")

    katsayi = aciliyet_skoru / 100
    degerler = {}

    for slot, bilgi in SLOT_BILGISI.items():
        max_degeri = katsayi * bilgi["zaman_agirligi"] - bilgi["kaynak_maliyeti"]
        min_degeri = SAAT_DEGERLERİ[slot][1]   # planli operasyon tarafi sabit
        degerler[slot] = (round(max_degeri, 2), min_degeri)

    return degerler


# TEST ALANI

if __name__ == "__main__":
    from modul3_minimax_algoritmasi import OyunDurumu, minimax
    from modul3_alfa_beta import alfa_beta

    for skor in [15, 45, 65, 90]:
        degerler = hastaya_gore_slot_degerleri(skor)
        print(f"\nAciliyet {skor}: {degerler}")
        for derinlik in [2, 3, 4]:
            durum = OyunDurumu(tuple(degerler), degerler=degerler)
            mm = minimax(durum, derinlik)
            ab = alfa_beta(durum, derinlik)
            print(f"  D={derinlik}: slot={ab[0]} puan={round(ab[1], 2)} "
                  f"minimax={mm[2]} alfa-beta={ab[2]} budanan={mm[2] - ab[2]}")
