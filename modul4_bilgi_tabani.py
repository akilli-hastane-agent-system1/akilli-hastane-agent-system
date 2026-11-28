# -*- coding: utf-8 -*-

# ISE 315 - Yapay Zekaya Giris Donem Projesi
# Akilli Hastane ve Otonom Acil Mudahale Sistemi
# Modul 4: Mantiksal Bilgi Tabani
# Rol 7: Mantiksal Bilgi Tabani Muhendisi 



from modul1_ajan_peas import HastaVakasi
from copy import deepcopy


# 1. HASTA OLGULARININ OLUSTURULMASI (FACTS)


def olgulari_olustur(hasta):
    olgular = {
        "hasta_id": hasta.hasta_id,
        "yas": hasta.yas,
        "ates": hasta.ates,
        "nabiz": hasta.nabiz,
        "agri_seviyesi": hasta.agri_seviyesi,
        "semptomlar": hasta.semptomlar,

        # Modul 1'de henuz bulunmayan ek tibbi bilgiler
        "sistolik_tansiyon": getattr(hasta, "sistolik_tansiyon", None),
        "diyastolik_tansiyon": getattr(hasta, "diyastolik_tansiyon", None),
        "tahlil_sonuclari": getattr(hasta, "tahlil_sonuclari", None)
    }

    return olgular



# 2. ONERME MANTIGI (PROPOSITIONAL LOGIC)

# Egitim amacli ornek esik degerleri
def onermeleri_olustur(olgular):

    ates = olgular["ates"]
    nabiz = olgular["nabiz"]
    yas = olgular["yas"]
    agri = olgular["agri_seviyesi"]
    sistolik = olgular["sistolik_tansiyon"]

    onermeler = {
        "yuksek_ates": ates >= 38 if ates is not None else None,
        "dusuk_ates": ates < 35 if ates is not None else None,
        "yuksek_nabiz": nabiz > 100 if nabiz is not None else None,
        "dusuk_nabiz": nabiz < 60 if nabiz is not None else None,
        "ileri_yas": yas >= 65 if yas is not None else None,
        "siddetli_agri": agri >= 7 if agri is not None else None,
        "dusuk_tansiyon": sistolik < 90 if sistolik is not None else None,
        "yuksek_tansiyon": sistolik >= 140 if sistolik is not None else None
    }

    return onermeler



# 3. YUKLEM MANTIGI (PREDICATE LOGIC)

def semptom_var(olgular, semptom):
    semptomlar = olgular["semptomlar"]

    if semptomlar is None:
        return None

    return semptom in semptomlar


def yuklemleri_olustur(olgular, onermeler):
    hasta_id = olgular["hasta_id"]

    yuklemler = []

    # Hastaya ait sayisal olgular
    for ozellik in ["yas", "ates", "nabiz", "agri_seviyesi",
                    "sistolik_tansiyon", "diyastolik_tansiyon"]:

        if olgular[ozellik] is not None:
            yuklemler.append(
                (ozellik, hasta_id, olgular[ozellik])
            )

    # Dogru olan mantiksal onermeler
    for onerme, deger in onermeler.items():

        if deger is True:
            yuklemler.append((onerme, hasta_id))

    # Hastanin semptomlari
    if olgular["semptomlar"] is not None:

        for semptom in olgular["semptomlar"]:
            yuklemler.append(
                ("semptom_var", hasta_id, semptom)
            )

    # Hastanin tahlil sonuclari
    if olgular["tahlil_sonuclari"] is not None:

        for tahlil, sonuc in olgular["tahlil_sonuclari"].items():

            if sonuc is not None:
                yuklemler.append(
                    ("tahlil_sonucu", hasta_id, tahlil, sonuc)
                )

    return yuklemler



# 4. MANTIKSAL KURAL TABANI (IF-THEN RULES)


