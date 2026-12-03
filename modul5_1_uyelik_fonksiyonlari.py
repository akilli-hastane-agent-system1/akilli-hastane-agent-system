# modul 5.1: uyelik fonksiyonlari ve bulaniklastirma

from math import isfinite


# ucgen uyelik fonksiyonu: a <= b <= c icin [0, 1] arasi deger doner
def ucgen_uyelik(x, a, b, c):
    if x < a or x > c:
        return 0.0
    if x == b:
        return 1.0
    if a < x < b:
        return (x - a) / (b - a)
    if b < x < c:
        return (c - x) / (c - b)
    return 0.0


# yamuk uyelik fonksiyonu: sol omuz (a==b) ve sag omuz (c==d) destekli
def yamuk_uyelik(x, a, b, c, d):
    if x < a or x > d:
        return 0.0
    if b <= x <= c:
        return 1.0
    if a < x < b:
        return (x - a) / (b - a)
    if c < x < d:
        return (d - x) / (d - c)
    return 0.0


# kume tanimina gore ucgen veya yamuk uyelik hesaplar
def uyelik_hesapla(x, kume_tanimi):
    tip = kume_tanimi["tip"]
    p = kume_tanimi["parametreler"]

    if tip == "ucgen":
        return ucgen_uyelik(x, p[0], p[1], p[2])
    if tip == "yamuk":
        return yamuk_uyelik(x, p[0], p[1], p[2], p[3])

    raise ValueError(f"Desteklenmeyen üyelik fonksiyonu tipi: {tip}")


# olcumu evren sinirlari icinde tutar
def sinirla(deger, alt, ust):
    if deger < alt:
        return alt
    if deger > ust:
        return ust
    return deger


# degiskenlerin tanimli evren araliklari
EVREN_ARALIKLARI = {
    "ates": (34.0, 42.0),         # vucut sicakligi (C)
    "nabiz": (30.0, 180.0),       # nabiz (atim/dk)
    "agri_seviyesi": (0.0, 10.0), # agri olcegi (0-10)
    "aciliyet": (0.0, 100.0)      # cikis aciliyet skoru (0-100)
}

GIRIS_KUMELERI = {
    "ates": {
        "Dusuk": {"tip": "yamuk", "parametreler": (34.0, 34.0, 35.0, 36.0)},
        "Normal": {"tip": "yamuk", "parametreler": (35.5, 36.2, 37.0, 37.6)},
        "Hafif_Ates": {"tip": "ucgen", "parametreler": (37.2, 38.0, 38.8)},
        "Yuksek_Ates": {"tip": "yamuk", "parametreler": (38.3, 39.2, 42.0, 42.0)}
    },
    "nabiz": {
        "Dusuk": {"tip": "yamuk", "parametreler": (30.0, 30.0, 50.0, 62.0)},
        "Normal": {"tip": "yamuk", "parametreler": (55.0, 65.0, 90.0, 105.0)},
        "Tasikardi": {"tip": "yamuk", "parametreler": (95.0, 115.0, 180.0, 180.0)}
    },
    "agri_seviyesi": {
        "Hafif": {"tip": "yamuk", "parametreler": (0.0, 0.0, 2.0, 4.0)},
        "Orta": {"tip": "ucgen", "parametreler": (3.0, 5.0, 7.0)},
        "Siddetli": {"tip": "yamuk", "parametreler": (6.0, 8.0, 10.0, 10.0)}
    }
}

CIKIS_KUMELERI = {
    "Dusuk": {"tip": "yamuk", "parametreler": (0.0, 0.0, 15.0, 35.0)},
    "Orta": {"tip": "ucgen", "parametreler": (25.0, 45.0, 65.0)},
    "Yuksek": {"tip": "ucgen", "parametreler": (55.0, 72.0, 88.0)},
    "Kritik": {"tip": "yamuk", "parametreler": (78.0, 90.0, 100.0, 100.0)}
}


# sensor girislerinin sayisal ve gecerli olup olmadigini kontrol eder
def girisleri_dogrula(ates, nabiz, agri_seviyesi):
    alanlar = {
        "ates": ates,
        "nabiz": nabiz,
        "agri_seviyesi": agri_seviyesi
    }
    hatalar = []

    for ad, deger in alanlar.items():
        if deger is None or type(deger) not in (int, float):
            hatalar.append(f"{ad} sayısal bir değer olmalıdır.")
        elif isinstance(deger, float) and not isfinite(deger):
            hatalar.append(f"{ad} sonlu bir sayı olmalıdır.")
        elif deger < 0:
            hatalar.append(f"{ad} negatif olamaz.")

    if type(agri_seviyesi) in (int, float) and agri_seviyesi > 10:
        hatalar.append("agri_seviyesi 0 ile 10 arasında olmalıdır.")

    if hatalar:
        raise ValueError(" | ".join(hatalar))


# kesin giris degerlerini [0, 1] uyelik derecelerine cevirir
def bulaniklastir(ates, nabiz, agri_seviyesi):
    girisleri_dogrula(ates, nabiz, agri_seviyesi)

    sinirli_girisler = {
        "ates": sinirla(float(ates), *EVREN_ARALIKLARI["ates"]),
        "nabiz": sinirla(float(nabiz), *EVREN_ARALIKLARI["nabiz"]),
        "agri_seviyesi": sinirla(float(agri_seviyesi), *EVREN_ARALIKLARI["agri_seviyesi"])
    }

    uyelikler = {}
    for degisken, deger in sinirli_girisler.items():
        uyelikler[degisken] = {}
        for terim, tanim in GIRIS_KUMELERI[degisken].items():
            uyelikler[degisken][terim] = round(uyelik_hesapla(deger, tanim), 4)

    return uyelikler, sinirli_girisler


# test
if __name__ == "__main__":
    print("=" * 65)
    print(" MODÜL 5.1 - BULANIKLAŞTIRMA (FUZZIFICATION) TESTİ")
    print("=" * 65)
    uyelikler, sinirli = bulaniklastir(ates=37.5, nabiz=100, agri_seviyesi=3.5)
    print(f"Girişler (sınırlı): {sinirli}\n")
    for degisken, degerler in uyelikler.items():
        print(f"  {degisken:<15}: {degerler}")
