# -*- coding: utf-8 -*-
"""
ISE 315 - Akıllı Hastane ve Otonom Acil Müdahale Sistemi
Modüller Arası Entegrasyon Katmanı (Rol 10: GUI & Entegrasyon / Test)

Modül 1, 2, 3, 4 ve 5'in gerçek motorlarını tek merkezden birbirine bağlar.
"""

import math
import random

from modul1_ajan_peas import AkilliHastaneOrtami, HastaVakasi
from modul2b_1_bilgili_ortak import BilgiliAramaAjani
import modul2b_2_a_yildiz  # noqa: F401 - A* algoritmasını otomatik kaydeder
import modul2b_3_greedy  # noqa: F401 - Greedy algoritmasını otomatik kaydeder
from modul3_minimax_algoritmasi import OyunDurumu, SAAT_DEGERLERİ, minimax
from modul3_alfa_beta import alfa_beta
from modul3_hasta_slot_degerleri import SLOT_BILGISI, hastaya_gore_slot_degerleri
from modul4_bilgi_tabani import KURALLAR, bilgi_tabani_olustur
from modul4_cikarim_motoru import KAYNAK, cikarim_yap, secim_gerekcesi
from modul4_geri_zincirleme import geri_zincirleme_ile_karar, hedef_sorgula, sorgulanabilir_hedefler
from modul5_1_uyelik_fonksiyonlari import CIKIS_KUMELERI, GIRIS_KUMELERI
from modul5_2_kural_tabani_mamdani import BULANIK_KURALLAR
from modul5_4_bulanik_triyaj_ajani import BulanikTriyajAjani


ALGORITMA_KONFIGURASYONLARI = [
    {"algoritma": "BFS", "sezgisel": "MNHTN"},
    {"algoritma": "DFS", "sezgisel": "MNHTN"},
    {"algoritma": "IDS", "sezgisel": "MNHTN"},
    {"algoritma": "UCS", "sezgisel": "MNHTN"},
    {"algoritma": "GREEDY", "sezgisel": "MNHTN"},
    {"algoritma": "GREEDY", "sezgisel": "SLD"},
    {"algoritma": "ASTAR", "sezgisel": "MNHTN"},
    {"algoritma": "ASTAR", "sezgisel": "SLD"},
]