KURALLAR = [
    {
        "kural_id": "K01",
        "kural_adi": "Solunum yolu enfeksiyonu suphesi",
        "kosullar": ["yuksek_ates"],
        "semptomlar": ["oksuruk"],
        "sonuc": "Solunum yolu enfeksiyonu suphesi",
        "hedef_birim": "Muayene_Kat_1",
        "oncelik": 40,
        "aciklama": "Yuksek ates ve oksuruk birlikte kaydedilmistir."
    },
    {
        "kural_id": "K02",
        "kural_adi": "Kardiyak risk suphesi",
        "kosullar": ["yuksek_nabiz"],
        "semptomlar": ["gogus_agrisi", "nefes_darligi"],
        "sonuc": "Kardiyak risk acisindan degerlendirme ihtiyaci",
        "hedef_birim": "Triyaj_Alani",
        "oncelik": 100,
        "aciklama": "Gogus agrisi, nefes darligi ve yuksek nabiz kaydedilmistir."
    },
    {
        "kural_id": "K03",
        "kural_adi": "Dolanim bozuklugu riski",
        "kosullar": ["dusuk_tansiyon", "yuksek_nabiz"],
        "semptomlar": [],
        "sonuc": "Dolanim bozuklugu acisindan degerlendirme ihtiyaci",
        "hedef_birim": "Triyaj_Alani",
        "oncelik": 100,
        "aciklama": "Dusuk tansiyon ve yuksek nabiz birlikte kaydedilmistir."
    },
    {
        "kural_id": "K04",
        "kural_adi": "Siddetli karin agrisi",
        "kosullar": ["siddetli_agri"],
        "semptomlar": ["karin_agrisi"],
        "sonuc": "Acil karin agrisi degerlendirme ihtiyaci",
        "hedef_birim": "Triyaj_Alani",
        "oncelik": 80,
        "aciklama": "Karin agrisi ve yuksek agri seviyesi kaydedilmistir."
    },
    {
        "kural_id": "K05",
        "kural_adi": "Ileri yasta enfeksiyon riski",
        "kosullar": ["ileri_yas", "yuksek_ates"],
        "semptomlar": [],
        "sonuc": "Ileri yasta enfeksiyon suphesi",
        "hedef_birim": "Triyaj_Alani",
        "oncelik": 70,
        "aciklama": "Ileri yas ve yuksek ates birlikte kaydedilmistir."
    },
    {
        "kural_id": "K06",
        "kural_adi": "Yuksek tansiyon bulgusu",
        "kosullar": ["yuksek_tansiyon"],
        "semptomlar": [],
        "sonuc": "Tansiyon degerlendirme ihtiyaci",
        "hedef_birim": "Muayene_Kat_1",
        "oncelik": 50,
        "aciklama": "Sistolik tansiyon belirlenen esik degerin uzerindedir."
    },
    {
        "kural_id": "K07",
        "kural_adi": "Dusuk vucut sicakligi",
        "kosullar": ["dusuk_ates"],
        "semptomlar": [],
        "sonuc": "Hipotermi suphesi",
        "hedef_birim": "Triyaj_Alani",
        "oncelik": 90,
        "aciklama": "Vucut sicakligi belirlenen alt esigin altindadir."
    },
    {
        "kural_id": "K08",
        "kural_adi": "Dusuk nabiz bulgusu",
        "kosullar": ["dusuk_nabiz"],
        "semptomlar": [],
        "sonuc": "Bradikardi acisindan degerlendirme ihtiyaci",
        "hedef_birim": "Triyaj_Alani",
        "oncelik": 60,
        "aciklama": "Nabiz belirlenen alt esigin altindadir."
    }
]



# 5. MANTIKSAL OPERATORLER (AND, OR, NOT)

def mantiksal_ve(degerler):

    if False in degerler:
        return False

    if None in degerler:
        return None

    return True


def mantiksal_veya(degerler):

    if True in degerler:
        return True

    if None in degerler:
        return None

    return False


def mantiksal_degil(deger):

    if deger is None:
        return None

    return not deger



# 6. TAHLIL SONUCLARININ DEGERLENDIRILMESI

def tahlil_onermelerini_olustur(olgular):

    tahliller = olgular["tahlil_sonuclari"]

    if tahliller is None:
        tahliller = {}

    wbc = tahliller.get("wbc")
    crp = tahliller.get("crp")
    hemoglobin = tahliller.get("hemoglobin")

    tahlil_onermeleri = {
        "yuksek_wbc": wbc > 11000 if wbc is not None else None,
        "yuksek_crp": crp > 10 if crp is not None else None,
        "dusuk_hemoglobin": hemoglobin < 12 if hemoglobin is not None else None
    }

    return tahlil_onermeleri


# Tahlil temelli ek kurallar

KURALLAR.extend([
    {
        "kural_id": "K09",
        "kural_adi": "Enflamasyon bulgulari",
        "kosullar": ["yuksek_ates", "yuksek_wbc", "yuksek_crp"],
        "semptomlar": [],
        "sonuc": "Enflamasyon acisindan degerlendirme ihtiyaci",
        "hedef_birim": "Triyaj_Alani",
        "oncelik": 75,
        "aciklama": "Yuksek ates, WBC ve CRP birlikte kaydedilmistir."
    },
    {
        "kural_id": "K10",
        "kural_adi": "Dusuk hemoglobin bulgusu",
        "kosullar": ["dusuk_hemoglobin"],
        "semptomlar": ["halsizlik"],
        "sonuc": "Anemi acisindan degerlendirme ihtiyaci",
        "hedef_birim": "Muayene_Kat_1",
        "oncelik": 55,
        "aciklama": "Dusuk hemoglobin ve halsizlik kaydedilmistir."
    }
])



# 7. DEGISKENLI YUKLEM KURALLARI 

def degiskenli_kurallari_olustur():

    yuklem_kurallari = []

    for kural in KURALLAR:

        kosullar = []

        # Mantiksal onermelerin yukleme donusturulmesi
        for kosul in kural["kosullar"]:
            kosullar.append((kosul, "x"))

        # Semptomlarin yukleme donusturulmesi
        for semptom in kural["semptomlar"]:
            kosullar.append(("semptom_var", "x", semptom))

        yuklem_kurali = {
            "kural_id": kural["kural_id"],
            "degisken": "x",
            "operator": "AND",
            "kosullar": kosullar,
            "sonuc": ("on_degerlendirme", "x", kural["sonuc"]),
            "hedef_birim": kural["hedef_birim"],
            "oncelik": kural["oncelik"],
            "aciklama": kural["aciklama"]
        }

        yuklem_kurallari.append(yuklem_kurali)

    return yuklem_kurallari


