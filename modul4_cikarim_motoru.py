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

    # Kuralin her kosulu icin cevaplar burada toplanir
    degerler = []

    # Onerme kosullari (yuksek_ates, ileri_yas, ara sonuclar ...)
    # .get(): henuz cikarilmamis ara sonuclar icin None doner
    for kosul in kural["kosullar"]:
        degerler.append(bilinenler.get(kosul))

    # Semptom kosullari (oksuruk, gogus_agrisi ...)
    for semptom in kural["semptomlar"]:
        degerler.append(semptom_var(olgular, semptom))

    # Tum kosullar AND ile baglidir
    return mantiksal_ve(degerler)



# 2. ILERI ZINCIRLEME (FORWARD CHAINING - DATA DRIVEN)

# Hastanin verilerinden baslar, yeni sonuc cikmayana kadar
# kurallari uygular. Her tur: tani -> secim -> uygulama
def ileri_zincirleme(bilgi_tabani):

    olgular = bilgi_tabani["olgular"]
    kurallar = bilgi_tabani["kurallar"]

    # Calisma bellegi: baslangicta sadece hastanin onermeleri vardir
    # dict() ile kopya aliriz, orijinal onermeler degismez
    bilinenler = dict(bilgi_tabani["onermeler"])

    tetiklenen_kurallar = []
    tetiklenen_idler = set()
    iz = []
    tur = 0

    while True:
        tur += 1

        # TANI: kosulu saglanan ve daha once tetiklenmemis kurallar
        cakisma_kumesi = []

        for kural in kurallar:
            # Daha once ateslenen kurali atla
            if kural["kural_id"] in tetiklenen_idler:
                continue
            
            # Sadece kesin dogru olanlar alinir (None alinmaz)
            if kural_saglaniyor_mu(kural, bilinenler, olgular) is True:
                cakisma_kumesi.append(kural)

        # Yeni kural tetiklenmiyorsa cikarim biter
        if not cakisma_kumesi:
            break

        # SECIM: cakisma cozumu ile en oncelikli kural
        secilen = cakisma_coz(cakisma_kumesi)

        # UYGULAMA: Modus Ponens
        # P dogru ve (P -> Q) kurali var ise Q dogrudur
        bilinenler[secilen["sonuc_olgusu"]] = True

        # Ateslenen kurali kaydet
        tetiklenen_kurallar.append(secilen)
        tetiklenen_idler.add(secilen["kural_id"])

        iz.append({
            "tur": tur,
            "cakisma_kumesi": [k["kural_id"] for k in cakisma_kumesi],
            "secilen_kural": secilen["kural_id"],
            "eklenen_olgu": secilen["sonuc_olgusu"]
        })

    return {
        "bilinenler": bilinenler,
        "tetiklenen_kurallar": tetiklenen_kurallar,
        "iz": iz
    }
    
    

# TEST ALANI

if __name__ == "__main__":

    print("=" * 60)
    print("ILERI ZINCIRLEME TESTI")
    print("=" * 60)

    # Test 1: K01 -> K11 -> K12 zinciri (ileri yasli, enfeksiyon)
    hasta1 = HastaVakasi(
        hasta_id="H001",
        ad_soyad="Test Hasta 1",
        yas=70,
        ates=39,
        nabiz=110,
        agri_seviyesi=5,
        semptomlar=["oksuruk", "halsizlik"],
        baslangic_konumu="Acil_Giris"
    )

    # Test 2: K13 -> K02 zinciri (kardiyak)
    hasta2 = HastaVakasi(
        hasta_id="H002",
        ad_soyad="Test Hasta 2",
        yas=55,
        ates=36.8,
        nabiz=120,
        agri_seviyesi=8,
        semptomlar=["gogus_agrisi", "nefes_darligi"],
        baslangic_konumu="Acil_Giris"
    )

    for hasta in [hasta1, hasta2]:

        sonuc = ileri_zincirleme(bilgi_tabani_olustur(hasta))

        print(f"\nHasta: {hasta.hasta_id}")
        for adim in sonuc["iz"]:
            print(f"  Tur {adim['tur']}: "
                  f"cakisma kumesi={adim['cakisma_kumesi']} "
                  f"-> secilen={adim['secilen_kural']} "
                  f"-> eklenen olgu={adim['eklenen_olgu']}")