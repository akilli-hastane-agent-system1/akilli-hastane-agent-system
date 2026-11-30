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
    
    
# 3. ACIKLAMA MEKANIZMASI (EXPLANATION FACILITY)

# Ileri zincirlemenin kayitlarindan adim adim
# "Neden-Sonuc" aciklamasi uretir.
def aciklama_uret(cikarim_sonucu):

    # Her satir aciklamanin bir satiridir
    satirlar = []

    # iz ve tetiklenen kurallar ayni sirada tutuldugu icin
    # zip ile her turu kendi kuraliyla eslestiririz
    adimlar = zip(cikarim_sonucu["iz"],
                  cikarim_sonucu["tetiklenen_kurallar"])

    for adim, kural in adimlar:

        # Kuralin IF kismi: hangi kosullar saglandi?
        kosul_metinleri = []

        for kosul in kural["kosullar"]:
            kosul_metinleri.append(kosul)

        for semptom in kural["semptomlar"]:
            kosul_metinleri.append("semptom: " + semptom)

        satirlar.append(
            f"Adim {adim['tur']}: {kural['kural_id']} - {kural['kural_adi']}"
        )
        satirlar.append("   EGER  : " + " VE ".join(kosul_metinleri))
        satirlar.append("   O HALDE: " + kural["sonuc"])
        satirlar.append("   Gerekce: " + kural["aciklama"])

        # Ayni turda birden fazla kural saglandiysa cakisma bilgisi
        if len(adim["cakisma_kumesi"]) > 1:
            satirlar.append(
                "   Cakisma: " + ", ".join(adim["cakisma_kumesi"])
                + f" saglandi, oncelik {kural['oncelik']} ile "
                + f"{kural['kural_id']} secildi."
            )

    return satirlar
    
    
# 4. ANA FONKSIYON: CIKARIM VE NIHAI KARAR

# Cikarimi yapar, nihai karari secer ve hastaya yazar.
def cikarim_yap(hasta):

    # Bilgi tabani -> ileri zincirleme -> aciklama
    bilgi_tabani = bilgi_tabani_olustur(hasta)
    sonuc = ileri_zincirleme(bilgi_tabani)
    aciklama = aciklama_uret(sonuc)

    # Ateslenen kurallardan sadece nihai olanlar arasinda
    # en yuksek oncelikli kural secilir (ara sonuclar elenir)
    nihai_kural = cakisma_coz(sonuc["tetiklenen_kurallar"], sadece_nihai=True)

    # Hicbir nihai kural ateslenmediyse standart muayene
    if nihai_kural is None:
        karar = {
            "kural_id": None,
            "on_tani": "Kural tabaninda risk bulgusu tespit edilmedi",
            "hedef_birim": "Muayene_Kat_1",
            "oncelik": 0
        }
    else:
        karar = {
            "kural_id": nihai_kural["kural_id"],
            "on_tani": nihai_kural["sonuc"],
            "hedef_birim": nihai_kural["hedef_birim"],
            "oncelik": nihai_kural["oncelik"]
        }

    # Nihai karari aciklamanin sonuna ekle
    aciklama.append(
        f"NIHAI KARAR: {karar['on_tani']} -> {karar['hedef_birim']}"
    )

    if nihai_kural is not None:
        aciklama.append(
            f"   Sebep: ulasilan nihai sonuclar arasinda en yuksek "
            f"oncelik ({karar['oncelik']}) {karar['kural_id']} kuralina aittir."
        )

    # Modul 1'deki ortak alani doldur
    hasta.on_tani_ve_hedef_birim = karar

    return {
        "karar": karar,
        "aciklama": aciklama,
        "cikarim": sonuc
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
             

    print("\n" + "=" * 60)
    print("ACIKLAMA MEKANIZMASI TESTI")
    print("=" * 60)

    sonuc = ileri_zincirleme(bilgi_tabani_olustur(hasta1))

    print(f"\nHasta {hasta1.hasta_id} icin karar neden verildi?\n")
    for satir in aciklama_uret(sonuc):
        print(satir)
        
        
    
    print("\n" + "=" * 60)
    print("NIHAI KARAR TESTI")
    print("=" * 60)

    # Test 3: risk bulgusu olmayan hasta
    hasta3 = HastaVakasi(
        hasta_id="H003",
        ad_soyad="Test Hasta 3",
        yas=30,
        ates=36.6,
        nabiz=75,
        agri_seviyesi=2,
        semptomlar=["bas_agrisi"],
        baslangic_konumu="Acil_Giris"
    )

    # Test 4: tansiyon ve tahlil sonuclari olan hasta
    hasta4 = HastaVakasi(
        hasta_id="H004",
        ad_soyad="Test Hasta 4",
        yas=60,
        ates=38.5,
        nabiz=115,
        agri_seviyesi=4,
        semptomlar=["halsizlik"],
        baslangic_konumu="Acil_Giris"
    )
    # HastaVakasi'nda olmayan alanlar sonradan eklenir
    hasta4.sistolik_tansiyon = 85
    hasta4.tahlil_sonuclari = {"wbc": 15000, "crp": 40, "hemoglobin": 10}

    for hasta in [hasta1, hasta2, hasta3, hasta4]:

        cikarim_yap(hasta)
        karar = hasta.on_tani_ve_hedef_birim

        print(f"\n{hasta.hasta_id}: {karar['on_tani']} "
              f"-> {karar['hedef_birim']}")

    print(f"\nHasta {hasta4.hasta_id} icin tam aciklama:\n")
    for satir in cikarim_yap(hasta4)["aciklama"]:
        print(satir)