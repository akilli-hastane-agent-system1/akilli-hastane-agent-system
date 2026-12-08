# -*- coding: utf-8 -*-

# ISE 315 - Yapay Zekaya Giris Donem Projesi
# Akilli Hastane ve Otonom Acil Mudahale Sistemi
# Modul 4 (Ek): Geriye Dogru Zincirleme (Backward Chaining - Goal Driven)
#
# Ileri zincirleme (modul4_cikarim_motoru.py) veriden baslar ve
# "bu olgulardan ne cikar?" sorusunu sorar.
# Geriye zincirleme ise bir HEDEFTEN baslar ve
# "bu hedef dogru mu? dogruysa hangi kurallar ve olgularla?" sorusunu sorar.
#
# Algoritma (her hedef icin):
#   1. Hedef dogrudan bir olgu/onerme ise (yuksek_ates, ileri_yas ...)
#      degeri hastanin verisinden okunur -> agacin yapragi.
#   2. Degilse, SONUCU bu hedef olan kurallar bulunur (P -> hedef).
#   3. Her kuralin IF kismindaki kosullar ALT HEDEF olur ve ayni fonksiyon
#      ile ozyinelemeli (recursive) olarak kanitlanmaya calisilir.
#   4. Kosullarin hepsi dogruysa Modus Ponens ile hedef dogrudur.
#   5. Bir kosul yanlis ciktiginda kalan kosullara bakilmaz (budama).

from modul1_ajan_peas import HastaVakasi
from modul4_bilgi_tabani import (
    KURALLAR,
    bilgi_tabani_olustur,
    mantiksal_ve,
    semptom_var,
    cakisma_coz
)
from modul4_cikarim_motoru import KAYNAK, ileri_zincirleme


# 1. YARDIMCI FONKSIYONLAR

# Ayni hedefi ureten birden fazla kural varsa, cakisma cozumundeki
# siralama ile denenir: oncelik -> ozgulluk -> kural_id
def kural_sirala(kurallar):
    return sorted(
        kurallar,
        key=lambda k: (
            -k["oncelik"],
            -len(k["kosullar"]) - len(k["semptomlar"]),
            k["kural_id"]
        )
    )


# Sonucu "hedef" olan kurallar (hedefi kanitlayabilecek adaylar)
def hedefi_ureten_kurallar(hedef, kurallar):
    adaylar = [k for k in kurallar if k["sonuc_olgusu"] == hedef]
    return kural_sirala(adaylar)


# Sorgulanabilecek tum hedefler (kurallarin sonuclari)
def sorgulanabilir_hedefler():
    hedefler = []
    for kural in KURALLAR:
        hedefler.append({
            "hedef": kural["sonuc_olgusu"],
            "kural_id": kural["kural_id"],
            "aciklama": kural["sonuc"],
            "sonuc_tipi": kural["sonuc_tipi"]
        })
    return sorted(hedefler, key=lambda h: h["kural_id"])


# 2. GERIYE ZINCIRLEME CEKIRDEGI

