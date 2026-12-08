# Her slot icin (MAX puani, MIN puani) seklinde sabit baslangic degerleri.
SAAT_DEGERLERİ = {
    "A": (8, 7),
    "B": (6, 5),
    "C": (3, 2),
    "D": (2, 1),
}

class OyunDurumu:
    # degerler: {slot: (MAX degeri, MIN degeri)}; verilmezse sabit SAAT_DEGERLERİ
    # kullanilir. Hastaya ozel degerler modul3_hasta_slot_degerleri.py'de uretilir.
    # DEGISIKLIK: __init__'e 'degerler' parametresi eklendi (eskiden yoktu)
    def __init__(self, bos_saatler, max_saatleri = (), min_saatleri = (), max_sirasi = True, degerler = None):
         # Henuz secilmemis slotlari ve iki tarafin sectigi slotlari sakliyoruz.
        self.bos_saatler = bos_saatler
        self.max_saatleri = max_saatleri
        self.min_saatleri = min_saatleri

        # Siradaki hamlenin MAX tarafinda mi MIN tarafinda mi oldugunu tutuyoruz.
        self.max_sirasi = max_sirasi

         # Ozel deger tablosu verilirse onu, verilmezse varsayilan tabloyu kullaniyoruz.
        self.degerler = degerler if degerler is not None else SAAT_DEGERLERİ  # DEGISIKLIK: yeni alan

    def hamle_uygula(self, saat):
        # Secilen slotu bos slotlar listesinden cikariyoruz.
        bos_saatler = tuple(bos for bos in self.bos_saatler if bos != saat)

        if self.max_sirasi:
            # MAX oynuyorsa secilen slot MAX'in secimlerine eklenir ve sira MIN'e gecer.
            return OyunDurumu(
                bos_saatler, self.max_saatleri + (saat,), self.min_saatleri, False, self.degerler  # DEGISIKLIK: degerler yeni duruma aktariliyor
            )

        # MIN oynuyorsa slot MIN'in secimlerine eklenir ve sira tekrar MAX'e gecer.
        return OyunDurumu(
            bos_saatler, self.max_saatleri, self.min_saatleri + (saat,), True, self.degerler  # DEGISIKLIK: degerler yeni duruma aktariliyor
        )

def degerlendir(durum):
    # DEGISIKLIK: eskiden SAAT_DEGERLERİ[saat] kullaniliyordu; artik duruma ait degerler kullaniliyor
    # MAX'in sectigi slotlarin puanlarini topluyoruz.
    max_puani = sum(durum.degerler[saat][0] for saat in durum.max_saatleri)
    # MIN'in sectigi slotlarin puanlarini topluyoruz.
    min_puani = sum(durum.degerler[saat][1] for saat in durum.min_saatleri)
    # Iki tarafin puan farki oyun durumunun degerini veriyor.
    return max_puani - min_puani

def minimax(durum, kalan_derinlik):
    # Bu cagri sirasinda ziyaret edilen dugum sayisini bir olarak baslatiyoruz.
    ziyaret_sayisi = 1

    # Derinlik bittiyse veya secilecek bos slot kalmadiysa mevcut durumu puanliyoruz.
    if kalan_derinlik <= 0 or not durum.bos_saatler:
        return None, degerlendir(durum), ziyaret_sayisi

    # Her olasi hamlenin sonuc puanini burada tutacagiz.
    hamle_puanlari = []
    for saat in durum.bos_saatler:
        # Siradaki slot secilmis gibi yeni bir oyun durumu olusturuyoruz.
        yeni_durum = durum.hamle_uygula(saat)
        # Bir alt seviyeye inerek bu hamlenin sonuc puanini hesapliyoruz.
        _, puan, alt_ziyaret_sayisi = minimax(yeni_durum, kalan_derinlik - 1)
        # Hamle ile ona ait puani birlikte kaydediyoruz.
        hamle_puanlari.append((saat, puan))
        # Alt dallarda ziyaret edilen dugumleri toplam sayiya ekliyoruz.
        ziyaret_sayisi += alt_ziyaret_sayisi

    # MAX kendi puanini buyutmek, MIN ise kucultmek istedigi icin secim degisiyor.
    sec = max if durum.max_sirasi else min
    # Siradaki oyuncunun amacina gore en iyi hamleyi ve puanini buluyoruz.
    en_iyi_hamle, en_iyi_puan = sec(hamle_puanlari, key=lambda sonuc: sonuc[1])
    # Secilen hamleyi, sonuc puanini ve ziyaret edilen dugum sayisini donduruyoruz.
    return en_iyi_hamle, en_iyi_puan, ziyaret_sayisi

if __name__ == "__main__":
    # Baslangicta tum slotlar bos ve ilk hamle MAX tarafinda.
    baslangic_durumu = OyunDurumu(tuple(SAAT_DEGERLERİ))
    # Derinlik 2 icin Minimax algoritmasini calistiriyoruz.
    hamle, puan, dugum_sayisi = minimax(baslangic_durumu, 2)

    # Algoritmanin sectigi ilk hamleyi, kok puanini ve ziyaret sayisini gosteriyoruz.
    print(f"secilen ilk hamle: {hamle}")
    print(f"kök puanı: {puan}")
    print(f"ziyaret edilen düğüm sayısı: {dugum_sayisi}")