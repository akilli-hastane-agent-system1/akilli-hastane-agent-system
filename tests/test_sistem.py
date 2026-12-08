# -*- coding: utf-8 -*-
"""
ISE 315 - Akıllı Hastane ve Otonom Acil Müdahale Sistemi
Modül 1-5 ve Entegrasyon / API Test Paketi (Rol 10: Entegrasyon & Test Sorumlusu)
"""

import json
import unittest

from fastapi import HTTPException

from app import (
    BulanikHesapIstegi,
    HastaAnalizIstegi,
    RotaKarsilastirIstegi,
    ana_sayfa,
    bulanik_hesapla,
    hasta_analiz,
    hazir_senaryolar,
    kaynak_analiz,
    navigasyon_ozet,
    rastgele_vaka,
    rota_karsilastir,
    saglik_kontrolu,
    sistem_bilgisi,
)
from entegrasyon import HAZIR_SENARYOLAR, SistemEntegrasyonu
from modul1_ajan_peas import AkilliHastaneOrtami, HastaVakasi
from modul3_alfa_beta import alfa_beta
from modul3_minimax_algoritmasi import OyunDurumu, SAAT_DEGERLERİ, minimax
from modul4_bilgi_tabani import cakisma_coz
from modul4_cikarim_motoru import cikarim_yap
from modul5_1_uyelik_fonksiyonlari import ucgen_uyelik, yamuk_uyelik
from modul5_3_durulastirma import triyaj_siniflandir
from modul5_4_bulanik_triyaj_ajani import BulanikTriyajAjani


class TestModul1Altyapi(unittest.TestCase):
    def test_ortam_graf_ve_ajanlar(self):
        ortam = AkilliHastaneOrtami()
        ortam.tum_ajanlari_baslat()

        self.assertEqual(len(ortam.hastane_grafi), 8)
        self.assertEqual(len(ortam.dugum_koordinatlari), 8)
        self.assertEqual(len(ortam.ortam_karakteristigi), 5)
        self.assertEqual(len(ortam.aktif_ajanlar), 5)

        # Yönsüz graf simetri kontrolü
        for u, komsular in ortam.hastane_grafi.items():
            for v, maliyet in komsular.items():
                self.assertIn(u, ortam.hastane_grafi[v])
                self.assertEqual(ortam.hastane_grafi[v][u], maliyet)


class TestModul2Navigasyon(unittest.TestCase):
    def setUp(self):
        self.sistem = SistemEntegrasyonu()

    def test_tum_algoritmalar_ve_a_star_optimalligi(self):
        sonuc = self.sistem.rota_karsilastir("Acil_Giris", "Ameliyathane_Kat2")
        self.assertEqual(sonuc["optimal_maliyet"], 28)
        self.assertEqual(len(sonuc["karsilastirma"]), 8)

        alg_harita = {s["algoritma"]: s for s in sonuc["karsilastirma"]}
        self.assertEqual(alg_harita["UCS"]["toplam_maliyet"], 28)
        self.assertEqual(alg_harita["A*(MNHTN)"]["toplam_maliyet"], 28)
        self.assertEqual(alg_harita["A*(SLD)"]["toplam_maliyet"], 28)

    def test_56_cift_genel_ozet(self):
        ozet = self.sistem.navigasyon_genel_ozet()
        self.assertEqual(ozet["cift_sayisi"], 56)
        alg_harita = {s["algoritma"]: s for s in ozet["ozet"]}
        self.assertEqual(alg_harita["UCS"]["optimal_sayisi"], 56)
        self.assertEqual(alg_harita["A*(MNHTN)"]["optimal_sayisi"], 56)
        self.assertEqual(alg_harita["A*(SLD)"]["optimal_sayisi"], 56)
        # A* UCS'den ortalama olarak daha az düğüm genişletmelidir
        self.assertLess(alg_harita["A*(MNHTN)"]["ort_genisletilen"], alg_harita["UCS"]["ort_genisletilen"])

    def test_gecersiz_dugum_hatasi(self):
        with self.assertRaises(ValueError):
            self.sistem.rota_karsilastir("Olmayan_Yer", "Triyaj_Alani")