HAZIR_SENARYOLAR = [
    {
        "senaryo_adi": "Kritik Kardiyak Vaka (K02 / K13)",
        "hasta_id": "H-101",
        "ad_soyad": "Ahmet Yılmaz",
        "yas": 64,
        "ates": 38.6,
        "nabiz": 118,
        "agri_seviyesi": 8.0,
        "semptomlar": ["gogus_agrisi", "nefes_darligi"],
        "baslangic_konumu": "Acil_Giris",
        "sistolik_tansiyon": 135,
        "diyastolik_tansiyon": 85,
        "tahlil_sonuclari": None,
    },
    {
        "senaryo_adi": "İleri Yaş Enfeksiyon Zinciri (K01 → K11 → K12)",
        "hasta_id": "H-102",
        "ad_soyad": "Fatma Demir",
        "yas": 72,
        "ates": 39.2,
        "nabiz": 112,
        "agri_seviyesi": 5.5,
        "semptomlar": ["oksuruk", "halsizlik"],
        "baslangic_konumu": "Acil_Giris",
        "sistolik_tansiyon": 120,
        "diyastolik_tansiyon": 78,
        "tahlil_sonuclari": {"wbc": 14500, "crp": 35, "hemoglobin": 12.5},
    },
    {
        # DEGISIKLIK: eski ad "Dolaşım Riski & Anemi Çakışması (K14 → K03)"; yeni K17 kuralıyla karar Sepsis → Yoğun Bakım oldu
        "senaryo_adi": "Sepsis Şüphesi → Yoğun Bakım (K14 + K15 → K17)",
        "hasta_id": "H-103",
        "ad_soyad": "Mehmet Kaya",
        "yas": 59,
        "ates": 38.4,
        "nabiz": 116,
        "agri_seviyesi": 4.0,
        "semptomlar": ["halsizlik"],
        "baslangic_konumu": "Kurye_Koridoru",
        "sistolik_tansiyon": 84,
        "diyastolik_tansiyon": 55,
        "tahlil_sonuclari": {"wbc": 15200, "crp": 42, "hemoglobin": 10.2},
    },
    {
        "senaryo_adi": "Hipotermi & Bradikardi (K07 / K08)",
        "hasta_id": "H-104",
        "ad_soyad": "Zeynep Aksoy",
        "yas": 74,
        "ates": 34.7,
        "nabiz": 48,
        "agri_seviyesi": 4.0,
        "semptomlar": ["bilinc_bulanikligi"],
        "baslangic_konumu": "Acil_Giris",
        "sistolik_tansiyon": 95,
        "diyastolik_tansiyon": 62,
        "tahlil_sonuclari": None,
    },
    {
        "senaryo_adi": "Akut Karın → Ameliyathane (K04 → K20)",
        "hasta_id": "H-105",
        "ad_soyad": "Can Özdemir",
        "yas": 34,
        "ates": 38.7,
        "nabiz": 108,
        "agri_seviyesi": 9.0,
        "semptomlar": ["karin_agrisi"],
        "baslangic_konumu": "Acil_Giris",
        "sistolik_tansiyon": 118,
        "diyastolik_tansiyon": 76,
        "tahlil_sonuclari": {"wbc": 16800, "crp": 60, "hemoglobin": 14.1},
    },
    {
        "senaryo_adi": "Menenjit Şüphesi → Yoğun Bakım (K21)",
        "hasta_id": "H-106",
        "ad_soyad": "Ayşe Kılıç",
        "yas": 22,
        "ates": 39.4,
        "nabiz": 104,
        "agri_seviyesi": 7.0,
        "semptomlar": ["bas_agrisi", "bilinc_bulanikligi"],
        "baslangic_konumu": "Acil_Giris",
        "sistolik_tansiyon": 112,
        "diyastolik_tansiyon": 70,
        "tahlil_sonuclari": None,
    },
    {
        "senaryo_adi": "Düşük Aciliyet → Geç Slot (Modül 3: D)",
        "hasta_id": "H-107",
        "ad_soyad": "Burak Çelik",
        "yas": 28,
        "ates": 36.8,
        "nabiz": 78,
        "agri_seviyesi": 2.0,
        "semptomlar": ["bas_agrisi"],
        "baslangic_konumu": "Acil_Giris",
        "sistolik_tansiyon": 122,
        "diyastolik_tansiyon": 80,
        "tahlil_sonuclari": None,
    },
]


def _json_guvenli_sayi(deger):
    """JSON standardında geçersiz olan inf/nan değerlerini None yapar."""
    if isinstance(deger, float) and not math.isfinite(deger):
        return None
    return deger


def _arama_sonucunu_duzenle(sonuc):
    """Arama motoru çıktısını JSON uyumlu hale getirir."""
    duzenli = dict(sonuc)
    duzenli["toplam_maliyet"] = _json_guvenli_sayi(sonuc.get("toplam_maliyet"))
    return duzenli


