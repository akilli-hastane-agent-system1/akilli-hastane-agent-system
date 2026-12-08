# -*- coding: utf-8 -*-
"""
ISE 315 - Grup ici feedback duzeltmelerinin test paketi
  - Modul 4: Yogun bakim / ameliyathane kurallari, bas agrisi ve bilinc bulanikligi
  - Modul 4: Ciddi vital bulgularin standart muayeneye dusmemesi
  - Modul 3: Kaynak oyununun hastanin aciliyetine gore degismesi
  - Modul 4-5: Bulanik triyaj ile kural tabani arasinda celiski olmamasi
Calistirma: python -m unittest discover -s tests -v
"""

import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from entegrasyon import HAZIR_SENARYOLAR, SistemEntegrasyonu
from modul1_ajan_peas import HastaVakasi
from modul3_alfa_beta import alfa_beta
from modul3_hasta_slot_degerleri import hastaya_gore_slot_degerleri
from modul3_minimax_algoritmasi import OyunDurumu, SAAT_DEGERLERİ, minimax
from modul4_bilgi_tabani import KURALLAR
from modul4_cikarim_motoru import cikarim_yap
from modul4_geri_zincirleme import hedef_sorgula


def hasta_olustur(yas, ates, nabiz, agri, semptomlar, sistolik=None, tahlil=None,
                  fuzzy=None):
    hasta = HastaVakasi("F-1", "Test", yas, ates, nabiz, agri, semptomlar, "Acil_Giris")
    hasta.sistolik_tansiyon = sistolik
    hasta.tahlil_sonuclari = tahlil
    hasta.fuzzy_aciliyet_skoru = fuzzy
    return hasta


def senaryo_calistir(sistem, senaryo):
    veri = {k: v for k, v in senaryo.items() if k != "senaryo_adi"}
    return sistem.hasta_senaryosu_calistir(**veri)


class TestModul4KuralTabaniKapsami(unittest.TestCase):

    def test_yogun_bakim_ve_ameliyathane_kurallari_var(self):
        birimler = {k["hedef_birim"] for k in KURALLAR}
        self.assertIn("Yogun_Bakim", birimler)
        self.assertIn("Ameliyathane_Kat2", birimler)

    def test_tum_arayuz_semptomlari_bir_kurala_bagli(self):
        arayuz_semptomlari = {"gogus_agrisi", "nefes_darligi", "oksuruk", "halsizlik",
                              "karin_agrisi", "bas_agrisi", "bilinc_bulanikligi"}
        kural_semptomlari = {s for k in KURALLAR for s in k["semptomlar"]}
        self.assertEqual(arayuz_semptomlari - kural_semptomlari, set())

    def test_sepsis_yogun_bakima_gider(self):
        hasta = hasta_olustur(59, 38.4, 116, 4, ["halsizlik"], sistolik=84,
                              tahlil={"wbc": 15200, "crp": 42, "hemoglobin": 10.2})
        karar = cikarim_yap(hasta)["karar"]
        self.assertEqual(karar["kural_id"], "K17")
        self.assertEqual(karar["hedef_birim"], "Yogun_Bakim")

    def test_akut_karin_ameliyathaneye_gider(self):
        hasta = hasta_olustur(34, 38.7, 108, 9, ["karin_agrisi"], sistolik=118,
                              tahlil={"wbc": 16800, "crp": 60})
        sonuc = cikarim_yap(hasta)
        self.assertEqual(sonuc["karar"]["kural_id"], "K20")
        self.assertEqual(sonuc["karar"]["hedef_birim"], "Ameliyathane_Kat2")
        # Cok seviyeli zincir: K04 -> K20
        idler = [k["kural_id"] for k in sonuc["cikarim"]["tetiklenen_kurallar"]]
        self.assertLess(idler.index("K04"), idler.index("K20"))

    def test_menenjit_bas_agrisi_ve_bilinc_bulanikligi_kullanir(self):
        hasta = hasta_olustur(22, 39.4, 104, 7, ["bas_agrisi", "bilinc_bulanikligi"])
        karar = cikarim_yap(hasta)["karar"]
        self.assertEqual(karar["kural_id"], "K21")
        self.assertEqual(karar["hedef_birim"], "Yogun_Bakim")

    def test_bilinc_bulanikligi_tek_basina_sonucu_etkiler(self):
        normal = cikarim_yap(hasta_olustur(40, 36.8, 80, 2, []))["karar"]
        bilinc = cikarim_yap(hasta_olustur(40, 36.8, 80, 2, ["bilinc_bulanikligi"]))["karar"]
        self.assertEqual(normal["hedef_birim"], "Muayene_Kat_1")
        self.assertEqual(bilinc["kural_id"], "K23")
        self.assertEqual(bilinc["hedef_birim"], "Triyaj_Alani")

    def test_bas_agrisi_ve_cok_yuksek_tansiyon(self):
        karar = cikarim_yap(hasta_olustur(60, 36.9, 85, 6, ["bas_agrisi"], sistolik=195))["karar"]
        self.assertEqual(karar["kural_id"], "K22")

    def test_tek_basina_kritik_vitaller_muayeneye_dusmez(self):
        vakalar = [
            hasta_olustur(50, 36.8, 80, 2, [], sistolik=75),   # hipotansiyon
            hasta_olustur(50, 36.8, 42, 2, []),                # ciddi bradikardi
            hasta_olustur(50, 36.8, 145, 2, []),               # ciddi tasikardi
        ]
        for hasta in vakalar:
            with self.subTest(nabiz=hasta.nabiz, sistolik=hasta.sistolik_tansiyon):
                karar = cikarim_yap(hasta)["karar"]
                self.assertIsNotNone(karar["kural_id"])
                self.assertNotEqual(karar["hedef_birim"], "Muayene_Kat_1")

    def test_sepsis_iki_alternatif_kural_geri_zincirleme(self):
        # Sepsis iki kuralla (K17 laboratuvar, K18 solunum) kanitlanabilir.
        # Laboratuvar yokken geri zincirleme K17'yi dener, olmazsa K18'e gecer.
        hasta = hasta_olustur(60, 39.0, 120, 3, ["oksuruk"], sistolik=82)
        sonuc = hedef_sorgula(hasta, "sepsis_suphesi")
        self.assertIs(sonuc["sonuc"], True)
        denenen = [d["kural_id"] for d in sonuc["ispat_agaci"]["denemeler"]]
        self.assertEqual(denenen, ["K17", "K18"])