class GeriZincirlemeMotoru:

    def __init__(self, bilgi_tabani):
        self.olgular = bilgi_tabani["olgular"]
        self.onermeler = bilgi_tabani["onermeler"]
        self.kurallar = bilgi_tabani["kurallar"]

        # Daha once cozulmus hedefler (ayni alt hedef tekrar cozulmesin)
        self.bellek = {}

        # Performans sayaclari (ileri zincirleme ile karsilastirma icin)
        self.kontrol_edilen_kurallar = []   # denenen kural_id'ler (sirayla)
        self.ziyaret_edilen_hedefler = []   # sorulan hedefler (sirayla)

    # Bir hedefi kanitlamaya calisir; sonuc bir ISPAT AGACI dugumudur.
    # deger: True (kanitlandi), False (kanitlanamadi), None (veri eksik)
    def kanitla(self, hedef, yol=()):

        self.ziyaret_edilen_hedefler.append(hedef)

        # Dongu kontrolu: hedef kendi alt hedefi olamaz (A -> B -> A)
        if hedef in yol:
            return {"hedef": hedef, "deger": None, "tip": "dongu",
                    "alt_hedefler": []}

        # Daha once cozulduyse tekrar arama yapma
        if hedef in self.bellek:
            dugum = dict(self.bellek[hedef])
            dugum["bellekten"] = True
            return dugum

        # DURUM 1: Hedef hastanin verisinden gelen bir onerme (yaprak)
        if hedef in self.onermeler:
            deger = self.onermeler[hedef]
            olcum = None
            if hedef in KAYNAK:
                olcum = f"{KAYNAK[hedef]} = {self.olgular[KAYNAK[hedef]]}"
            dugum = {"hedef": hedef, "deger": deger, "tip": "olgu",
                     "olcum": olcum, "alt_hedefler": []}
            self.bellek[hedef] = dugum
            return dugum

        # DURUM 2: Hedefi ureten kurallari sirayla dene
        adaylar = hedefi_ureten_kurallar(hedef, self.kurallar)

        if not adaylar:
            # Kapali dunya varsayimi: ne olgu ne kural varsa yanlistir
            dugum = {"hedef": hedef, "deger": False, "tip": "kural_yok",
                     "alt_hedefler": []}
            self.bellek[hedef] = dugum
            return dugum

        denemeler = []
        for kural in adaylar:
            deneme = self.kurali_dene(kural, yol + (hedef,))
            denemeler.append(deneme)

            # Bir kural yeterli: hedef kanitlandi, digerlerine bakma
            if deneme["deger"] is True:
                break

        # Kanitlanan bir kural varsa True; yoksa eksik veri varsa None
        degerler = [d["deger"] for d in denemeler]
        if True in degerler:
            sonuc_degeri = True
        elif None in degerler:
            sonuc_degeri = None
        else:
            sonuc_degeri = False

        dugum = {"hedef": hedef, "deger": sonuc_degeri, "tip": "kural",
                 "denemeler": denemeler,
                 "alt_hedefler": denemeler[-1]["alt_hedefler"],
                 "kural_id": denemeler[-1]["kural_id"],
                 "kural_adi": denemeler[-1]["kural_adi"]}
        self.bellek[hedef] = dugum
        return dugum

    # Bir kuralin IF kismindaki her kosulu alt hedef olarak kanitlar.
    # Kosullar AND ile bagli oldugu icin ilk False'ta durulur (budama).
    def kurali_dene(self, kural, yol):

        self.kontrol_edilen_kurallar.append(kural["kural_id"])

        alt_hedefler = []
        degerler = []
        budanan = []

        # Once onerme kosullari, sonra semptomlar
        tum_kosullar = ([("onerme", k) for k in kural["kosullar"]]
                        + [("semptom", s) for s in kural["semptomlar"]])

        for sira, (tur, kosul) in enumerate(tum_kosullar):

            if tur == "onerme":
                alt = self.kanitla(kosul, yol)
            else:
                alt = {"hedef": "semptom: " + kosul, "tip": "semptom",
                       "deger": semptom_var(self.olgular, kosul),
                       "alt_hedefler": []}

            alt_hedefler.append(alt)
            degerler.append(alt["deger"])

            if alt["deger"] is False:
                # Kalan kosullar artik sonucu degistiremez
                budanan = [k for _, k in tum_kosullar[sira + 1:]]
                break

        return {
            "kural_id": kural["kural_id"],
            "kural_adi": kural["kural_adi"],
            "sonuc": kural["sonuc"],
            "deger": mantiksal_ve(degerler),
            "alt_hedefler": alt_hedefler,
            "budanan_kosullar": budanan
        }


# 3. ACIKLAMA MEKANIZMASI (ISPAT AGACININ YAZDIRILMASI)

def deger_etiketi(deger):
    if deger is True:
        return "EVET"
    if deger is False:
        return "HAYIR"
    return "BILINMIYOR"


