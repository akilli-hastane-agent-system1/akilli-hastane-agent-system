# -*- coding: utf-8 -*-

# ISE 315 - Yapay Zekaya Giris Donem Projesi
# Akilli Hastane ve Otonom Acil Mudahale Sistemi
# Modul 4: Mantiksal Bilgi Tabani
# Rol 7: Mantiksal Bilgi Tabani Muhendisi 



from modul1_ajan_peas import HastaVakasi
from copy import deepcopy
from math import isfinite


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
        "tahlil_sonuclari": getattr(hasta, "tahlil_sonuclari", None),  # DEGISIKLIK: yeni alan icin sona virgul eklendi

        # Modul 5'in hesapladigi bulanik aciliyet skoru (0-100).
        # Entegrasyonda Modul 5, Modul 4'ten once calistigi icin doludur.
        "fuzzy_aciliyet_skoru": getattr(hasta, "fuzzy_aciliyet_skoru", None)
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
        "yuksek_tansiyon": sistolik >= 140 if sistolik is not None else None,  # DEGISIKLIK: yeni onermeler icin sona virgul eklendi

        # Tek basina hayati risk tasiyan vital bulgular
        "kritik_nabiz": (nabiz < 50 or nabiz > 130) if nabiz is not None else None,
        "cok_yuksek_tansiyon": sistolik >= 180 if sistolik is not None else None
    }

    # Modul 5 ile ortak dil: esikler triyaj_siniflandir ile aynidir
    # (>= 80 Kritik, >= 60 Yuksek)
    skor = olgular.get("fuzzy_aciliyet_skoru")
    onermeler["bulanik_kritik"] = skor >= 80 if skor is not None else None
    onermeler["bulanik_yuksek"] = skor >= 60 if skor is not None else None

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
        "sonuc_olgusu": "solunum_enfeksiyonu_suphesi",
        "sonuc_tipi": "nihai",
        "seviye": 1,
        "hedef_birim": "Muayene_Kat_1",
        "oncelik": 40,
        "aciklama": "Yuksek ates ve oksuruk birlikte kaydedilmistir."
    },
    {
        "kural_id": "K02",
        "kural_adi": "Kardiyak risk suphesi",
        "kosullar": ["kardiyopulmoner_bulgu", "yuksek_nabiz"],
        "semptomlar": [],
        "sonuc": "Kardiyak risk acisindan degerlendirme ihtiyaci",
        "sonuc_olgusu": "kardiyak_risk_suphesi",
        "sonuc_tipi": "nihai",
        "seviye": 2,
        "hedef_birim": "Triyaj_Alani",
        "oncelik": 100,
        "aciklama": "Kardiyopulmoner bulgu ve yuksek nabiz mevcuttur."
    },
    {
        "kural_id": "K03",
        "kural_adi": "Dolanim bozuklugu riski",
        "kosullar": ["dolanim_risk_bulgusu"],
        "semptomlar": [],
        "sonuc": "Dolanim bozuklugu acisindan degerlendirme ihtiyaci",
        "sonuc_olgusu": "dolanim_bozuklugu_riski",
        "sonuc_tipi": "nihai",
        "seviye": 2,
        "hedef_birim": "Triyaj_Alani",
        "oncelik": 100,
        "aciklama": "Dolanim risk bulgusu tespit edilmistir."
    },
    {
        "kural_id": "K04",
        "kural_adi": "Siddetli karin agrisi",
        "kosullar": ["siddetli_agri"],
        "semptomlar": ["karin_agrisi"],
        "sonuc": "Acil karin agrisi degerlendirme ihtiyaci",
        "sonuc_olgusu": "acil_karin_agrisi_degerlendirmesi",
        "sonuc_tipi": "nihai",
        "seviye": 1,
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
        "sonuc_olgusu": "ileri_yasta_enfeksiyon_suphesi",
        "sonuc_tipi": "nihai",
        "seviye": 1,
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
        "sonuc_olgusu": "tansiyon_degerlendirmesi",
        "sonuc_tipi": "nihai",
        "seviye": 1,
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
        "sonuc_olgusu": "hipotermi_suphesi",
        "sonuc_tipi": "nihai",
        "seviye": 1,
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
        "sonuc_olgusu": "bradikardi_degerlendirmesi",
        "sonuc_tipi": "nihai",
        "seviye": 1,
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
        "kosullar": ["laboratuvar_enflamasyon_bulgusu", "yuksek_ates"],
        "semptomlar": [],
        "sonuc": "Enflamasyon acisindan degerlendirme ihtiyaci",
        "sonuc_olgusu": "enflamasyon_riski",
        "sonuc_tipi": "nihai",
        "seviye": 2,
        "hedef_birim": "Triyaj_Alani",
        "oncelik": 75,
        "aciklama": "Laboratuvar enflamasyon bulgusu ve yuksek ates mevcuttur."
    },
    {
        "kural_id": "K10",
        "kural_adi": "Dusuk hemoglobin bulgusu",
        "kosullar": ["dusuk_hemoglobin"],
        "semptomlar": ["halsizlik"],
        "sonuc": "Anemi acisindan degerlendirme ihtiyaci",
        "sonuc_olgusu": "anemi_degerlendirmesi",
        "sonuc_tipi": "nihai",
        "seviye": 1,
        "hedef_birim": "Muayene_Kat_1",
        "oncelik": 55,
        "aciklama": "Dusuk hemoglobin ve halsizlik kaydedilmistir."
    }
])


