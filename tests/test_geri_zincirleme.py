# -*- coding: utf-8 -*-
"""
ISE 315 - Modül 4 (Ek): Geriye Doğru Zincirleme Test Paketi
Çalıştırma: python -m unittest discover -s tests -v
"""

import json
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import HTTPException

from app import GeriZincirlemeIstegi, geri_zincirleme
from entegrasyon import HAZIR_SENARYOLAR, SistemEntegrasyonu
from modul1_ajan_peas import HastaVakasi
from modul4_bilgi_tabani import KURALLAR
from modul4_cikarim_motoru import cikarim_yap
from modul4_geri_zincirleme import (
    geri_zincirleme_ile_karar,
    hedef_sorgula,
    sorgulanabilir_hedefler,
)


def hasta_olustur(yas, ates, nabiz, agri, semptomlar,
                  sistolik=None, tahlil=None, hasta_id="T-1"):
    hasta = HastaVakasi(hasta_id, "Test", yas, ates, nabiz, agri,
                        semptomlar, "Acil_Giris")
    hasta.sistolik_tansiyon = sistolik
    hasta.tahlil_sonuclari = tahlil
    return hasta


class TestGeriZincirlemeCekirdek(unittest.TestCase):

    def test_cok_seviyeli_zincir_kanitlanir(self):
        # K12 <- K11 <- K01 zinciri hedeften geriye kanıtlanmalı
        hasta = hasta_olustur(70, 39, 110, 5, ["oksuruk"])
        sonuc = hedef_sorgula(hasta, "oncelikli_enfeksiyon_degerlendirmesi")

        self.assertIs(sonuc["sonuc"], True)
        self.assertEqual(sonuc["karsilastirma"]["geri_denenen_kurallar"],
                         ["K12", "K11", "K01"])
        agac = sonuc["ispat_agaci"]
        self.assertEqual(agac["kural_id"], "K12")
        self.assertEqual(agac["alt_hedefler"][0]["kural_id"], "K11")

    def test_yanlis_kosulda_budama(self):
        # Ateş yoksa K01'in ilk koşulu yanlış: öksürük ve üst seviyedeki
        # kalan koşullar hiç kontrol edilmemeli
        hasta = hasta_olustur(70, 36.8, 120, 2, ["oksuruk"])
        sonuc = hedef_sorgula(hasta, "oncelikli_enfeksiyon_degerlendirmesi")

        self.assertIs(sonuc["sonuc"], False)
        agac = sonuc["ispat_agaci"]
        self.assertEqual(agac["denemeler"][0]["budanan_kosullar"], ["ileri_yas"])
        self.assertIn("budandi", "\n".join(sonuc["aciklama"]))

    def test_eksik_veri_bilinmiyor(self):
        # Tahlil girilmemişse enflamasyon hedefi kanıtlanamaz ama
        # yanlış da denemez: üç değerli mantık -> None
        hasta = hasta_olustur(60, 38.5, 115, 4, ["halsizlik"])
        sonuc = hedef_sorgula(hasta, "enflamasyon_riski")
        self.assertIsNone(sonuc["sonuc"])
        self.assertEqual(sonuc["sonuc_metni"], "BILINMIYOR")

    def test_geri_zincirleme_daha_az_kural_kontrol_eder(self):
        hasta = hasta_olustur(55, 36.8, 120, 8, ["gogus_agrisi", "nefes_darligi"])
        k = hedef_sorgula(hasta, "kardiyak_risk_suphesi")["karsilastirma"]
        self.assertEqual(k["geri_kontrol_edilen_kural"], 2)
        self.assertLess(k["geri_kontrol_edilen_kural"], k["ileri_kontrol_edilen_kural"])
        self.assertTrue(k["ileri_sonucu_ayni"])

    def test_onerme_dogrudan_sorgulanabilir(self):
        hasta = hasta_olustur(70, 36.8, 80, 2, [])
        sonuc = hedef_sorgula(hasta, "ileri_yas")
        self.assertIs(sonuc["sonuc"], True)
        self.assertEqual(sonuc["karsilastirma"]["geri_kontrol_edilen_kural"], 0)

    def test_bilinmeyen_hedef_hatasi(self):
        hasta = hasta_olustur(40, 37, 80, 2, [])
        with self.assertRaises(ValueError):
            hedef_sorgula(hasta, "olmayan_hedef")

    def test_hedef_listesi_tum_kurallari_kapsar(self):
        hedefler = sorgulanabilir_hedefler()
        self.assertEqual(len(hedefler), len(KURALLAR))
        self.assertEqual({h["hedef"] for h in hedefler},
                         {k["sonuc_olgusu"] for k in KURALLAR})


class TestIleriGeriTutarlilik(unittest.TestCase):

    def karar_esit_mi(self, hasta):
        geri = geri_zincirleme_ile_karar(hasta)["karar"]
        ileri = cikarim_yap(hasta)["karar"]
        self.assertEqual(geri["kural_id"], ileri["kural_id"])
        self.assertEqual(geri["hedef_birim"], ileri["hedef_birim"])

    def test_hazir_senaryolarda_ayni_karar(self):
        for s in HAZIR_SENARYOLAR:
            with self.subTest(senaryo=s["senaryo_adi"]):
                hasta = hasta_olustur(s["yas"], s["ates"], s["nabiz"],
                                      s["agri_seviyesi"], s["semptomlar"],
                                      s["sistolik_tansiyon"], s["tahlil_sonuclari"],
                                      s["hasta_id"])
                self.karar_esit_mi(hasta)

    def test_200_rastgele_vakada_ayni_karar(self):
        random.seed(315)
        sistem = SistemEntegrasyonu()
        for i in range(200):
            v = sistem.rastgele_vaka_uret()
            # Tahlillerin bir kısmını boş bırakarak eksik veri durumunu da dene
            tahlil = v["tahlil_sonuclari"] if i % 2 == 0 else None
            hasta = hasta_olustur(v["yas"], v["ates"], v["nabiz"],
                                  v["agri_seviyesi"], v["semptomlar"],
                                  v["sistolik_tansiyon"], tahlil, v["hasta_id"])
            with self.subTest(vaka=i):
                self.karar_esit_mi(hasta)


class TestGeriZincirlemeAPI(unittest.TestCase):

    def test_api_ucu_ve_json_uyumu(self):
        s = HAZIR_SENARYOLAR[0]
        yanit = geri_zincirleme(GeriZincirlemeIstegi(
            hedef="kardiyak_risk_suphesi",
            yas=s["yas"], ates=s["ates"], nabiz=s["nabiz"],
            agri_seviyesi=s["agri_seviyesi"], semptomlar=s["semptomlar"],
            sistolik_tansiyon=s["sistolik_tansiyon"],
        ))
        self.assertIs(yanit["sonuc"], True)
        self.assertTrue(yanit["kararlar_tutarli"])
        json.dumps(yanit, allow_nan=False)

    def test_api_gecersiz_hedef_400(self):
        with self.assertRaises(HTTPException) as ctx:
            geri_zincirleme(GeriZincirlemeIstegi(
                hedef="olmayan_hedef", yas=40, ates=37, nabiz=80, agri_seviyesi=2,
            ))
        self.assertEqual(ctx.exception.status_code, 400)


if __name__ == "__main__":
    unittest.main()
