# modul 5.4: bulanik triyaj denetim ajani (ajan-05) ve test senaryolari

from modul1_ajan_peas import AjanTabani, HastaVakasi, PEASModeli
from modul5_1_uyelik_fonksiyonlari import bulaniklastir
from modul5_2_kural_tabani_mamdani import mamdani_cikarim
from modul5_3_durulastirma import centroid_durulastir, triyaj_siniflandir


# modul 1 ajan tabanindan miras alan bulanik triyaj ajani
class BulanikTriyajAjani(AjanTabani):
    def __init__(self, ornek_adimi=0.5):
        peas = PEASModeli(
            performans_olcutleri=[
                "Hassas aciliyet katsayısı (0-100)",
                "Sıfır kritik vaka kaçırma",
                "Belirsizlik altında kararlılık"
            ],
            ortam_tanimi="Acil servis triyaj alanı ve kesin sınırı olmayan fizyolojik hasta sinyalleri",
            eyleyiciler=[
                "Triyaj öncelik/renk kodu atayıcı",
                "Acil müdahale alarmı"
            ],
            algilayicilar=[
                "Dijital ateş ölçer",
                "Nabız/oksimetre sensörü",
                "Görsel Ağrı Ölçeği (VAS) girişi"
            ]
        )
        super().__init__(
            ajan_kodu="AJAN-05",
            ajan_adi="Bulanık Triyaj Denetim Ajanı",
            hedef_modul="Modül 5 (Fuzzy Logic)",
            peas_nesnesi=peas
        )
        self.ornek_adimi = ornek_adimi

    # hasta nesnesi veya sozluk alip 3 asamali bulanik denetimi calistirir
    def karar_uret(self, aktif_veri):
        if isinstance(aktif_veri, HastaVakasi):
            ates = aktif_veri.ates
            nabiz = aktif_veri.nabiz
            agri = aktif_veri.agri_seviyesi
        elif isinstance(aktif_veri, dict):
            ates = aktif_veri.get("ates")
            nabiz = aktif_veri.get("nabiz")
            agri = aktif_veri.get("agri_seviyesi")
        else:
            raise TypeError("aktif_veri, HastaVakasi veya sözlük (dict) olmalıdır.")

        # 1. bulaniklastirma (modul 5.1)
        uyelikler, sinirli_girisler = bulaniklastir(ates, nabiz, agri)

        # 2. mamdani cikarim (modul 5.2)
        cikis_kuvvetleri, tetiklenen_kurallar = mamdani_cikarim(uyelikler)

        # 3. durulastirma ve siniflandirma (modul 5.3)
        aciliyet_skoru, durulastirma = centroid_durulastir(
            cikis_kuvvetleri,
            ornek_adimi=self.ornek_adimi
        )
        triyaj = triyaj_siniflandir(aciliyet_skoru)

        return {
            "girisler": {
                "ates": ates,
                "nabiz": nabiz,
                "agri_seviyesi": agri
            },
            "sinirli_girisler": sinirli_girisler,
            "uyelik_dereceleri": uyelikler,
            "tetiklenen_kurallar": tetiklenen_kurallar,
            "cikis_kuvvetleri": cikis_kuvvetleri,
            "aciliyet_skoru": aciliyet_skoru,
            "triyaj": triyaj,
            "durulastirma": durulastirma
        }

    # algila -> karar uret -> eyleme gec dongusu; hasta.fuzzy_aciliyet_skoru alanini doldurur
    def hasta_degerlendir(self, hasta):
        algi = {
            "hasta_id": hasta.hasta_id,
            "ates": hasta.ates,
            "nabiz": hasta.nabiz,
            "agri_seviyesi": hasta.agri_seviyesi
        }
        self.algila(algi)
        sonuc = self.karar_uret(algi)

        hasta.fuzzy_aciliyet_skoru = sonuc["aciliyet_skoru"]

        triyaj = sonuc["triyaj"]
        alarm_metni = " | ACİL ALARM AKTİF" if triyaj["acil_alarm"] else ""
        eylem_metni = (
            f"{hasta.hasta_id} ({hasta.ad_soyad}): "
            f"Aciliyet={sonuc['aciliyet_skoru']}/100, "
            f"Triyaj={triyaj['seviye']} ({triyaj['renk_kodu']}){alarm_metni}"
        )
        sonuc["eylem_raporu"] = self.eyleme_gec(eylem_metni)
        return sonuc


# sifirdan buyuk uyelikleri metin olarak duzenler
def _aktif_uyelikleri_bicimle(uyelik_sozlugu):
    parcalar = [f"{k}={v:.2f}" for k, v in uyelik_sozlugu.items() if v > 0]
    return ", ".join(parcalar) if parcalar else "Yok"


