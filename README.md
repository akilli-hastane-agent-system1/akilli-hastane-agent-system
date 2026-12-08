# Akıllı Hastane ve Otonom Acil Müdahale Sistemi (ISE 315)

Bu depo, ISE 315 Yapay Zekaya Giriş dersi dönem projesi kapsamında geliştirilen 5 modüllü yapay zeka sistemini, uçtan uca entegrasyon katmanını, otomatik test paketini ve FastAPI tabanlı web arayüzünü içerir.

---

## 1. Proje Mimarisi ve Dosya Yapısı

Sistem, tek bir ortak hasta veri paketi (`HastaVakasi`) ve hastane yerleşke grafı `G = (V, E)` etrafında çalışan 5 ana yapay zeka modülü ile bunları birleştiren arayüz/entegrasyon katmanından oluşur:

| Bileşen | Dosyalar | Görev |
| :--- | :--- | :--- |
| **Modül 1: Ajan Mimarisi & Ortam** | `modul1_ajan_peas.py` | `PEASModeli`, `AjanTabani`, 5 maddelik ortam karakterizasyonu, 8 düğümlü `hastane_grafi`, `(x, y)` `dugum_koordinatlari` ve `HastaVakasi`. |
| **Modül 2: Navigasyon & Arama** | `modul2_bilgisiz_arama.py`, `modul2b_1_bilgili_ortak.py`, `modul2b_2_a_yildiz.py`, `modul2b_3_greedy.py`, `modul2b_4_karsilastirma.py` | `BFS`, `DFS`, `IDS`, `UCS` (bilgisiz) ve `Greedy`, `A*` (bilgili: Manhattan `MNHTN` & Kuş Uçuşu `SLD`) algoritmaları, `OPEN`/`CLOSED` listeleri, adım izi ve 56 çift kıyaslaması. |
| **Modül 3: Kaynak Dağıtımı** | `modul3_minimax_algoritmasi.py`, `modul3_alfa_beta.py`, `modul3_performans_analizi.py`, `modul3_hasta_slot_degerleri.py` | Sınırlı kaynak slotları (`A, B, C, D`) için sıfır toplamlı oyun ağacı, `Minimax` ve `Alfa-Beta` budama algoritmaları, derinliğe göre düğüm tasarrufu analizi. Canlı demoda acil servisin (MAX) slot değerleri hastanın Modül 5 aciliyet skoruna göre hesaplanır (`(skor/100) × zaman ağırlığı − kaynak maliyeti`); derinlik 2'de Düşük → `D`, Orta → `C`, Yüksek → `B`, Kritik → `A`. |
| **Modül 4: Kural Tabanlı Karar Destek** | `modul4_bilgi_tabani.py`, `modul4_cikarim_motoru.py` | 27 tıbbi `IF-THEN` kuralı (`K01–K27`), önerme/yüklem mantığı, ileri zincirleme (Forward Chaining), çakışma çözümü ve adım adım karar gerekçesi. `K16–K27`: Yoğun Bakım (şok, sepsis, kardiyojenik şok, menenjit), Ameliyathane (akut karın), baş ağrısı ve bilinç bulanıklığı kuralları, tek başına kritik vital bulgular ve Modül 5 bulanık aciliyet skoru (`bulanik_kritik`, `bulanik_yuksek`). |
| **Modül 5: Bulanık Triyaj** | `modul5_1_uyelik_fonksiyonlari.py`, `modul5_2_kural_tabani_mamdani.py`, `modul5_3_durulastirma.py`, `modul5_4_bulanik_triyaj_ajani.py` | Ateş, nabız ve ağrı için üçgen/yamuk üyelik fonksiyonları, 36 kurallı Mamdani (`min-max`) çıkarım, 201 noktalı Centroid durulaştırma ve triyaj renk kodu (`AJAN-05`). |
| **Modül 4 (Ek): Geriye Zincirleme** | `modul4_geri_zincirleme.py`, `tests/test_geri_zincirleme.py` | Hedef odaklı (Backward Chaining) çıkarım: hedef → onu üreten kural → alt hedefler → hasta verisi. İspat ağacı açıklaması, yanlış koşulda budama, eksik veride `BILINMIYOR` (üç değerli mantık), ileri zincirleme ile kural kontrol sayısı karşılaştırması ve karar tutarlılık kontrolü. |
| **Entegrasyon, Web Arayüzü & Test** | `entegrasyon.py`, `app.py`, `static/`, `tests/test_sistem.py` | Modül 1–5'i uçtan uca bağlayan `SistemEntegrasyonu`, FastAPI sunucusu, harici kütüphanesiz SVG grafikli arayüz ve 43 testlik doğrulama paketi (`tests/test_sistem.py`, `tests/test_geri_zincirleme.py`, `tests/test_feedback_duzeltmeleri.py`). |