class TestModul3RekabetciArama(unittest.TestCase):
    def test_minimax_ve_alfa_beta_esitlik_ve_budama(self):
        for derinlik in [1, 2, 3, 4]:
            baslangic = OyunDurumu(tuple(SAAT_DEGERLERİ))
            mm_h, mm_p, mm_d = minimax(baslangic, derinlik)
            ab_h, ab_p, ab_d = alfa_beta(baslangic, derinlik)

            self.assertEqual(mm_h, ab_h)
            self.assertEqual(mm_p, ab_p)
            self.assertLessEqual(ab_d, mm_d)
            if derinlik >= 2:
                self.assertLess(ab_d, mm_d)


class TestModul4Cikarim(unittest.TestCase):
    def test_cok_seviyeli_enfeksiyon_zinciri(self):
        hasta = HastaVakasi("H-T1", "Test", 72, 39.2, 112, 5, ["oksuruk"], "Acil_Giris")
        sonuc = cikarim_yap(hasta)
        self.assertEqual(sonuc["karar"]["kural_id"], "K12")
        self.assertEqual(sonuc["karar"]["hedef_birim"], "Triyaj_Alani")
        self.assertTrue(any("Tur" in satir for satir in sonuc["aciklama"]))

    def test_cakisma_ozgulluk_cozumu(self):
        hasta = HastaVakasi("H-T2", "Test", 50, 37.0, 120, 6, ["gogus_agrisi", "nefes_darligi"], "Acil_Giris")
        hasta.sistolik_tansiyon = 80
        sonuc = cikarim_yap(hasta)
        # DEGISIKLIK: eskiden sadece karar == "K02" kontrol ediliyordu. Yeni K19 kurali
        # (kardiyak risk + dusuk tansiyon) nihai karari degistirdigi icin K02-K03
        # ozgulluk kontrolu cakisma_coz ile ayrica yapiliyor.
        tetiklenenler = sonuc["cikarim"]["tetiklenen_kurallar"]
        idler = {k["kural_id"] for k in tetiklenenler}
        self.assertTrue({"K02", "K03"} <= idler)

        # K02 ve K03 oncelik=100, K02 daha ozgul (2 kosul) oldugu icin kazanmali
        esitler = [k for k in tetiklenenler if k["kural_id"] in ("K02", "K03")]
        self.assertEqual(cakisma_coz(esitler)["kural_id"], "K02")

        # Kardiyak risk + dusuk tansiyon: oncelik 110 olan K19 nihai karar olur
        self.assertEqual(sonuc["karar"]["kural_id"], "K19")
        self.assertEqual(sonuc["karar"]["hedef_birim"], "Yogun_Bakim")

    def test_hatali_agri_seviyesi(self):
        hasta = HastaVakasi("H-T3", "Test", 40, 37.0, 80, 15, [], "Acil_Giris")
        with self.assertRaises(ValueError):
            cikarim_yap(hasta)


class TestModul5BulanikTriyaj(unittest.TestCase):
    def test_uyelik_fonksiyonlari_ve_siniflandirma(self):
        self.assertEqual(ucgen_uyelik(38.0, 37.2, 38.0, 38.8), 1.0)
        self.assertEqual(ucgen_uyelik(37.0, 37.2, 38.0, 38.8), 0.0)
        self.assertEqual(yamuk_uyelik(36.5, 35.5, 36.2, 37.0, 37.6), 1.0)

        self.assertEqual(triyaj_siniflandir(85.0)["renk_kodu"], "Kırmızı")
        self.assertEqual(triyaj_siniflandir(65.0)["renk_kodu"], "Turuncu")
        self.assertEqual(triyaj_siniflandir(45.0)["renk_kodu"], "Sarı")
        self.assertEqual(triyaj_siniflandir(15.0)["renk_kodu"], "Yeşil")

    def test_kritik_ve_normal_vaka_farki(self):
        ajan = BulanikTriyajAjani()
        normal = HastaVakasi("H-N", "Normal", 28, 36.6, 75, 1, [], "Acil_Giris")
        kritik = HastaVakasi("H-K", "Kritik", 68, 39.8, 132, 9, ["nefes_darligi"], "Acil_Giris")

        s_normal = ajan.hasta_degerlendir(normal)
        s_kritik = ajan.hasta_degerlendir(kritik)

        self.assertIsNotNone(normal.fuzzy_aciliyet_skoru)
        self.assertIsNotNone(kritik.fuzzy_aciliyet_skoru)
        self.assertLess(s_normal["aciliyet_skoru"], 30.0)
        self.assertGreaterEqual(s_kritik["aciliyet_skoru"], 80.0)