class SistemEntegrasyonu:
    """Modül 1-5 arasındaki veri akışını ve ortak çalışmayı yöneten katman."""

    def __init__(self):
        self.hastane = AkilliHastaneOrtami()
        self.hastane.tum_ajanlari_baslat()
        self.navigasyon_ajani = BilgiliAramaAjani(self.hastane)
        self.bulanik_ajani = BulanikTriyajAjani()

    def dugum_gecerli_mi(self, dugum_adi):
        return dugum_adi in self.hastane.hastane_grafi

    def sistem_bilgisini_getir(self):
        """Modül 1 ortam karakterizasyonu, PEAS tabloları ve graf yapısını döndürür."""
        ajanlar = []
        for ajan in self.hastane.aktif_ajanlar.values():
            ajanlar.append({
                "ajan_kodu": ajan.ajan_kodu,
                "ajan_adi": ajan.ajan_adi,
                "hedef_modul": ajan.hedef_modul,
                "peas": ajan.peas.sozluk_olarak_ver(),
            })

        # Modül 2B bilgili arama ajanı PEAS bilgisini de ekleyelim
        ajanlar.append({
            "ajan_kodu": self.navigasyon_ajani.ajan_kodu,
            "ajan_adi": self.navigasyon_ajani.ajan_adi,
            "hedef_modul": self.navigasyon_ajani.hedef_modul,
            "peas": self.navigasyon_ajani.peas.sozluk_olarak_ver(),
        })

        return {
            "ortam_karakteristigi": self.hastane.ortam_karakteristigi,
            "ajanlar": ajanlar,
            "hastane_grafi": self.hastane.hastane_grafi,
            "dugum_koordinatlari": self.hastane.dugum_koordinatlari,
            "bulanik_kumeler": {
                "giris": GIRIS_KUMELERI,
                "cikis": CIKIS_KUMELERI,
            },
            "kural_tabani": KURALLAR,
            "geri_zincirleme_hedefleri": sorgulanabilir_hedefler(),
            "bulanik_kurallar": BULANIK_KURALLAR,
            "moduller": {
                "modul1": "aktif",
                "modul2": "aktif",
                "modul3": "aktif",
                "modul4": "aktif",
                "modul5": "aktif",
            },
        }

    def rastgele_vaka_uret(self):
        """Canlı demo için geçerli sınırlar içinde rastgele acil vaka oluşturur."""
        isimler = ["Ali Vural", "Elif Şahin", "Murat Öztürk", "Selin Yıldız", "Kemal Arslan"]
        semptom_havuzu = [
            "gogus_agrisi",
            "nefes_darligi",
            "oksuruk",
            "halsizlik",
            "karin_agrisi",
            "bas_agrisi",
            "bilinc_bulanikligi",
        ]
        baslangiclar = ["Acil_Giris", "Kurye_Koridoru", "Asansor", "Triyaj_Alani"]

        secili_semptomlar = random.sample(semptom_havuzu, k=random.randint(1, 3))
        return {
            "hasta_id": f"H-{random.randint(200, 999)}",
            "ad_soyad": random.choice(isimler),
            "yas": random.randint(22, 82),
            "ates": round(random.uniform(34.5, 40.2), 1),
            "nabiz": random.randint(46, 138),
            "agri_seviyesi": random.randint(2, 19) * 0.5,
            "semptomlar": secili_semptomlar,
            "baslangic_konumu": random.choice(baslangiclar),
            "sistolik_tansiyon": random.randint(80, 160),
            "diyastolik_tansiyon": random.randint(52, 100),
            "tahlil_sonuclari": {
                "wbc": random.randint(5500, 16500),
                "crp": round(random.uniform(2.0, 48.0), 1),
                "hemoglobin": round(random.uniform(9.5, 15.5), 1),
            },
        }

    def rota_karsilastir(self, baslangic, hedef, secili_algoritma="ASTAR", secili_sezgisel="MNHTN"):
        """Modül 2: Seçilen başlangıç-hedef arasında tüm 8 arama yöntemini kıyaslar."""
        if not self.dugum_gecerli_mi(baslangic) or not self.dugum_gecerli_mi(hedef):
            raise ValueError(f"Geçersiz düğüm seçimi: {baslangic} -> {hedef}")

        ucs_sonuc = _arama_sonucunu_duzenle(
            self.navigasyon_ajani.karar_uret({
                "baslangic": baslangic,
                "hedef": hedef,
                "algoritma": "UCS",
            })
        )
        optimal_maliyet = ucs_sonuc["toplam_maliyet"]

        karsilastirma = []
        secili_sonuc = None

        for ayar in ALGORITMA_KONFIGURASYONLARI:
            istek = {"baslangic": baslangic, "hedef": hedef, **ayar}
            sonuc = _arama_sonucunu_duzenle(self.navigasyon_ajani.karar_uret(istek))
            sonuc["optimal_mi"] = (
                optimal_maliyet is not None and sonuc["toplam_maliyet"] == optimal_maliyet
            )
            karsilastirma.append(sonuc)

            if (
                ayar["algoritma"] == secili_algoritma.upper()
                and ayar["sezgisel"] == secili_sezgisel.upper()
            ):
                secili_sonuc = sonuc

        if secili_sonuc is None:
            secili_sonuc = _arama_sonucunu_duzenle(
                self.navigasyon_ajani.karar_uret({
                    "baslangic": baslangic,
                    "hedef": hedef,
                    "algoritma": secili_algoritma.upper(),
                    "sezgisel": secili_sezgisel.upper(),
                })
            )
            secili_sonuc["optimal_mi"] = (
                optimal_maliyet is not None and secili_sonuc["toplam_maliyet"] == optimal_maliyet
            )

        # Hedefe göre her düğümün h(n) sezgisel ve gerçek maliyet h* tablosu
        sezgisel_tablo = []
        for dugum in self.hastane.hastane_grafi:
            h_m = self.navigasyon_ajani.h_sezgisel(dugum, hedef, "MNHTN")
            h_s = round(self.navigasyon_ajani.h_sezgisel(dugum, hedef, "SLD"), 2)
            h_gercek = self.navigasyon_ajani.karar_uret({
                "baslangic": dugum,
                "hedef": hedef,
                "algoritma": "UCS",
            })["toplam_maliyet"]
            h_gercek_temiz = _json_guvenli_sayi(h_gercek)
            sezgisel_tablo.append({
                "dugum": dugum,
                "manhattan": h_m,
                "sld": h_s,
                "gercek_maliyet": h_gercek_temiz,
                "kabul_edilebilir": (
                    h_gercek_temiz is not None and h_m <= h_gercek_temiz and h_s <= h_gercek_temiz
                ),
            })

        return {
            "baslangic": baslangic,
            "hedef": hedef,
            "optimal_maliyet": optimal_maliyet,
            "secili_sonuc": secili_sonuc,
            "karsilastirma": karsilastirma,
            "sezgisel_tablosu": sezgisel_tablo,
        }

    def navigasyon_genel_ozet(self):
        """Modül 2: Graftaki tüm 56 başlangıç-hedef çifti üzerinde ortalama performansı hesaplar."""
        dugumler = list(self.hastane.hastane_grafi.keys())
        ciftler = [(b, h) for b in dugumler for h in dugumler if b != h]
        optimaller = {
            (b, h): self.navigasyon_ajani.karar_uret({
                "baslangic": b,
                "hedef": h,
                "algoritma": "UCS",
            })["toplam_maliyet"]
            for b, h in ciftler
        }

        ozet = []
        n = len(ciftler)
        for ayar in ALGORITMA_KONFIGURASYONLARI:
            toplam_maliyet = 0.0
            toplam_genis = 0
            toplam_sure = 0.0
            optimal_sayisi = 0
            alg_ad = ""

            for b, h in ciftler:
                s = self.navigasyon_ajani.karar_uret({"baslangic": b, "hedef": h, **ayar})
                alg_ad = s["algoritma"]
                toplam_maliyet += s["toplam_maliyet"]
                toplam_genis += s["genisletilen_dugum_sayisi"]
                toplam_sure += s["islem_suresi_ms"]
                if s["toplam_maliyet"] == optimaller[(b, h)]:
                    optimal_sayisi += 1

            ozet.append({
                "algoritma": alg_ad,
                "ort_maliyet": round(toplam_maliyet / n, 2),
                "ort_genisletilen": round(toplam_genis / n, 2),
                "ort_sure_ms": round(toplam_sure / n, 4),
                "optimal_sayisi": optimal_sayisi,
                "toplam_cift": n,
                "optimal_yuzde": round(100 * optimal_sayisi / n, 1),
            })

        return {"cift_sayisi": n, "ozet": ozet}

    def bulanik_hesapla(self, ates, nabiz, agri_seviyesi):
        """Modül 5: Verilen vital değerler için anlık bulanıklaştırma, Mamdani ve Centroid hesabı."""
        return self.bulanik_ajani.karar_uret({
            "ates": ates,
            "nabiz": nabiz,
            "agri_seviyesi": agri_seviyesi,
        })

    # DEGISIKLIK: 'aciliyet_skoru' parametresi eklendi; eskiden her hasta için sabit SAAT_DEGERLERİ kullanılıyordu
    def kaynak_paylasimi_calistir(self, derinlik=2, aciliyet_skoru=None):
        """
        Modül 3: Belirli derinlikte Minimax ve Alfa-Beta algoritmalarını kıyaslar.
        aciliyet_skoru verilirse (Modül 5) acil servisin slot değerleri hastaya göre hesaplanır;
        verilmezse sabit SAAT_DEGERLERİ kullanılır (Modül 3 sekmesindeki genel analiz).
        """
        degerler = hastaya_gore_slot_degerleri(aciliyet_skoru)
        baslangic = OyunDurumu(tuple(degerler), degerler=degerler)  # DEGISIKLIK: eskiden OyunDurumu(tuple(SAAT_DEGERLERİ))
        mm_hamle, mm_puan, mm_dugum = minimax(baslangic, derinlik)
        ab_hamle, ab_puan, ab_dugum = alfa_beta(baslangic, derinlik)

        budanan = mm_dugum - ab_dugum
        tasarruf_yuzdesi = round((budanan / mm_dugum) * 100, 2) if mm_dugum > 0 else 0.0

        return {
            "derinlik": derinlik,
            "aciliyet_skoru": aciliyet_skoru,
            "slotlar": degerler,  # DEGISIKLIK: eskiden "slotlar": SAAT_DEGERLERİ
            "slot_zamanlari": {slot: bilgi["zaman"] for slot, bilgi in SLOT_BILGISI.items()},
            "minimax": {
                "secilen_slot": mm_hamle,
                "puan": round(mm_puan, 2),  # DEGISIKLIK: ondalıklı değerler için yuvarlandı
                "ziyaret_edilen_dugum": mm_dugum,
            },
            "alfa_beta": {
                "secilen_slot": ab_hamle,
                "puan": round(ab_puan, 2),  # DEGISIKLIK: ondalıklı değerler için yuvarlandı
                "ziyaret_edilen_dugum": ab_dugum,
            },
            "budanan_dugum": budanan,
            "arama_tasarrufu_yuzde": tasarruf_yuzdesi,
            "ayni_karar": mm_hamle == ab_hamle and mm_puan == ab_puan,
        }

    def kaynak_tum_derinlik_analizi(self):
        """Modül 3: Derinlik 1-4 arası tam Minimax ve Alfa-Beta karşılaştırma raporunu üretir."""
        return {
            "slotlar": SAAT_DEGERLERİ,
            "derinlikler": [self.kaynak_paylasimi_calistir(d) for d in [1, 2, 3, 4]],
        }

    def hasta_senaryosu_calistir(
        self,
        hasta_id,
        ad_soyad,
        yas,
        ates,
        nabiz,
        agri_seviyesi,
        semptomlar,
        baslangic_konumu,
        sistolik_tansiyon=None,
        diyastolik_tansiyon=None,
        tahlil_sonuclari=None,
        arama_algoritmasi="ASTAR",
        sezgisel="MNHTN",
        kaynak_derinligi=2,
    ):
        """
        Tek bir hasta vakasını tüm 5 modülden sırasıyla geçirir:
        1) Modül 1: HastaVakasi oluşturma
        2) Modül 5: Bulanık mantık triyaj aciliyet skoru (AJAN-05)
        3) Modül 4: Kural tabanlı çıkarım ve hedef birim belirleme
        4) Modül 2: Hedef birime en uygun rotayı bulma ve algoritmaları kıyaslama
        5) Modül 3: Minimax ve Alfa-Beta ile kaynak slot tahsisi
        """
        if not self.dugum_gecerli_mi(baslangic_konumu):
            raise ValueError(f"Geçersiz başlangıç konumu: {baslangic_konumu}")

        hasta = HastaVakasi(
            hasta_id=hasta_id,
            ad_soyad=ad_soyad,
            yas=yas,
            ates=ates,
            nabiz=nabiz,
            agri_seviyesi=agri_seviyesi,
            semptomlar=semptomlar,
            baslangic_konumu=baslangic_konumu,
        )

        if sistolik_tansiyon is not None:
            hasta.sistolik_tansiyon = sistolik_tansiyon
        if diyastolik_tansiyon is not None:
            hasta.diyastolik_tansiyon = diyastolik_tansiyon
        if tahlil_sonuclari is not None:
            hasta.tahlil_sonuclari = tahlil_sonuclari

        # Modül 5: Bulanık Mantık Triyaj
        modul5_sonuc = self.bulanik_ajani.hasta_degerlendir(hasta)

        # Modül 4: Tıbbi Kural Çıkarımı ve Açıklama
        onermeler = bilgi_tabani_olustur(hasta)["onermeler"]
        modul4_sonuc = cikarim_yap(hasta)
        hedef_birim = modul4_sonuc["karar"]["hedef_birim"]
        olgular = modul4_sonuc["cikarim"]["olgular"]

        adimlar = []
        for adim, kural in zip(
            modul4_sonuc["cikarim"]["iz"],
            modul4_sonuc["cikarim"]["tetiklenen_kurallar"],
        ):
            kosullar = [
                f"{k} ({olgular[KAYNAK[k]]})" if k in KAYNAK else k
                for k in kural["kosullar"]
            ]
            kosullar.extend(kural["semptomlar"])
            cakisma_bilgisi = None
            if len(adim["cakisma_kumesi"]) > 1:
                idler = ", ".join(k["kural_id"] for k in adim["cakisma_kumesi"])
                cakisma_bilgisi = f"{idler} arasından seçildi ({secim_gerekcesi(kural, adim['cakisma_kumesi'])})"

            adimlar.append({
                "tur": adim["tur"],
                "kural_id": kural["kural_id"],
                "kural_adi": kural["kural_adi"],
                "kosullar": kosullar,
                "sonuc": kural["sonuc"],
                "sonuc_tipi": kural["sonuc_tipi"],
                "oncelik": kural["oncelik"],
                "cakisma": cakisma_bilgisi,
            })

        # Modül 2: Seçilen algoritma + aynı başlangıç-hedef için tüm algoritmaların kıyası
        modul2_sonuc = _arama_sonucunu_duzenle(
            self.navigasyon_ajani.hasta_icin_rota_hesapla(
                hasta,
                hedef_birim=hedef_birim,
                algoritma=arama_algoritmasi,
                sezgisel_adi=sezgisel,
            )
        )
        modul2_karsilastirma = self.rota_karsilastir(
            baslangic_konumu,
            hedef_birim,
            secili_algoritma=arama_algoritmasi,
            secili_sezgisel=sezgisel,
        )

        # Modül 3: Kaynak Tahsisi (Minimax & Alfa-Beta)
        # DEGISIKLIK: Modül 5 aciliyet skoru Modül 3'e aktarılıyor (eskiden sadece derinlik veriliyordu)
        modul3_sonuc = self.kaynak_paylasimi_calistir(
            derinlik=kaynak_derinligi,
            aciliyet_skoru=hasta.fuzzy_aciliyet_skoru,
        )
        hasta.kaynak_onayi = {
            "secilen_slot": modul3_sonuc["alfa_beta"]["secilen_slot"],
            "puan": modul3_sonuc["alfa_beta"]["puan"],
            "budanan_dugum": modul3_sonuc["budanan_dugum"],
            "arama_tasarrufu_yuzde": modul3_sonuc["arama_tasarrufu_yuzde"],
        }

        return {
            "hasta": {
                "hasta_id": hasta.hasta_id,
                "ad_soyad": hasta.ad_soyad,
                "yas": hasta.yas,
                "ates": hasta.ates,
                "nabiz": hasta.nabiz,
                "agri_seviyesi": hasta.agri_seviyesi,
                "semptomlar": hasta.semptomlar,
                "baslangic_konumu": hasta.baslangic_konumu,
                "fuzzy_aciliyet_skoru": hasta.fuzzy_aciliyet_skoru,
                "on_tani_ve_hedef_birim": hasta.on_tani_ve_hedef_birim,
                "hesaplanan_rota": hasta.hesaplanan_rota,
                "kaynak_onayi": hasta.kaynak_onayi,
            },
            "modul5_fuzzy": modul5_sonuc,
            "modul4_cikarim": {
                "karar": modul4_sonuc["karar"],
                "aciklama": modul4_sonuc["aciklama"],
                "adimlar": adimlar,
                "onermeler": onermeler,
                "semptomlar": list(hasta.semptomlar),
                "tetiklenen_kurallar": modul4_sonuc["cikarim"]["tetiklenen_kurallar"],
                "iz": modul4_sonuc["cikarim"]["iz"],
            },
            "modul2_navigasyon": modul2_sonuc,
            "modul2_karsilastirma": modul2_karsilastirma["karsilastirma"],
            "modul3_kaynak": modul3_sonuc,
        }

    def geri_zincirleme_sorgula(
        self,
        hedef,
        hasta_id,
        ad_soyad,
        yas,
        ates,
        nabiz,
        agri_seviyesi,
        semptomlar,
        sistolik_tansiyon=None,
        diyastolik_tansiyon=None,
        tahlil_sonuclari=None,
    ):
        """
        Modül 4 (Ek): Hedef odaklı geriye zincirleme.
        "Bu hasta için <hedef> doğru mu?" sorusunu ispat ağacıyla yanıtlar,
        ileri zincirleme ile kural kontrol sayısını karşılaştırır ve
        tüm nihai hedefler sorgulandığında aynı karara varıldığını gösterir.
        """
        hasta = HastaVakasi(
            hasta_id=hasta_id,
            ad_soyad=ad_soyad,
            yas=yas,
            ates=ates,
            nabiz=nabiz,
            agri_seviyesi=agri_seviyesi,
            semptomlar=semptomlar,
            baslangic_konumu="Acil_Giris",
        )
        hasta.sistolik_tansiyon = sistolik_tansiyon
        hasta.diyastolik_tansiyon = diyastolik_tansiyon
        hasta.tahlil_sonuclari = tahlil_sonuclari

        # Canlı demodaki sırayla aynı: önce Modül 5 skoru, sonra Modül 4
        self.bulanik_ajani.hasta_degerlendir(hasta)

        sorgu = hedef_sorgula(hasta, hedef)
        geri_karar = geri_zincirleme_ile_karar(hasta)
        ileri_karar = cikarim_yap(hasta)["karar"]

        sorgu["tum_nihai_hedefler"] = geri_karar
        sorgu["ileri_zincirleme_karari"] = ileri_karar
        sorgu["kararlar_tutarli"] = (
            geri_karar["karar"]["kural_id"] == ileri_karar["kural_id"]
            and geri_karar["karar"]["hedef_birim"] == ileri_karar["hedef_birim"]
        )
        return sorgu


if __name__ == "__main__":
    sistem = SistemEntegrasyonu()
    s = HAZIR_SENARYOLAR[0]
    ornek = sistem.hasta_senaryosu_calistir(
        hasta_id=s["hasta_id"],
        ad_soyad=s["ad_soyad"],
        yas=s["yas"],
        ates=s["ates"],
        nabiz=s["nabiz"],
        agri_seviyesi=s["agri_seviyesi"],
        semptomlar=s["semptomlar"],
        baslangic_konumu=s["baslangic_konumu"],
        sistolik_tansiyon=s["sistolik_tansiyon"],
        diyastolik_tansiyon=s["diyastolik_tansiyon"],
        tahlil_sonuclari=s["tahlil_sonuclari"],
    )
    print("Modül 5 (Fuzzy) :", ornek["hasta"]["fuzzy_aciliyet_skoru"], ornek["modul5_fuzzy"]["triyaj"]["seviye"])
    print("Modül 4 (Tanı)  :", ornek["modul4_cikarim"]["karar"])
    print("Modül 2 (Rota)  :", ornek["hasta"]["hesaplanan_rota"])
    print("Modül 3 (Kaynak):", ornek["hasta"]["kaynak_onayi"])
