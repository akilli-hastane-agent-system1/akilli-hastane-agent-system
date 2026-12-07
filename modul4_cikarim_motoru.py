# ISE 315 - Yapay Zekaya Giris Donem Projesi
# Akilli Hastane ve Otonom Acil Mudahale Sistemi
# Modul 4: Cikarim Motoru ve Aciklama Modulu
# Rol 8: Cikarim Motoru & Aciklama Modulu Sorumlusu

from modul1_ajan_peas import HastaVakasi
from modul4_bilgi_tabani import (
    bilgi_tabani_olustur,
    cakisma_coz,
    mantiksal_ve,
    semptom_var
)


# 1. KURAL KOSULLARININ KONTROLU

# Bir kuralin IF kismini degerlendirir.
# Sonuc: True (saglaniyor), False (saglanmiyor), None (bilgi eksik)
def kural_saglaniyor_mu(kural, bilinenler, olgular):

    degerler = []

    # Onerme kosullari; .get() cikarilmamis ara sonuclar icin None doner
    for kosul in kural["kosullar"]:
        degerler.append(bilinenler.get(kosul))

    # Semptom kosullari
    for semptom in kural["semptomlar"]:
        degerler.append(semptom_var(olgular, semptom))

    # Tum kosullar AND ile baglidir
    return mantiksal_ve(degerler)


# 2. ILERI ZINCIRLEME (FORWARD CHAINING - DATA DRIVEN)

# Yeni sonuc cikmayana kadar her tur: tani -> secim -> uygulama
def ileri_zincirleme(bilgi_tabani):

    olgular = bilgi_tabani["olgular"]
    kurallar = bilgi_tabani["kurallar"]

    # Calisma bellegi (kopya: orijinal onermeler degismez)
    bilinenler = dict(bilgi_tabani["onermeler"])

    tetiklenen_kurallar = []
    tetiklenen_idler = set()
    iz = []
    tur = 0

    while True:
        tur += 1

        # TANI: kosulu kesin saglanan, daha once tetiklenmemis kurallar
        cakisma_kumesi = [
            k for k in kurallar
            if k["kural_id"] not in tetiklenen_idler
            and kural_saglaniyor_mu(k, bilinenler, olgular) is True
        ]

        if not cakisma_kumesi:
            break

        # SECIM: cakisma cozumu
        secilen = cakisma_coz(cakisma_kumesi)

        # UYGULAMA: Modus Ponens (P dogru ve P -> Q ise Q dogrudur)
        bilinenler[secilen["sonuc_olgusu"]] = True

        tetiklenen_kurallar.append(secilen)
        tetiklenen_idler.add(secilen["kural_id"])
        iz.append({
            "tur": tur,
            "cakisma_kumesi": cakisma_kumesi,
            "secilen_kural": secilen["kural_id"],
            "eklenen_olgu": secilen["sonuc_olgusu"]
        })

    return {
        "olgular": olgular,
        "tetiklenen_kurallar": tetiklenen_kurallar,
        "iz": iz
    }


# 3. SECIM GEREKCESI

# cakisma_coz sirasi: oncelik -> ozgulluk (kosul sayisi) -> kural_id
# Secilen kuralin hangi asamada kazandigini yazar.
def secim_gerekcesi(secilen, adaylar):

    def ozgulluk(k):
        return len(k["kosullar"]) + len(k["semptomlar"])

    esitler = [k for k in adaylar if k["oncelik"] == secilen["oncelik"]]
    if len(esitler) == 1:
        return f"en yuksek oncelik ({secilen['oncelik']})"

    esit_ozgul = [k for k in esitler if ozgulluk(k) == ozgulluk(secilen)]
    if len(esit_ozgul) == 1:
        return f"esit oncelikte en ozgul kural ({ozgulluk(secilen)} kosul)"

    return "esit oncelik ve ozgullukte kural_id sirasi"


# 4. DESTEK ZINCIRI

# Nihai kuraldan geriye gider: kosullari ureten kurallari toplar.
# Boylece sadece karara katki saglayan kurallar aciklanir.
def destek_zinciri(nihai_kural, tetiklenen_kurallar):

    ureten = {k["sonuc_olgusu"]: k for k in tetiklenen_kurallar}
    gerekli = set()

    def geri_git(kural):
        gerekli.add(kural["kural_id"])
        for kosul in kural["kosullar"]:
            if kosul in ureten:
                geri_git(ureten[kosul])

    geri_git(nihai_kural)
    return gerekli


# 5. ACIKLAMA MEKANIZMASI (EXPLANATION FACILITY)

# Onerme -> hastanin olcum alani (degeri gostermek icin)
KAYNAK = {
    "yuksek_ates": "ates", "dusuk_ates": "ates",
    "yuksek_nabiz": "nabiz", "dusuk_nabiz": "nabiz",
    "ileri_yas": "yas", "siddetli_agri": "agri_seviyesi",
    "dusuk_tansiyon": "sistolik_tansiyon",
    "yuksek_tansiyon": "sistolik_tansiyon",  # DEGISIKLIK: sona virgul eklendi, alttaki satirlar yeni
    "kritik_nabiz": "nabiz",
    "cok_yuksek_tansiyon": "sistolik_tansiyon",
    "bulanik_kritik": "fuzzy_aciliyet_skoru",
    "bulanik_yuksek": "fuzzy_aciliyet_skoru"
}