class TestUctanUcaEntegrasyonVeAPI(unittest.TestCase):
    def setUp(self):
        self.sistem = SistemEntegrasyonu()

    def test_hazir_senaryolarin_tamami_ve_json_uyumu(self):
        for s in HAZIR_SENARYOLAR:
            sonuc = self.sistem.hasta_senaryosu_calistir(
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
            hasta = sonuc["hasta"]
            self.assertIsNotNone(hasta["fuzzy_aciliyet_skoru"])
            self.assertIsNotNone(hasta["on_tani_ve_hedef_birim"])
            self.assertIsNotNone(hasta["hesaplanan_rota"])
            self.assertIsNotNone(hasta["kaynak_onayi"])

            # FastAPI JSON dönüşümünün NaN/Inf içermediğini doğrula
            json.dumps(sonuc, allow_nan=False)

    def test_rastgele_vaka_akisi(self):
        for _ in range(10):
            vaka = self.sistem.rastgele_vaka_uret()
            # Ağrı 0.5 adımına uyumlu ve 0-10 aralığında olmalı
            self.assertEqual((vaka["agri_seviyesi"] * 2) % 1, 0)
            sonuc = self.sistem.hasta_senaryosu_calistir(**vaka)
            self.assertGreater(len(sonuc["hasta"]["hesaplanan_rota"]), 0)

    def test_ayni_dugum_baslangic_hedef(self):
        sonuc = self.sistem.hasta_senaryosu_calistir(
            hasta_id="H-AYNI",
            ad_soyad="Aynı Düğüm Testi",
            yas=60,
            ates=39.0,
            nabiz=115,
            agri_seviyesi=6.3,
            semptomlar=["gogus_agrisi", "nefes_darligi"],
            baslangic_konumu="Triyaj_Alani",
        )
        self.assertEqual(sonuc["hasta"]["hesaplanan_rota"], ["Triyaj_Alani"])
        self.assertEqual(sonuc["modul2_navigasyon"]["toplam_maliyet"], 0)

    def test_fastapi_uc_noktalari(self):
        self.assertTrue(ana_sayfa().path.endswith("index.html"))
        self.assertEqual(saglik_kontrolu()["aktif_moduller"], [1, 2, 3, 4, 5])
        bilgi = sistem_bilgisi()
        self.assertIn("ortam_karakteristigi", bilgi)
        self.assertEqual(len(bilgi["kural_tabani"]), 27)  # DEGISIKLIK: 15 -> 27 (K16-K27 eklendi)
        self.assertEqual(len(bilgi["bulanik_kurallar"]), 36)
        self.assertEqual(len(hazir_senaryolar()["senaryolar"]), 7)  # DEGISIKLIK: 4 -> 7 (3 yeni senaryo)
        self.assertIn("hasta_id", rastgele_vaka())

        analiz = hasta_analiz(
            HastaAnalizIstegi(
                yas=64,
                ates=38.6,
                nabiz=118,
                agri_seviyesi=8,
                semptomlar=["gogus_agrisi", "nefes_darligi"],
            )
        )
        self.assertEqual(analiz["modul4_cikarim"]["karar"]["kural_id"], "K02")
        self.assertGreater(len(analiz["modul4_cikarim"]["adimlar"]), 0)
        self.assertIn("onermeler", analiz["modul4_cikarim"])

        bulanik = bulanik_hesapla(BulanikHesapIstegi(ates=38.6, nabiz=118, agri_seviyesi=8.0))
        self.assertGreater(bulanik["aciliyet_skoru"], 80.0)

        rota = rota_karsilastir(
            RotaKarsilastirIstegi(baslangic="Acil_Giris", hedef="Ameliyathane_Kat2")
        )
        self.assertEqual(rota["optimal_maliyet"], 28)

        ozet = navigasyon_ozet()
        self.assertEqual(ozet["cift_sayisi"], 56)

        kaynak = kaynak_analiz()
        self.assertEqual(len(kaynak["derinlikler"]), 4)

    def test_fastapi_gecersiz_konum_400(self):
        with self.assertRaises(HTTPException) as ctx:
            hasta_analiz(
                HastaAnalizIstegi(
                    yas=40,
                    ates=37.0,
                    nabiz=80,
                    agri_seviyesi=2,
                    baslangic_konumu="Gecersiz_Birim",
                )
            )
        self.assertEqual(ctx.exception.status_code, 400)


if __name__ == "__main__":
    unittest.main()