---

## 2. Kurulum ve Projeyi Ayağa Kaldırma

Modül 1–5 dosyaları sadece Python standart kütüphanelerini kullanır. Web arayüzünü ve API sunucusunu çalıştırmak için `requirements.txt` içindeki `fastapi` ve `uvicorn` paketlerinin kurulması gerekir.

### Adım 1: Depoyu Klonlama (Henüz Çekmediyseniz)
```bash
git clone https://github.com/akilli-hastane-agent-system1/akilli-hastane-agent-system.git
cd akilli-hastane-agent-system
```

### Adım 2: Sanal Ortam (`.venv`) Oluşturma ve Aktifleştirme
**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```
*(PowerShell script izni hatası verirse CMD üzerinden `.\.venv\Scripts\activate.bat` çalıştırabilirsiniz.)*

**Linux / macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Adım 3: Gerekli Paketleri Kurma
```bash
pip install -r requirements.txt
```
*(Kurulan paketler: `fastapi==0.165.0`, `uvicorn==0.55.0`)*

### Adım 4: Web Sunucusunu Başlatma
```bash
uvicorn app:app --reload
```
Sunucu açıldıktan sonra tarayıcıdan:
* **Web Arayüzü:** `http://127.0.0.1:8000`
* **Swagger API Dokümantasyonu:** `http://127.0.0.1:8000/docs`

*(İsteğe bağlı olarak modülleri tekil konsol betiği olarak da çalıştırabilirsiniz: `python modul1_ajan_peas.py`, `python modul2b_4_karsilastirma.py`, `python modul3_performans_analizi.py`, `python modul4_cikarim_motoru.py`, `python modul5_4_bulanik_triyaj_ajani.py`, `python entegrasyon.py`.)*

---

## 3. Web Arayüzü ve API Uç Noktaları

Web arayüzü harici bir frontend çerçevesi veya CDN bağımlılığı olmadan saf HTML/CSS/JS ve SVG ile hazırlanmıştır; 6 sekmeden oluşur:
1. **Canlı Demo:** Hazır hasta senaryoları, tek tıkla **Rastgele Vaka** üretimi ve elle vaka girişi ile Modül 1 → 5 → 4 → 2 → 3 zincirini canlı çalıştırır; Centroid eğrisini, adım adım tıbbi karar gerekçesini, hastane haritası üzerinde rotayı ve kaynak tahsisini gösterir.
2. **Modül 1 (Ajanlar):** Ortam karakterizasyonu ve tüm alt ajanların PEAS tabloları (+ son vaka çıktısı).
3. **Modül 2 (Arama):** Serbest başlangıç/hedef seçimi ile 8 algoritmanın kıyaslaması, hastane grafı SVG çizimi, `h(n)` kabul edilebilirlik tablosu, adım izi ve 56 çift genel testi.
4. **Modül 3 (Kaynak):** Slot matrisi (`A, B, C, D`) ve derinlik 1–4 arası Minimax vs Alfa-Beta düğüm grafiği.
5. **Modül 4 (Kurallar):** `K01–K27` kural tablosu üzerinde son hastada sağlanan önermelerin ve tetiklenen/kazanan kuralların vurgulanması.
6. **Modül 5 (Bulanık Triyaj):** Canlı vital girişleriyle üyelik kümelerindeki `μ` değerlerinin ve 36 kurallı Mamdani matrisindeki `α` ateşleme derecelerinin gösterimi.