class TestModul3HastayaGoreKaynak(unittest.TestCase):

    def test_aciliyete_gore_farkli_slot(self):
        beklenen = {15: "D", 45: "C", 65: "B", 90: "A"}
        for skor, slot in beklenen.items():
            with self.subTest(skor=skor):
                degerler = hastaya_gore_slot_degerleri(skor)
                hamle, _, _ = alfa_beta(OyunDurumu(tuple(degerler), degerler=degerler), 2)
                self.assertEqual(hamle, slot)

    def test_minimax_alfa_beta_esitligi_hasta_degerleriyle(self):
        for skor in [0, 15, 45, 65, 90, 100]:
            degerler = hastaya_gore_slot_degerleri(skor)
            for derinlik in [1, 2, 3, 4]:
                with self.subTest(skor=skor, derinlik=derinlik):
                    durum = OyunDurumu(tuple(degerler), degerler=degerler)
                    mm = minimax(durum, derinlik)
                    ab = alfa_beta(durum, derinlik)
                    self.assertEqual(mm[0], ab[0])
                    self.assertEqual(mm[1], ab[1])
                    self.assertLessEqual(ab[2], mm[2])

    def test_canli_demoda_hastaya_gore_sonuc_degisir(self):
        sistem = SistemEntegrasyonu()
        sonuclar = set()
        for senaryo in HAZIR_SENARYOLAR:
            m3 = senaryo_calistir(sistem, senaryo)["modul3_kaynak"]
            sonuclar.add((m3["alfa_beta"]["secilen_slot"], m3["alfa_beta"]["puan"],
                          m3["budanan_dugum"]))
        self.assertGreater(len({s[0] for s in sonuclar}), 1)   # farkli slot
        self.assertGreater(len({s[2] for s in sonuclar}), 1)   # farkli budama

    def test_genel_analiz_eski_sabit_degerleri_korur(self):
        # Modul 3 sekmesindeki genel analiz (hasta yok) degismemeli
        self.assertEqual(hastaya_gore_slot_degerleri(None), SAAT_DEGERLERİ)
        sonuc = SistemEntegrasyonu().kaynak_paylasimi_calistir(2)
        self.assertEqual(sonuc["alfa_beta"]["secilen_slot"], "A")
        self.assertEqual(sonuc["alfa_beta"]["puan"], 3)
        self.assertEqual(sonuc["budanan_dugum"], 6)

    def test_gecersiz_aciliyet_skoru(self):
        with self.assertRaises(ValueError):
            hastaya_gore_slot_degerleri(150)


class TestModul4Modul5Tutarliligi(unittest.TestCase):

    def test_ozel_teshis_bulanik_kurali_ezer(self):
        # Bulanik kritik olsa da daha bilgilendirici K12 teshisi secilmeli
        hasta = hasta_olustur(72, 39.2, 112, 5, ["oksuruk"], fuzzy=91.2)
        self.assertEqual(cikarim_yap(hasta)["karar"]["kural_id"], "K12")

    def test_bulanik_kritik_kural_tabanina_yansir(self):
        hasta = hasta_olustur(45, 37.2, 95, 3, [], fuzzy=91.8)
        sonuc = cikarim_yap(hasta)
        self.assertEqual(sonuc["karar"]["kural_id"], "K26")
        self.assertTrue(any("fuzzy_aciliyet_skoru = 91.8" in s for s in sonuc["aciklama"]))

    def test_1000_rastgele_vakada_celiski_yok(self):
        random.seed(315)
        sistem = SistemEntegrasyonu()
        for i in range(1000):
            vaka = sistem.rastgele_vaka_uret()
            sonuc = sistem.hasta_senaryosu_calistir(**vaka)
            seviye = sonuc["modul5_fuzzy"]["triyaj"]["seviye"]
            karar = sonuc["modul4_cikarim"]["karar"]
            if seviye in ("Kritik", "Yüksek"):
                with self.subTest(vaka=i, seviye=seviye):
                    self.assertIsNotNone(karar["kural_id"])
                    self.assertNotEqual(karar["hedef_birim"], "Muayene_Kat_1")
                    # Muayeneye giden kurallarin en yuksek onceligi 55'tir
                    self.assertGreater(karar["oncelik"], 55)


if __name__ == "__main__":
    unittest.main()