# Ispat agacini girintili satirlara cevirir (derinlik = girinti)
def ispat_agaci_satirlari(dugum, derinlik=0):

    girinti = "   " * derinlik
    etiket = f"[{deger_etiketi(dugum['deger'])}]"
    satirlar = []

    if dugum["tip"] == "olgu":
        ek = f" ({dugum['olcum']})" if dugum.get("olcum") else ""
        if dugum["deger"] is None:
            ek += " - olcum girilmemis"
        satirlar.append(f"{girinti}{etiket} {dugum['hedef']}{ek} <- hasta verisi")

    elif dugum["tip"] == "semptom":
        satirlar.append(f"{girinti}{etiket} {dugum['hedef']}")

    elif dugum["tip"] == "kural_yok":
        satirlar.append(f"{girinti}{etiket} {dugum['hedef']} <- bunu ureten kural yok")

    elif dugum["tip"] == "dongu":
        satirlar.append(f"{girinti}{etiket} {dugum['hedef']} <- dongu tespit edildi")

    else:
        bellek_notu = " (daha once cozuldu)" if dugum.get("bellekten") else ""
        for deneme in dugum["denemeler"]:
            deneme_etiketi = f"[{deger_etiketi(deneme['deger'])}]"
            satirlar.append(
                f"{girinti}{deneme_etiketi} {dugum['hedef']} <- "
                f"{deneme['kural_id']}: {deneme['kural_adi']}{bellek_notu}"
            )
            if not dugum.get("bellekten"):
                for alt in deneme["alt_hedefler"]:
                    satirlar.extend(ispat_agaci_satirlari(alt, derinlik + 1))
                if deneme["budanan_kosullar"]:
                    satirlar.append(
                        f"{girinti}   (budandi, bakilmadi: "
                        + ", ".join(deneme["budanan_kosullar"]) + ")"
                    )

    return satirlar


# 4. ILERI ZINCIRLEME ILE KARSILASTIRMA

# Ileri zincirleme her turda henuz tetiklenmemis TUM kurallari kontrol eder.
# T kural tetiklenirse T+1 tur doner (son tur bos cakisma kumesi):
#   kontrol sayisi = N + (N-1) + ... + (N-T)
def ileri_zincirleme_kontrol_sayisi(bilgi_tabani):
    sonuc = ileri_zincirleme(bilgi_tabani)
    n = len(bilgi_tabani["kurallar"])
    t = len(sonuc["tetiklenen_kurallar"])
    return sum(n - i for i in range(t + 1)), sonuc


# Ileri zincirlemenin turettigi (dogru kabul ettigi) sonuclar
def ileri_sonuc_olgulari(ileri_sonuc):
    return {k["sonuc_olgusu"] for k in ileri_sonuc["tetiklenen_kurallar"]}


# 5. ANA FONKSIYONLAR

# Tek bir soru: "Bu hasta icin <hedef> dogru mu?"
def hedef_sorgula(hasta, hedef):

    bilgi_tabani = bilgi_tabani_olustur(hasta)

    gecerli = {k["sonuc_olgusu"] for k in bilgi_tabani["kurallar"]}
    gecerli |= set(bilgi_tabani["onermeler"])
    if hedef not in gecerli:
        raise ValueError(f"Bilinmeyen hedef: {hedef}")

    motor = GeriZincirlemeMotoru(bilgi_tabani)
    agac = motor.kanitla(hedef)

    ileri_kontrol, ileri_sonuc = ileri_zincirleme_kontrol_sayisi(bilgi_tabani)
    ileri_idler = [k["kural_id"] for k in ileri_sonuc["tetiklenen_kurallar"]]

    aciklama = [f"SORU: '{hedef}' bu hasta icin dogru mu?"]
    aciklama += ispat_agaci_satirlari(agac)
    aciklama.append(f"CEVAP: {deger_etiketi(agac['deger'])}")

    geri_kontrol = len(motor.kontrol_edilen_kurallar)

    # Iki yontem ayni sonuca ulasmali (onermeler icin dogrudan veri)
    if hedef in bilgi_tabani["onermeler"]:
        ileri_dogru = bilgi_tabani["onermeler"][hedef] is True
    else:
        ileri_dogru = hedef in ileri_sonuc_olgulari(ileri_sonuc)
    ileri_ayni_mi = ileri_dogru == (agac["deger"] is True)

    return {
        "hedef": hedef,
        "sonuc": agac["deger"],
        "sonuc_metni": deger_etiketi(agac["deger"]),
        "ispat_agaci": agac,
        "aciklama": aciklama,
        "karsilastirma": {
            "geri_kontrol_edilen_kural": geri_kontrol,
            "geri_denenen_kurallar": motor.kontrol_edilen_kurallar,
            "geri_ziyaret_edilen_hedef": len(motor.ziyaret_edilen_hedefler),
            "ileri_kontrol_edilen_kural": ileri_kontrol,
            "ileri_tetiklenen_kurallar": ileri_idler,
            "ileri_sonucu_ayni": ileri_ayni_mi,
            "tasarruf_yuzde": round(100 * (ileri_kontrol - geri_kontrol)
                                    / ileri_kontrol, 2) if ileri_kontrol else 0.0
        }
    }