### API Uç Noktaları (`app.py`)
* `GET /` — Ana web arayüzü (`static/index.html`)
* `GET /api/saglik` — Sunucu ve aktif modül durumu
* `GET /api/sistem-bilgisi` — Modül 1 PEAS/graf bilgileri, Modül 4 kural tabanı ve Modül 5 kümeleri/kuralları
* `GET /api/hazir-senaryolar` — 7 hazır klinik test senaryosu (Yoğun Bakım, Ameliyathane ve düşük aciliyet örnekleri dahil)
* `GET /api/rastgele-vaka` — Geçerli sınırlar içinde rastgele vaka üretimi (`0.5` ağrı adımı)
* `POST /api/hasta-analiz` — Tek hastayı Modül 1–5 hattından uçtan uca geçirir
* `POST /api/rota-karsilastir` — Seçilen iki düğüm arasında 8 arama algoritmasını ve `h(n)` tablosunu döndürür
* `GET /api/navigasyon-ozet` — Graftaki 56 başlangıç-hedef çifti için ortalama performans özeti
* `GET /api/kaynak-analiz` — Derinlik 1–4 arası Minimax ve Alfa-Beta karşılaştırması
* `POST /api/bulanik-hesapla` — Ateş, nabız ve ağrı için anlık Modül 5 hesabı
* `POST /api/geri-zincirleme` — Seçilen hedefi (ör. `kardiyak_risk_suphesi`) geriye zincirleme ile kanıtlar; ispat ağacını ve ileri zincirleme karşılaştırmasını döndürür

---

## 4. Test Senaryoları ve Doğrulanan Sonuçlar

### A) Otomatik Birim ve Entegrasyon Test Paketi (`tests/test_sistem.py`)
Çalıştırma komutu:
```bash
python -m unittest discover -s tests -v
```
**Sonuç:** `Ran 43 tests — OK` (43/43 başarılı). Aşağıdaki tablo `tests/test_sistem.py` içindeki temel 15 testi özetler; ek testler bölümün sonundadır.

| Test Sınıfı / Senaryo | Test Adedi | Doğrulanan Kriterler |
| :--- | :---: | :--- |
| `TestModul1Altyapi` | 1 | 8 düğüm, 8 koordinat, 5 ortam özelliği, 5 alt ajan ve yönsüz graf kenar simetrisi. |
| `TestModul2Navigasyon` | 3 | `Acil_Giris -> Ameliyathane_Kat2` rotasında 8 algoritma ve optimal maliyet (`28`); 56 çiftin tamamında `UCS` ve `A*` %100 optimalliği; `A*`'ın `UCS`'den daha az düğüm genişletmesi; geçersiz düğümde `ValueError`. |
| `TestModul3RekabetciArama` | 1 | Derinlik `1, 2, 3, 4` için Minimax ve Alfa-Beta'nın aynı hamle ve puanı üretmesi; derinlik `>= 2`'de Alfa-Beta'nın daha az düğüm gezmesi. |
| `TestModul4Cikarim` | 3 | Çok seviyeli enfeksiyon zinciri (`K01 → K11 → K12`); eşit öncelikli (`100`) `K02` vs `K03` çakışmasında özgüllükle `K02` seçimi (aynı hastada nihai karar öncelik `110` ile `K19`); hatalı ağrı değerinde (`> 10`) `ValueError`. |
| `TestModul5BulanikTriyaj` | 2 | Üçgen/yamuk üyelik hesabı, triyaj sınıf sınırları (`Yeşil/Sarı/Turuncu/Kırmızı`), normal vaka (`< 30`) ve kritik vaka (`>= 80`) ayrımı. |
| `TestUctanUcaEntegrasyonVeAPI` | 5 | 7 hazır senaryonun tamamında `HastaVakasi` alanlarının dolması, `allow_nan=False` ile JSON uyumu, 10 rastgele vakada `0.5` ağrı adımı ve uçtan uca akış, başlangıç == hedef (`maliyet=0`), tüm FastAPI uç noktaları ve geçersiz konumda `HTTP 400`. |

Ek test paketleri:
* `tests/test_geri_zincirleme.py` (11 test): geriye zincirleme ispat ağacı, budama, eksik veride `BILINMIYOR`, 200 rastgele vakada ileri zincirleme ile aynı karar.
* `tests/test_feedback_duzeltmeleri.py` (17 test): Yoğun Bakım/Ameliyathane kuralları, arayüzdeki tüm semptomların bir kurala bağlı olması, tek başına kritik vitallerin muayeneye düşmemesi, Modül 3'ün aciliyete göre farklı slot/budama üretmesi ve 1000 rastgele vakada Modül 4–5 çelişkisi olmaması.