# Zincirleme cikarim icin ara sonuc kurallari

KURALLAR.extend([
    {
        "kural_id": "K13",
        "kural_adi": "Kardiyopulmoner bulgu",
        "kosullar": [],
        "semptomlar": ["gogus_agrisi", "nefes_darligi"],
        "sonuc": "Kardiyopulmoner bulgu",
        "sonuc_olgusu": "kardiyopulmoner_bulgu",
        "sonuc_tipi": "ara",
        "seviye": 1,
        "hedef_birim": None,
        "oncelik": 100,
        "aciklama": "Gogus agrisi ve nefes darligi birlikte kaydedilmistir."
    }
])


# Enfeksiyon icin cok seviyeli kural zinciri

KURALLAR.extend([
    {
        "kural_id": "K11",
        "kural_adi": "Artmis enfeksiyon riski",
        "kosullar": ["solunum_enfeksiyonu_suphesi", "yuksek_nabiz"],
        "semptomlar": [],
        "sonuc": "Artmis enfeksiyon riski",
        "sonuc_olgusu": "artmis_enfeksiyon_riski",
        "sonuc_tipi": "ara",
        "seviye": 2,
        "hedef_birim": None,
        "oncelik": 70,
        "aciklama": "Solunum enfeksiyonu suphesi ve yuksek nabiz mevcuttur."
    },
    {
        "kural_id": "K12",
        "kural_adi": "Oncelikli enfeksiyon degerlendirmesi",
        "kosullar": ["artmis_enfeksiyon_riski", "ileri_yas"],
        "semptomlar": [],
        "sonuc": "Oncelikli enfeksiyon degerlendirme ihtiyaci",
        "sonuc_olgusu": "oncelikli_enfeksiyon_degerlendirmesi",
        "sonuc_tipi": "nihai",
        "seviye": 3,
        "hedef_birim": "Triyaj_Alani",
        "oncelik": 90,
        "aciklama": "Artmis enfeksiyon riski ve ileri yas mevcuttur."
    }
])


# Dolanim bozuklugu icin ara sonuc kurali

KURALLAR.extend([
    {
        "kural_id": "K14",
        "kural_adi": "Dolanim risk bulgusu",
        "kosullar": ["dusuk_tansiyon", "yuksek_nabiz"],
        "semptomlar": [],
        "sonuc": "Dolanim risk bulgusu",
        "sonuc_olgusu": "dolanim_risk_bulgusu",
        "sonuc_tipi": "ara",
        "seviye": 1,
        "hedef_birim": None,
        "oncelik": 100,
        "aciklama": "Dusuk tansiyon ve yuksek nabiz birlikte kaydedilmistir."
    }
])


# Laboratuvar sonuclari icin ara sonuc kurali

KURALLAR.extend([
    {
        "kural_id": "K15",
        "kural_adi": "Laboratuvar enflamasyon bulgusu",
        "kosullar": ["yuksek_wbc", "yuksek_crp"],
        "semptomlar": [],
        "sonuc": "Laboratuvar enflamasyon bulgusu",
        "sonuc_olgusu": "laboratuvar_enflamasyon_bulgusu",
        "sonuc_tipi": "ara",
        "seviye": 1,
        "hedef_birim": None,
        "oncelik": 75,
        "aciklama": "WBC ve CRP degerleri belirlenen esiklerin uzerindedir."
    }
])


# Yogun bakim, ameliyathane, norolojik bulgular, kritik vitaller ve
# Modul 5 baglantisi icin ek kurallar (K16-K27)
#
# Oncelik olcegi: 110 yogun bakim gerektiren hayati durumlar,
# 105 acil cerrahi, 85-95 acil triyaj.
# K26/K27 (Modul 5 baglantisi) bir GUVENLIK AGIDIR: onceligi muayeneye
# yonlendiren kurallarin (en yuksek 55) ustunde, ozel teshis koyan triyaj
# kurallarinin altindadir. Boylece bulanik triyaj kritik/yuksek diyen hasta
# standart muayeneye dusmez, ama daha bilgilendirici bir teshis varsa o secilir.