# Tum nihai hedefleri geriye zincirleme ile sorgular ve kanitlananlar
# arasindan cakisma cozumu ile nihai karari verir.
# Sonuc ileri zincirlemenin karariyla ayni olmalidir (tutarlilik kontrolu).
def geri_zincirleme_ile_karar(hasta):

    bilgi_tabani = bilgi_tabani_olustur(hasta)
    motor = GeriZincirlemeMotoru(bilgi_tabani)

    nihai_kurallar = kural_sirala(
        [k for k in bilgi_tabani["kurallar"] if k["sonuc_tipi"] == "nihai"]
    )

    kanitlanan = []
    sorgular = []
    for kural in nihai_kurallar:
        agac = motor.kanitla(kural["sonuc_olgusu"])
        sorgular.append({"hedef": kural["sonuc_olgusu"],
                         "kural_id": kural["kural_id"],
                         "sonuc": agac["deger"]})
        if agac["deger"] is True:
            kanitlanan.append(kural)

    secilen = cakisma_coz(kanitlanan, sadece_nihai=True)

    if secilen is None:
        karar = {"kural_id": None, "on_tani": None,
                 "hedef_birim": "Muayene_Kat_1", "oncelik": 0}
    else:
        karar = {"kural_id": secilen["kural_id"], "on_tani": secilen["sonuc"],
                 "hedef_birim": secilen["hedef_birim"],
                 "oncelik": secilen["oncelik"]}

    return {
        "karar": karar,
        "sorgular": sorgular,
        "kontrol_edilen_kural": len(motor.kontrol_edilen_kurallar)
    }


# TEST ALANI

if __name__ == "__main__":

    h1 = HastaVakasi("H001", "Test 1", 70, 39, 110, 5,
                     ["oksuruk", "halsizlik"], "Acil_Giris")
    h2 = HastaVakasi("H002", "Test 2", 55, 36.8, 120, 8,
                     ["gogus_agrisi", "nefes_darligi"], "Acil_Giris")
    h3 = HastaVakasi("H003", "Test 3", 60, 38.5, 115, 4,
                     ["halsizlik"], "Acil_Giris")

    sorular = [
        (h1, "oncelikli_enfeksiyon_degerlendirmesi"),
        (h2, "kardiyak_risk_suphesi"),
        (h2, "oncelikli_enfeksiyon_degerlendirmesi"),
        (h3, "enflamasyon_riski"),
    ]

    for hasta, hedef in sorular:
        sonuc = hedef_sorgula(hasta, hedef)
        print(f"\n--- {hasta.hasta_id} ---")
        for satir in sonuc["aciklama"]:
            print(satir)
        k = sonuc["karsilastirma"]
        print(f"Geri zincirleme: {k['geri_kontrol_edilen_kural']} kural kontrolu "
              f"{k['geri_denenen_kurallar']}")
        print(f"Ileri zincirleme: {k['ileri_kontrol_edilen_kural']} kural kontrolu "
              f"-> tasarruf %{k['tasarruf_yuzde']}")