### B) Modül 2 Navigasyon Kıyaslama Sonuçları (`modul2b_4_karsilastirma.py`)
`Acil_Giris -> Ameliyathane_Kat2` (Optimal maliyet: `28`):
* `BFS`: Maliyet `48`, Genişletilen `7` düğüm (Optimal: Hayır)
* `DFS`: Maliyet `28`, Genişletilen `3` düğüm (Optimal: Evet)
* `IDS`: Maliyet `28`, Genişletilen `7` düğüm (Optimal: Evet)
* `UCS`: Maliyet `28`, Genişletilen `6` düğüm (Optimal: Evet)
* `GREEDY(MNHTN)`: Maliyet `48`, Genişletilen `3` düğüm (Optimal: Hayır)
* `GREEDY(SLD)`: Maliyet `28`, Genişletilen `3` düğüm (Optimal: Evet)
* `A*(MNHTN)` ve `A*(SLD)`: Maliyet `28`, Genişletilen `4` düğüm (Optimal: Evet)

Tüm 56 başlangıç-hedef çifti ortalaması:
* `UCS`: `56/56 (%100)` optimal, ortalama `4.0` genişletilen düğüm
* `A*(MNHTN)`: `56/56 (%100)` optimal, ortalama `3.0` düğüm (`UCS`'ye göre `%25` daha az düğüm)
* `A*(SLD)`: `56/56 (%100)` optimal, ortalama `3.16` düğüm (`UCS`'ye göre `%21` daha az düğüm)
* `GREEDY(MNHTN)`: `52/56 (%93)` optimal, ortalama `2.59` düğüm
* `GREEDY(SLD)`: `55/56 (%98)` optimal, ortalama `2.66` düğüm

### C) Modül 3 Minimax vs Alfa-Beta Budama Sonuçları (`modul3_performans_analizi.py`)
| Derinlik | Seçilen Slot | Puan | Minimax Düğüm | Alfa-Beta Düğüm | Budanan Düğüm | Arama Tasarrufu |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `A` | 8 | 5 | 5 | 0 | `%0.00` |
| 2 | `A` | 3 | 17 | 11 | 6 | `%35.29` |
| 3 | `A` | 6 | 41 | 21 | 20 | `%48.78` |
| 4 | `A` | 5 | 65 | 31 | 34 | `%52.31` |

### D) Modül 4 & Modül 5 Örnek Senaryo Çıktıları
* **Modül 4 (`modul4_cikarim_motoru.py`):**
  * `H001` (Yaş 70, Ateş 39, Nabız 110, Öksürük): `K01 → K11 → K12` çok seviyeli zinciri → `Triyaj_Alani` (Öncelik `90`).
  * `H002` (Göğüs ağrısı, Nefes darlığı, Nabız 120): `K13 → K02` → `Triyaj_Alani` (Öncelik `100`).
  * `H003` (Risk bulgusu yok): `Muayene_Kat_1`.
  * `H004` (Sistolik 85, Nabız 115, WBC 15000, CRP 40, Hb 10): `K14 + K15 → K17` Sepsis şüphesi → `Yogun_Bakim` (`110` öncelik).
  * `H005` (`K02` ve `K14/K03` çakışması): `K02 + dusuk_tansiyon → K19` Kardiyojenik şok şüphesi → `Yogun_Bakim` (`110` öncelik). `K02` ile `K03` arasındaki eşit öncelikli (`100`) çakışmada daha özgül olan `K02` seçilir.
* **Modül 5 (`modul5_4_bulanik_triyaj_ajani.py`):**
  * `H001` (`36.6°C`, `75`, `1`): Skor `13.03` — Düşük (Yeşil)
  * `H002` (`37.5°C`, `100`, `3.5`): Skor `46.53` — Orta (Sarı)
  * `H003` (`38.0°C`, `82`, `5`): Skor `45.00` — Orta (Sarı)
  * `H004` (`38.6°C`, `110`, `6.5`): Skor `78.67` — Yüksek (Turuncu, Acil Alarm)
  * `H005` (`39.8°C`, `132`, `9`): Skor `91.76` — Kritik (Kırmızı, Acil Alarm)
  * `H006` (`34.8°C`, `46`, `4`): Skor `90.55` — Kritik (Kırmızı, Acil Alarm)
* **Canlı Web Sunucusu Doğrulaması (`uvicorn app:app`):**
  * `/`, `/static/style.css`, `/static/app.js`, `/api/saglik`, `/api/sistem-bilgisi`, `/api/hazir-senaryolar`, `/api/rastgele-vaka`, `/api/navigasyon-ozet`, `/api/kaynak-analiz`, `/api/hasta-analiz`, `/api/rota-karsilastir` ve `/api/bulanik-hesapla` uç noktalarının tamamı canlı HTTP testinde `200 OK` döndürdü.