KURALLAR.extend([
    {
        "kural_id": "K16",
        "kural_adi": "Sok suphesi",
        "kosullar": ["dusuk_tansiyon"],
        "semptomlar": ["bilinc_bulanikligi"],
        "sonuc": "Sok suphesi - yogun bakim degerlendirmesi",
        "sonuc_olgusu": "sok_suphesi",
        "sonuc_tipi": "nihai",
        "seviye": 1,
        "hedef_birim": "Yogun_Bakim",
        "oncelik": 110,
        "aciklama": "Dusuk tansiyon ile birlikte bilinc bulanikligi mevcuttur."
    },
    {
        "kural_id": "K17",
        "kural_adi": "Sepsis suphesi (laboratuvar)",
        "kosullar": ["laboratuvar_enflamasyon_bulgusu", "dolanim_risk_bulgusu"],
        "semptomlar": [],
        "sonuc": "Sepsis suphesi - yogun bakim degerlendirmesi",
        "sonuc_olgusu": "sepsis_suphesi",
        "sonuc_tipi": "nihai",
        "seviye": 2,
        "hedef_birim": "Yogun_Bakim",
        "oncelik": 110,
        "aciklama": "Laboratuvar enflamasyon bulgusu ve dolanim risk bulgusu birliktedir."
    },
    {
        # K17 ile ayni sonucu uretir: iki kural VEYA (OR) gibi calisir
        "kural_id": "K18",
        "kural_adi": "Sepsis suphesi (solunum enfeksiyonu)",
        "kosullar": ["solunum_enfeksiyonu_suphesi", "dolanim_risk_bulgusu"],
        "semptomlar": [],
        "sonuc": "Sepsis suphesi - yogun bakim degerlendirmesi",
        "sonuc_olgusu": "sepsis_suphesi",
        "sonuc_tipi": "nihai",
        "seviye": 3,
        "hedef_birim": "Yogun_Bakim",
        "oncelik": 110,
        "aciklama": "Solunum enfeksiyonu suphesi ve dolanim risk bulgusu birliktedir."
    },
    {
        "kural_id": "K19",
        "kural_adi": "Kardiyojenik sok suphesi",
        "kosullar": ["kardiyak_risk_suphesi", "dusuk_tansiyon"],
        "semptomlar": [],
        "sonuc": "Kardiyojenik sok suphesi - yogun bakim degerlendirmesi",
        "sonuc_olgusu": "kardiyojenik_sok_suphesi",
        "sonuc_tipi": "nihai",
        "seviye": 3,
        "hedef_birim": "Yogun_Bakim",
        "oncelik": 110,
        "aciklama": "Kardiyak risk suphesi ile birlikte dusuk tansiyon mevcuttur."
    },
    {
        "kural_id": "K20",
        "kural_adi": "Akut karin (cerrahi) suphesi",
        "kosullar": ["acil_karin_agrisi_degerlendirmesi", "yuksek_ates", "yuksek_wbc"],
        "semptomlar": [],
        "sonuc": "Akut karin suphesi - acil cerrahi degerlendirme",
        "sonuc_olgusu": "akut_karin_suphesi",
        "sonuc_tipi": "nihai",
        "seviye": 2,
        "hedef_birim": "Ameliyathane_Kat2",
        "oncelik": 105,
        "aciklama": "Siddetli karin agrisina yuksek ates ve yuksek WBC eslik etmektedir."
    },
    {
        "kural_id": "K21",
        "kural_adi": "Menenjit suphesi",
        "kosullar": ["yuksek_ates"],
        "semptomlar": ["bas_agrisi", "bilinc_bulanikligi"],
        "sonuc": "Menenjit suphesi - acil norolojik degerlendirme",
        "sonuc_olgusu": "menenjit_suphesi",
        "sonuc_tipi": "nihai",
        "seviye": 1,
        "hedef_birim": "Yogun_Bakim",
        "oncelik": 110,
        "aciklama": "Yuksek ates, bas agrisi ve bilinc bulanikligi birliktedir."
    },
    {
        "kural_id": "K22",
        "kural_adi": "Hipertansif acil durum",
        "kosullar": ["cok_yuksek_tansiyon"],
        "semptomlar": ["bas_agrisi"],
        "sonuc": "Hipertansif acil durum suphesi",
        "sonuc_olgusu": "hipertansif_acil_suphesi",
        "sonuc_tipi": "nihai",
        "seviye": 1,
        "hedef_birim": "Triyaj_Alani",
        "oncelik": 95,
        "aciklama": "Sistolik tansiyon 180 ve uzerindedir ve bas agrisi eslik etmektedir."
    },
    {
        "kural_id": "K23",
        "kural_adi": "Bilinc degisikligi",
        "kosullar": [],
        "semptomlar": ["bilinc_bulanikligi"],
        "sonuc": "Bilinc degisikligi - acil degerlendirme ihtiyaci",
        "sonuc_olgusu": "bilinc_degisikligi",
        "sonuc_tipi": "nihai",
        "seviye": 1,
        "hedef_birim": "Triyaj_Alani",
        "oncelik": 90,
        "aciklama": "Bilinc bulanikligi tek basina acil degerlendirme gerektirir."
    },
    {
        "kural_id": "K24",
        "kural_adi": "Kritik nabiz",
        "kosullar": ["kritik_nabiz"],
        "semptomlar": [],
        "sonuc": "Kritik nabiz degeri - acil degerlendirme ihtiyaci",
        "sonuc_olgusu": "kritik_nabiz_degerlendirmesi",
        "sonuc_tipi": "nihai",
        "seviye": 1,
        "hedef_birim": "Triyaj_Alani",
        "oncelik": 85,
        "aciklama": "Nabiz 50'nin altinda veya 130'un uzerindedir."
    },
    {
        "kural_id": "K25",
        "kural_adi": "Hipotansiyon",
        "kosullar": ["dusuk_tansiyon"],
        "semptomlar": [],
        "sonuc": "Hipotansiyon - acil degerlendirme ihtiyaci",
        "sonuc_olgusu": "hipotansiyon_degerlendirmesi",
        "sonuc_tipi": "nihai",
        "seviye": 1,
        "hedef_birim": "Triyaj_Alani",
        "oncelik": 85,
        "aciklama": "Sistolik tansiyon 90'in altindadir."
    },
    {
        "kural_id": "K26",
        "kural_adi": "Bulanik triyaj kritik",
        "kosullar": ["bulanik_kritik"],
        "semptomlar": [],
        "sonuc": "Bulanik triyaj kritik aciliyet - acil mudahale",
        "sonuc_olgusu": "bulanik_kritik_aciliyet",
        "sonuc_tipi": "nihai",
        "seviye": 1,
        "hedef_birim": "Triyaj_Alani",
        "oncelik": 65,
        "aciklama": "Modul 5 bulanik aciliyet skoru 80 ve uzerindedir."
    },
    {
        "kural_id": "K27",
        "kural_adi": "Bulanik triyaj yuksek",
        "kosullar": ["bulanik_yuksek"],
        "semptomlar": [],
        "sonuc": "Bulanik triyaj yuksek aciliyet - hizli degerlendirme",
        "sonuc_olgusu": "bulanik_yuksek_aciliyet",
        "sonuc_tipi": "nihai",
        "seviye": 1,
        "hedef_birim": "Triyaj_Alani",
        "oncelik": 60,
        "aciklama": "Modul 5 bulanik aciliyet skoru 60 ve uzerindedir."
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
            "kural_adi": kural["kural_adi"],
            "degisken": "x",
            "operator": "AND",
            "kosullar": kosullar,
            "sonuc": (kural["sonuc_olgusu"], "x"),
            "sonuc_metni": kural["sonuc"],
            "sonuc_olgusu": kural["sonuc_olgusu"],
            "sonuc_tipi": kural["sonuc_tipi"],
            "seviye": kural["seviye"],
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

def cakisma_coz(tetiklenen_kurallar, sadece_nihai=False):

    # Nihai hasta yonlendirmesi icin ara kurallari filtrele
    if sadece_nihai:
        tetiklenen_kurallar = [
            kural for kural in tetiklenen_kurallar
            if kural["sonuc_tipi"] == "nihai"
        ]

    if not tetiklenen_kurallar:
        return None

    # Oncelik, ozgulluk ve kural kimligine gore siralama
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
        "sistolik_tansiyon", "diyastolik_tansiyon",  # DEGISIKLIK: sona virgul eklendi
        "fuzzy_aciliyet_skoru"  # DEGISIKLIK: Modul 5 skoru da sayisal alan olarak dogrulaniyor
    ]

    for alan in sayisal_alanlar:
        deger = olgular.get(alan)

        if deger is not None:
            if type(deger) not in (int, float):
                hatalar.append(f"{alan} sayisal olmalidir.")
            elif isinstance(deger, float) and not isfinite(deger):
                hatalar.append(f"{alan} sonlu bir sayi olmalidir.")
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
                    elif isinstance(sonuc, float) and not isfinite(sonuc):
                        hatalar.append(f"{tahlil} sonlu bir sayi olmalidir.")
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


