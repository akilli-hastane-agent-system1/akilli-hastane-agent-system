# Akıllı Hastane ve Otonom Acil Müdahale Sistemi (ISE 315)

Bu depo, ISE 315 Yapay Zekaya Giriş dersi dönem projesi kapsamında geliştirilen 5 modüllü yapay zeka sistemini ve FastAPI tabanlı web arayüzünü içerir.

## Modül Yapısı
1. **Modül 1 (`modul1_ajan_peas.py`)**: Ajan tabanı, PEAS tanımları, ortam karakterizasyonu, hastane yerleşke grafı `G=(V, E)` ve ortak `HastaVakasi` veri yapısı.
2. **Modül 2 (`modul2_bilgisiz_arama.py`, `modul2b_*.py`)**: Bilgisiz (`BFS`, `DFS`, `IDS`, `UCS`) ve bilgili (`Greedy`, `A*` - Manhattan/SLD) navigasyon algoritmaları.
3. **Modül 3 (`modul3_minimax_algoritmasi.py`, `modul3_alfa_beta.py`, `modul3_performans_analizi.py`)**: Sınırlı hastane kaynakları için sıfır toplamlı oyun ağacı, Minimax ve Alfa-Beta budama analizi.
4. **Modül 4 (`modul4_bilgi_tabani.py`, `modul4_cikarim_motoru.py`)**: Tıbbi bilgi tabanı, ileri zincirleme (Forward Chaining), çakışma çözümü ve adım adım açıklama mekanizması.
5. **Modül 5**: Bulanık Mantık Triyaj (geliştirme aşamasında).
6. **Entegrasyon ve Web Arayüzü (`entegrasyon.py`, `app.py`, `static/`)**: Modülleri uçtan uca birleştiren FastAPI sunucusu ve görsel arayüz.

## Kurulum ve Çalıştırma

### 1. Sanal Ortam (venv) Oluşturma
Windows PowerShell veya CMD üzerinde proje kök dizininde:
```bash
python -m venv .venv
.venv\Scripts\activate
```

Linux / macOS üzerinde:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Gerekli Paketleri Kurma
Modül 1–4 sadece Python standart kütüphanelerini kullanır. Web arayüzü ve API için gerekli paketleri kurmak adına:
```bash
pip install -r requirements.txt
```

### 3. Web Sunucusunu Başlatma
```bash
uvicorn app:app --reload
```
Tarayıcıdan `http://127.0.0.1:8000` adresini açabilirsiniz. API uç noktalarını test etmek için `http://127.0.0.1:8000/docs` adresini kullanabilirsiniz.