def degiskeni_bagla(yuklem, hasta_id):

    return tuple(
        hasta_id if eleman == "x" else eleman
        for eleman in yuklem
    )



# 8. CAKISMA COZUMU (CONFLICT RESOLUTION)

def cakisma_coz(tetiklenen_kurallar):

    if not tetiklenen_kurallar:
        return None

    sirali_kurallar = sorted(
        tetiklenen_kurallar,
        key=lambda kural: (
            -kural["oncelik"],
            -len(kural["kosullar"]) - len(kural.get("semptomlar", [])),
            kural["kural_id"]
        )
    )

    return sirali_kurallar[0]


# 9. TEMEL VERI DOGRULAMA

def olgulari_dogrula(olgular):

    hatalar = []

    sayisal_alanlar = [
        "yas", "ates", "nabiz", "agri_seviyesi",
        "sistolik_tansiyon", "diyastolik_tansiyon"
    ]

    for alan in sayisal_alanlar:
        deger = olgular.get(alan)

        if deger is not None:
            if type(deger) not in (int, float):
                hatalar.append(f"{alan} sayisal olmalidir.")
            elif deger < 0:
                hatalar.append(f"{alan} negatif olamaz.")

    agri = olgular.get("agri_seviyesi")

    if type(agri) in (int, float) and agri > 10:
        hatalar.append("Agri seviyesi 0-10 arasinda olmalidir.")

    semptomlar = olgular.get("semptomlar")

    if semptomlar is not None:
        if not isinstance(semptomlar, list):
            hatalar.append("Semptomlar liste olmalidir.")
        else:
            for semptom in semptomlar:
                if not isinstance(semptom, str) or not semptom.strip():
                    hatalar.append("Semptomlar bos olmayan metinler olmalidir.")

    tahliller = olgular.get("tahlil_sonuclari")

    if tahliller is not None:
        if not isinstance(tahliller, dict):
            hatalar.append("Tahlil sonuclari sozluk olmalidir.")
        else:
            for tahlil, sonuc in tahliller.items():
                if sonuc is not None:
                    if type(sonuc) not in (int, float):
                        hatalar.append(f"{tahlil} sayisal olmalidir.")
                    elif sonuc < 0:
                        hatalar.append(f"{tahlil} negatif olamaz.")

    return hatalar



# 10. ORTAK BILGI TABANI ARAYUZU

def bilgi_tabani_olustur(hasta):

    olgular = olgulari_olustur(hasta)

    hatalar = olgulari_dogrula(olgular)

    if hatalar:
        raise ValueError(" | ".join(hatalar))

    onermeler = onermeleri_olustur(olgular)
    onermeler.update(tahlil_onermelerini_olustur(olgular))
    yuklemler = yuklemleri_olustur(olgular, onermeler)

    return {
        "olgular": olgular,
        "onermeler": onermeler,
        "yuklemler": yuklemler,
        "kurallar": deepcopy(KURALLAR),
        "yuklem_kurallari": degiskenli_kurallari_olustur()
    }


# 11. TEST ALANI

if __name__ == "__main__":

    hasta = HastaVakasi(
        hasta_id="H001",
        ad_soyad="Test Hasta",
        yas=45,
        ates=39,
        nabiz=110,
        agri_seviyesi=5,
        semptomlar=["oksuruk", "halsizlik"],
        baslangic_konumu="Acil_Giris"
    )

    bilgi_tabani = bilgi_tabani_olustur(hasta)

    print("=" * 60)
    print("MODUL 4 - MANTIKSAL BILGI TABANI TESTI")
    print("=" * 60)

    print("\n[1] HASTA OLGULARI")
    for anahtar, deger in bilgi_tabani["olgular"].items():
        print(f"{anahtar}: {deger}")

    print("\n[2] MANTIKSAL ONERMELER")
    for anahtar, deger in bilgi_tabani["onermeler"].items():
        print(f"{anahtar}: {deger}")

    print("\n[3] YUKLEMLER")
    for yuklem in bilgi_tabani["yuklemler"]:
        print(yuklem)

    print("\n[4] KURAL TABANI")
    print("Toplam kural sayisi:", len(KURALLAR))

    for kural in KURALLAR:
        print(kural["kural_id"], "-", kural["kural_adi"])

    print("\n[5] DEGISKEN BAGLAMA TESTI")
    print(degiskeni_bagla(("yuksek_ates", "x"), hasta.hasta_id))

    print("\n[6] CAKISMA COZUMU TESTI")
    secilen = cakisma_coz([KURALLAR[6], KURALLAR[9]])
    print("Secilen kural:", secilen["kural_id"])
    print("Oncelik:", secilen["oncelik"])

    print("\n[7] VERI DOGRULAMA TESTI")
    print("Hatalar:", olgulari_dogrula(bilgi_tabani["olgular"]))