# Adim adim "Neden-Sonuc" aciklamasi; sadece gosterilecek_idler yazilir
def aciklama_uret(cikarim_sonucu, gosterilecek_idler):

    olgular = cikarim_sonucu["olgular"]
    satirlar = []

    # iz ve tetiklenen kurallar ayni sirada oldugu icin zip ile eslesir
    for adim, kural in zip(cikarim_sonucu["iz"],
                           cikarim_sonucu["tetiklenen_kurallar"]):

        if kural["kural_id"] not in gosterilecek_idler:
            continue

        # Olcumden gelen kosulun yanina hastanin degerini yaz
        kosullar = [
            f"{k} ({KAYNAK[k]} = {olgular[KAYNAK[k]]})" if k in KAYNAK else k
            for k in kural["kosullar"]
        ]
        kosullar += ["semptom: " + s for s in kural["semptomlar"]]

        satirlar.append(f"Tur {adim['tur']}: {kural['kural_id']} - {kural['kural_adi']}")
        satirlar.append("   EGER   : " + " VE ".join(kosullar))
        satirlar.append("   O HALDE: " + kural["sonuc"])

        if len(adim["cakisma_kumesi"]) > 1:
            idler = ", ".join(k["kural_id"] for k in adim["cakisma_kumesi"])
            satirlar.append(f"   Cakisma: {idler} -> "
                            + secim_gerekcesi(kural, adim["cakisma_kumesi"]))

    return satirlar



# 6. NIHAI KARAR YOKSA BULGU OZETI

RISK_YOK = "Kural tabaninda risk bulgusu tespit edilmedi"

# Dogru olan onermeleri ve tetiklenen ara kurallari tek cumlede toplar.
# Hicbiri yoksa gercekten "risk bulgusu yok" denir.
def bulgu_ozeti(onermeler, tetiklenenler):

    bulgular = [ad for ad, deger in onermeler.items() if deger is True]
    ara = [f"{k['kural_id']} ({k['sonuc']})" for k in tetiklenenler]

    if not bulgular and not ara:
        return RISK_YOK

    ozet = "Nihai karar kurali tetiklenmedi"
    if bulgular:
        ozet += "; tespit edilen bulgular: " + ", ".join(bulgular)
    if ara:
        ozet += "; ara cikarim: " + ", ".join(ara)
    return ozet

# 7. ANA FONKSIYON: CIKARIM VE NIHAI KARAR

def cikarim_yap(hasta):

    bilgi_tabani = bilgi_tabani_olustur(hasta)
    sonuc = ileri_zincirleme(bilgi_tabani)
    tetiklenenler = sonuc["tetiklenen_kurallar"]

    # Sadece nihai kurallar arasindan en oncelikli olan
    nihai = cakisma_coz(tetiklenenler, sadece_nihai=True)

    # Hicbir nihai kural yoksa standart muayene
    if nihai is None:
        on_tani = bulgu_ozeti(bilgi_tabani["onermeler"], tetiklenenler)
        karar = {"kural_id": None, "on_tani": on_tani,
                 "hedef_birim": "Muayene_Kat_1", "oncelik": 0}
        # Ara kurallar tetiklendiyse onlarin gerekcesini de yaz
        aciklama = aciklama_uret(sonuc, {k["kural_id"] for k in tetiklenenler})
    else:
        karar = {"kural_id": nihai["kural_id"], "on_tani": nihai["sonuc"],
                 "hedef_birim": nihai["hedef_birim"], "oncelik": nihai["oncelik"]}
        aciklama = aciklama_uret(sonuc, destek_zinciri(nihai, tetiklenenler))

    aciklama.append(f"NIHAI KARAR: {karar['on_tani']} -> {karar['hedef_birim']}")

    if nihai is None and karar["on_tani"] != RISK_YOK:
        aciklama.append("   Sebep: bulgular hicbir nihai kuralin tum kosullarini "
                        "birlikte saglamiyor -> standart muayene")

    if nihai is not None:
        nihai_adaylar = [k for k in tetiklenenler if k["sonuc_tipi"] == "nihai"]
        aciklama.append(f"   Sebep: {karar['kural_id']}, nihai sonuclar arasinda "
                        + secim_gerekcesi(nihai, nihai_adaylar))

    # Modul 1'deki ortak alani doldur
    hasta.on_tani_ve_hedef_birim = karar

    return {"karar": karar, "aciklama": aciklama, "cikarim": sonuc}


# TEST ALANI

if __name__ == "__main__":

    h1 = HastaVakasi("H001", "Test 1", 70, 39, 110, 5,
                     ["oksuruk", "halsizlik"], "Acil_Giris")
    h2 = HastaVakasi("H002", "Test 2", 55, 36.8, 120, 8,
                     ["gogus_agrisi", "nefes_darligi"], "Acil_Giris")
    h3 = HastaVakasi("H003", "Test 3", 30, 36.6, 75, 2,
                     ["bas_agrisi"], "Acil_Giris")
    h4 = HastaVakasi("H004", "Test 4", 60, 38.5, 115, 4,
                     ["halsizlik"], "Acil_Giris")
    h4.sistolik_tansiyon = 85
    h4.tahlil_sonuclari = {"wbc": 15000, "crp": 40, "hemoglobin": 10}

    # Esit oncelik testi: K02 ve K03 ikisi de 100
    h5 = HastaVakasi("H005", "Test 5", 50, 37, 120, 6,
                     ["gogus_agrisi", "nefes_darligi"], "Acil_Giris")
    h5.sistolik_tansiyon = 80

    for hasta in [h1, h2, h3, h4, h5]:
        print(f"\n--- {hasta.hasta_id}: karar neden verildi? ---")
        for satir in cikarim_yap(hasta)["aciklama"]:
            print(satir)
