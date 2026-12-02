# modul 5.2: bulanik kural tabani ve mamdani min-max cikarim

from modul5_1_uyelik_fonksiyonlari import CIKIS_KUMELERI, bulaniklastir


# 4 x 3 x 3 = 36 kural: (ates, nabiz, agri) -> aciliyet
_KURAL_MATRISI = [
    # ates: normal
    ("Normal", "Normal", "Hafif", "Dusuk"),
    ("Normal", "Normal", "Orta", "Orta"),
    ("Normal", "Normal", "Siddetli", "Yuksek"),
    ("Normal", "Dusuk", "Hafif", "Orta"),
    ("Normal", "Dusuk", "Orta", "Yuksek"),
    ("Normal", "Dusuk", "Siddetli", "Kritik"),
    ("Normal", "Tasikardi", "Hafif", "Orta"),
    ("Normal", "Tasikardi", "Orta", "Yuksek"),
    ("Normal", "Tasikardi", "Siddetli", "Kritik"),

    # ates: hafif ates
    ("Hafif_Ates", "Normal", "Hafif", "Orta"),
    ("Hafif_Ates", "Normal", "Orta", "Orta"),
    ("Hafif_Ates", "Normal", "Siddetli", "Yuksek"),
    ("Hafif_Ates", "Dusuk", "Hafif", "Yuksek"),
    ("Hafif_Ates", "Dusuk", "Orta", "Yuksek"),
    ("Hafif_Ates", "Dusuk", "Siddetli", "Kritik"),
    ("Hafif_Ates", "Tasikardi", "Hafif", "Yuksek"),
    ("Hafif_Ates", "Tasikardi", "Orta", "Yuksek"),
    ("Hafif_Ates", "Tasikardi", "Siddetli", "Kritik"),

    # ates: yuksek ates
    ("Yuksek_Ates", "Normal", "Hafif", "Yuksek"),
    ("Yuksek_Ates", "Normal", "Orta", "Yuksek"),
    ("Yuksek_Ates", "Normal", "Siddetli", "Kritik"),
    ("Yuksek_Ates", "Dusuk", "Hafif", "Kritik"),
    ("Yuksek_Ates", "Dusuk", "Orta", "Kritik"),
    ("Yuksek_Ates", "Dusuk", "Siddetli", "Kritik"),
    ("Yuksek_Ates", "Tasikardi", "Hafif", "Yuksek"),
    ("Yuksek_Ates", "Tasikardi", "Orta", "Kritik"),
    ("Yuksek_Ates", "Tasikardi", "Siddetli", "Kritik"),

    # ates: dusuk (hipotermi riski)
    ("Dusuk", "Normal", "Hafif", "Yuksek"),
    ("Dusuk", "Normal", "Orta", "Yuksek"),
    ("Dusuk", "Normal", "Siddetli", "Kritik"),
    ("Dusuk", "Dusuk", "Hafif", "Kritik"),
    ("Dusuk", "Dusuk", "Orta", "Kritik"),
    ("Dusuk", "Dusuk", "Siddetli", "Kritik"),
    ("Dusuk", "Tasikardi", "Hafif", "Kritik"),
    ("Dusuk", "Tasikardi", "Orta", "Kritik"),
    ("Dusuk", "Tasikardi", "Siddetli", "Kritik"),
]

BULANIK_KURALLAR = [
    {
        "kural_id": f"BK{indeks:02d}",
        "kosullar": {
            "ates": ates_t,
            "nabiz": nabiz_t,
            "agri_seviyesi": agri_t
        },
        "sonuc": sonuc_t
    }
    for indeks, (ates_t, nabiz_t, agri_t, sonuc_t) in enumerate(_KURAL_MATRISI, start=1)
]


# mamdani min-max cikarim: kosullar min ile, ayni cikis kumesi max ile birlesir
def mamdani_cikarim(uyelikler, kurallar=None):
    if kurallar is None:
        kurallar = BULANIK_KURALLAR

    cikis_kuvvetleri = {terim: 0.0 for terim in CIKIS_KUMELERI}
    tetiklenen_kurallar = []

    for kural in kurallar:
        kosullar = kural["kosullar"]
        mu_ates = uyelikler["ates"][kosullar["ates"]]
        mu_nabiz = uyelikler["nabiz"][kosullar["nabiz"]]
        mu_agri = uyelikler["agri_seviyesi"][kosullar["agri_seviyesi"]]

        # and (min) ile kuralin atesleme derecesi
        atesleme_derecesi = min(mu_ates, mu_nabiz, mu_agri)

        if atesleme_derecesi > 0.0:
            sonuc_terimi = kural["sonuc"]
            # ayni cikis kumesine gelen kurallardan en buyugu (max) alinir
            if atesleme_derecesi > cikis_kuvvetleri[sonuc_terimi]:
                cikis_kuvvetleri[sonuc_terimi] = atesleme_derecesi

            tetiklenen_kurallar.append({
                "kural_id": kural["kural_id"],
                "kosullar": dict(kosullar),
                "sonuc": sonuc_terimi,
                "atesleme_derecesi": round(atesleme_derecesi, 4)
            })

    tetiklenen_kurallar.sort(key=lambda k: (-k["atesleme_derecesi"], k["kural_id"]))
    return cikis_kuvvetleri, tetiklenen_kurallar


# test
if __name__ == "__main__":
    print("=" * 65)
    print(" MODÜL 5.2 - MAMDANİ KURAL TABANI VE ÇIKARIM TESTİ")
    print("=" * 65)
    print(f"Toplam Kural Sayısı: {len(BULANIK_KURALLAR)}")

    uyelikler, _ = bulaniklastir(ates=38.6, nabiz=110, agri_seviyesi=6.5)
    cikis_kuvvetleri, tetiklenenler = mamdani_cikarim(uyelikler)

    print(f"\nTetiklenen Kurallar ({len(tetiklenenler)} adet):")
    for k in tetiklenenler:
        print(f"  {k['kural_id']}: {k['kosullar']} -> {k['sonuc']} (alpha={k['atesleme_derecesi']})")
    print(f"\nBirleştirilmiş Çıkış Kuvvetleri (MAX): {cikis_kuvvetleri}")
