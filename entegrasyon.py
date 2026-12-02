# -*- coding: utf-8 -*-
"""
ISE 315 - Akıllı Hastane ve Otonom Acil Müdahale Sistemi
Modüller Arası Entegrasyon Katmanı (Rol 10: GUI & Entegrasyon / Test)

Mevcut aktif modülleri (Modül 1, 2, 3, 4) gerçek motorları üzerinden birbirine bağlar.
Modül 5 (Bulanık Mantık) henüz repoya eklenmediği için sahte veri üretmez, hazır olduğunda bağlanacaktır.
"""

from modul1_ajan_peas import AkilliHastaneOrtami, HastaVakasi
from modul2b_1_bilgili_ortak import BilgiliAramaAjani
import modul2b_2_a_yildiz  # noqa: F401 - A* algoritmasını otomatik kaydeder
import modul2b_3_greedy  # noqa: F401 - Greedy algoritmasını otomatik kaydeder
from modul3_minimax_algoritmasi import OyunDurumu, SAAT_DEGERLERİ, minimax
from modul3_alfa_beta import alfa_beta
from modul4_cikarim_motoru import cikarim_yap


class SistemEntegrasyonu:
    """Modül 1-4 arasındaki veri akışını ve ortak çalışmayı yöneten katman."""

    def __init__(self):
        self.hastane = AkilliHastaneOrtami()
        self.hastane.tum_ajanlari_baslat()
        self.navigasyon_ajani = BilgiliAramaAjani(self.hastane)

    def sistem_bilgisini_getir(self):
        """Modül 1'deki ortam karakterizasyonu, PEAS tabloları ve graf yapısını döndürür."""
        ajanlar = []
        for ajan in self.hastane.aktif_ajanlar.values():
            ajanlar.append({
                "ajan_kodu": ajan.ajan_kodu,
                "ajan_adi": ajan.ajan_adi,
                "hedef_modul": ajan.hedef_modul,
                "peas": ajan.peas.sozluk_olarak_ver(),
            })

        return {
            "ortam_karakteristigi": self.hastane.ortam_karakteristigi,
            "ajanlar": ajanlar,
            "hastane_grafi": self.hastane.hastane_grafi,
            "dugum_koordinatlari": self.hastane.dugum_koordinatlari,
            "moduller": {
                "modul1": "aktif",
                "modul2": "aktif",
                "modul3": "aktif",
                "modul4": "aktif",
                "modul5": "bekleniyor",
            },
        }

    def kaynak_paylasimi_calistir(self, derinlik=2):
        """Modül 3 Minimax ve Alfa-Beta algoritmalarını gerçek oyun ağacı üzerinde çalıştırır."""
        baslangic = OyunDurumu(tuple(SAAT_DEGERLERİ))
        mm_hamle, mm_puan, mm_dugum = minimax(baslangic, derinlik)
        ab_hamle, ab_puan, ab_dugum = alfa_beta(baslangic, derinlik)

        budanan = mm_dugum - ab_dugum
        tasarruf_yuzdesi = round((budanan / mm_dugum) * 100, 2) if mm_dugum > 0 else 0.0

        return {
            "derinlik": derinlik,
            "slotlar": SAAT_DEGERLERİ,
            "minimax": {
                "secilen_slot": mm_hamle,
                "puan": mm_puan,
                "ziyaret_edilen_dugum": mm_dugum,
            },
            "alfa_beta": {
                "secilen_slot": ab_hamle,
                "puan": ab_puan,
                "ziyaret_edilen_dugum": ab_dugum,
            },
            "budanan_dugum": budanan,
            "arama_tasarrufu_yuzde": tasarruf_yuzdesi,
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
        Tek bir hasta vakasını mevcut aktif modüllerden sırasıyla geçirir:
        1) Modül 1: HastaVakasi oluşturma
        2) Modül 5: Henüz repoda olmadığı için None bırakılır (bekleniyor)
        3) Modül 4: Kural tabanlı çıkarım ve hedef birim belirleme
        4) Modül 2: Belirlenen hedef birime en uygun rotayı hesaplama
        5) Modül 3: Minimax ve Alfa-Beta ile kaynak slot tahsisi
        """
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

        # Modül 4'ün opsiyonel olarak okuduğu ek klinik alanlar
        if sistolik_tansiyon is not None:
            hasta.sistolik_tansiyon = sistolik_tansiyon
        if diyastolik_tansiyon is not None:
            hasta.diyastolik_tansiyon = diyastolik_tansiyon
        if tahlil_sonuclari is not None:
            hasta.tahlil_sonuclari = tahlil_sonuclari

        # Modül 4: Ön tanı, hedef birim ve adım adım açıklama
        modul4_sonuc = cikarim_yap(hasta)
        hedef_birim = modul4_sonuc["karar"]["hedef_birim"]

        # Modül 2: Modül 4'ten gelen hedef birimi açıkça vererek tip uyuşmazlığını çözüyoruz
        modul2_sonuc = self.navigasyon_ajani.hasta_icin_rota_hesapla(
            hasta,
            hedef_birim=hedef_birim,
            algoritma=arama_algoritmasi,
            sezgisel_adi=sezgisel,
        )

        # Modül 3: Gerçek Minimax / Alfa-Beta motoru ile kaynak tahsisi
        modul3_sonuc = self.kaynak_paylasimi_calistir(derinlik=kaynak_derinligi)
        hasta.kaynak_onayi = {
            "secilen_slot": modul3_sonuc["alfa_beta"]["secilen_slot"],
            "puan": modul3_sonuc["alfa_beta"]["puan"],
            "budanan_dugum": modul3_sonuc["budanan_dugum"],
        }

        return {
            "hasta": {
                "hasta_id": hasta.hasta_id,
                "ad_soyad": hasta.ad_soyad,
                "baslangic_konumu": hasta.baslangic_konumu,
                "fuzzy_aciliyet_skoru": hasta.fuzzy_aciliyet_skoru,
                "on_tani_ve_hedef_birim": hasta.on_tani_ve_hedef_birim,
                "hesaplanan_rota": hasta.hesaplanan_rota,
                "kaynak_onayi": hasta.kaynak_onayi,
            },
            "modul4_cikarim": {
                "karar": modul4_sonuc["karar"],
                "aciklama": modul4_sonuc["aciklama"],
                "tetiklenen_kural_sayisi": len(modul4_sonuc["cikarim"]["tetiklenen_kurallar"]),
            },
            "modul2_navigasyon": modul2_sonuc,
            "modul3_kaynak": modul3_sonuc,
            "modul5_fuzzy": {
                "durum": "bekleniyor",
                "skor": None,
            },
        }


if __name__ == "__main__":
    sistem = SistemEntegrasyonu()
    ornek = sistem.hasta_senaryosu_calistir(
        hasta_id="H-TEST",
        ad_soyad="Örnek Hasta",
        yas=68,
        ates=39.1,
        nabiz=115,
        agri_seviyesi=7,
        semptomlar=["gogus_agrisi", "nefes_darligi"],
        baslangic_konumu="Acil_Giris",
    )
    print("Ön Tanı  :", ornek["modul4_cikarim"]["karar"])
    print("Rota     :", ornek["hasta"]["hesaplanan_rota"])
    print("Kaynak   :", ornek["hasta"]["kaynak_onayi"])
    print("Modül 5  :", ornek["modul5_fuzzy"])