# tek vaka icin adim adim sonuc raporu yazdirir
def detayli_rapor_yazdir(hasta, sonuc):
    print("-" * 82)
    print(f"Hasta: {hasta.hasta_id} - {hasta.ad_soyad} | "
          f"Ateş={hasta.ates}°C, Nabız={hasta.nabiz} atım/dk, Ağrı={hasta.agri_seviyesi}/10")

    uy = sonuc["uyelik_dereceleri"]
    print("  [1] Bulanıklaştırma (Modül 5.1):")
    print(f"      - Ateş  : {_aktif_uyelikleri_bicimle(uy['ates'])}")
    print(f"      - Nabız : {_aktif_uyelikleri_bicimle(uy['nabiz'])}")
    print(f"      - Ağrı  : {_aktif_uyelikleri_bicimle(uy['agri_seviyesi'])}")

    print(f"  [2] Mamdani Çıkarım (Modül 5.2 - Tetiklenen {len(sonuc['tetiklenen_kurallar'])} kural):")
    for k in sonuc["tetiklenen_kurallar"]:
        kos = k["kosullar"]
        print(f"      - {k['kural_id']}: EĞER Ateş={kos['ates']} VE Nabız={kos['nabiz']} "
              f"VE Ağrı={kos['agri_seviyesi']} -> {k['sonuc']} (alpha={k['atesleme_derecesi']:.2f})")

    aktif_cikis = _aktif_uyelikleri_bicimle(sonuc["cikis_kuvvetleri"])
    print(f"      -> Birleştirilmiş Çıkış Zarfı (MAX): {aktif_cikis}")

    dur = sonuc["durulastirma"]
    triyaj = sonuc["triyaj"]
    print("  [3] Durulaştırma (Modül 5.3 - Centroid):")
    print(f"      - Pay / Payda  : {dur['pay']} / {dur['payda']} ({dur['ornek_sayisi']} nokta)")
    print(f"      - Aciliyet     : {sonuc['aciliyet_skoru']} / 100")
    print(f"      - Triyaj Kodu  : {triyaj['seviye']} ({triyaj['renk_kodu']}) - {triyaj['aciklama']}")
    print(f"  [4] Ajan Eylemi    : {sonuc['eylem_raporu']}")


# test senaryolari
if __name__ == "__main__":
    ajan = BulanikTriyajAjani()

    test_hastalari = [
        HastaVakasi("H001", "Normal Hasta", 29, 36.6, 75, 1, ["hafif_bas_agrisi"], "Acil_Giris"),
        HastaVakasi("H002", "Sınır Geçiş Vakası", 42, 37.5, 100, 3.5, ["halsizlik"], "Acil_Giris"),
        HastaVakasi("H003", "Orta Riskli Ateşli Vaka", 50, 38.0, 82, 5, ["oksuruk"], "Acil_Giris"),
        HastaVakasi("H004", "Yüksek Aciliyet Vakası", 58, 38.6, 110, 6.5, ["gogus_agrisi"], "Acil_Giris"),
        HastaVakasi("H005", "Kritik Sepsis/Taşikardi", 68, 39.8, 132, 9, ["nefes_darligi"], "Acil_Giris"),
        HastaVakasi("H006", "Hipotermi & Bradikardi", 74, 34.8, 46, 4, ["bilinc_bulanikligi"], "Acil_Giris"),
    ]

    print("=" * 82)
    print(" ISE 315 - AKILLI HASTANE | MODÜL 5: BULANIK TRİYAJ DENETLEYİCİSİ (MAMDANİ)")
    print("=" * 82)

    ozet_satirlari = []
    for hasta in test_hastalari:
        sonuc = ajan.hasta_degerlendir(hasta)
        detayli_rapor_yazdir(hasta, sonuc)
        ozet_satirlari.append((hasta, sonuc))

    print("\n" + "=" * 82)
    print(f" {'ID':<6} | {'Ateş':>6} | {'Nabız':>5} | {'Ağrı':>4} | "
          f"{'Skor':>6} | {'Triyaj':<8} | {'Renk':<8} | {'Alarm'}")
    print("-" * 82)
    for hasta, sonuc in ozet_satirlari:
        t = sonuc["triyaj"]
        print(f" {hasta.hasta_id:<6} | {hasta.ates:>6.1f} | {hasta.nabiz:>5} | {hasta.agri_seviyesi:>4} | "
              f"{hasta.fuzzy_aciliyet_skoru:>6.2f} | {t['seviye']:<8} | {t['renk_kodu']:<8} | "
              f"{'EVET' if t['acil_alarm'] else 'HAYIR'}")
    print("=" * 82)
    print(f"Ajan Algı Geçmişi Kayıt Sayısı: {len(ajan.algi_gecmisi)}")
