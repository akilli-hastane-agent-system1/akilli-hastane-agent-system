# -*- coding: utf-8 -*-
"""
ISE 315 - Akıllı Hastane ve Otonom Acil Müdahale Sistemi
FastAPI Web Sunucusu ve API Uç Noktaları
"""

from pathlib import Path
from typing import Dict, List, Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from entegrasyon import HAZIR_SENARYOLAR, SistemEntegrasyonu

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="Akıllı Hastane ve Otonom Acil Müdahale Sistemi",
    description="ISE 315 Yapay Zeka Dersi Dönem Projesi - Tüm Modüllerin Entegrasyonu ve Web Arayüzü",
    version="1.0.0",
)


@app.middleware("http")
async def onbellek_devre_disi(request: Request, call_next):
    yanit = await call_next(request)
    yanit.headers["Cache-Control"] = "no-store"
    return yanit


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

sistem = SistemEntegrasyonu()


class HastaAnalizIstegi(BaseModel):
    hasta_id: str = "H-001"
    ad_soyad: str = "Örnek Hasta"
    yas: int = Field(..., ge=0, le=120)
    ates: float = Field(..., ge=25.0, le=45.0)
    nabiz: int = Field(..., ge=20, le=250)
    agri_seviyesi: float = Field(..., ge=0.0, le=10.0)
    semptomlar: List[str] = []
    baslangic_konumu: str = "Acil_Giris"
    sistolik_tansiyon: Optional[float] = None
    diyastolik_tansiyon: Optional[float] = None
    tahlil_sonuclari: Optional[Dict[str, float]] = None
    arama_algoritmasi: str = "ASTAR"
    sezgisel: str = "MNHTN"
    kaynak_derinligi: int = Field(2, ge=1, le=4)


class RotaKarsilastirIstegi(BaseModel):
    baslangic: str = "Acil_Giris"
    hedef: str = "Ameliyathane_Kat2"
    secili_algoritma: str = "ASTAR"
    secili_sezgisel: str = "MNHTN"


class GeriZincirlemeIstegi(BaseModel):
    hedef: str = "kardiyak_risk_suphesi"
    hasta_id: str = "H-001"
    ad_soyad: str = "Örnek Hasta"
    yas: int = Field(..., ge=0, le=120)
    ates: float = Field(..., ge=25.0, le=45.0)
    nabiz: int = Field(..., ge=20, le=250)
    agri_seviyesi: float = Field(..., ge=0.0, le=10.0)
    semptomlar: List[str] = []
    sistolik_tansiyon: Optional[float] = None
    diyastolik_tansiyon: Optional[float] = None
    tahlil_sonuclari: Optional[Dict[str, float]] = None


class BulanikHesapIstegi(BaseModel):
    ates: float = Field(..., ge=25.0, le=45.0)
    nabiz: float = Field(..., ge=20.0, le=250.0)
    agri_seviyesi: float = Field(..., ge=0.0, le=10.0)


@app.get("/")
def ana_sayfa():
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.get("/api/saglik")
def saglik_kontrolu():
    return {
        "durum": "calisiyor",
        "aktif_moduller": [1, 2, 3, 4, 5],
        "beklenen_moduller": [],
    }


@app.get("/api/sistem-bilgisi")
def sistem_bilgisi():
    return sistem.sistem_bilgisini_getir()


@app.get("/api/hazir-senaryolar")
def hazir_senaryolar():
    return {"senaryolar": HAZIR_SENARYOLAR}


@app.get("/api/rastgele-vaka")
def rastgele_vaka():
    return sistem.rastgele_vaka_uret()


@app.post("/api/hasta-analiz")
def hasta_analiz(istek: HastaAnalizIstegi):
    try:
        return sistem.hasta_senaryosu_calistir(
            hasta_id=istek.hasta_id,
            ad_soyad=istek.ad_soyad,
            yas=istek.yas,
            ates=istek.ates,
            nabiz=istek.nabiz,
            agri_seviyesi=istek.agri_seviyesi,
            semptomlar=istek.semptomlar,
            baslangic_konumu=istek.baslangic_konumu,
            sistolik_tansiyon=istek.sistolik_tansiyon,
            diyastolik_tansiyon=istek.diyastolik_tansiyon,
            tahlil_sonuclari=istek.tahlil_sonuclari,
            arama_algoritmasi=istek.arama_algoritmasi,
            sezgisel=istek.sezgisel,
            kaynak_derinligi=istek.kaynak_derinligi,
        )
    except ValueError as hata:
        raise HTTPException(status_code=400, detail=str(hata)) from hata


@app.post("/api/rota-karsilastir")
def rota_karsilastir(istek: RotaKarsilastirIstegi):
    try:
        return sistem.rota_karsilastir(
            baslangic=istek.baslangic,
            hedef=istek.hedef,
            secili_algoritma=istek.secili_algoritma,
            secili_sezgisel=istek.secili_sezgisel,
        )
    except ValueError as hata:
        raise HTTPException(status_code=400, detail=str(hata)) from hata


@app.get("/api/navigasyon-ozet")
def navigasyon_ozet():
    return sistem.navigasyon_genel_ozet()


@app.get("/api/kaynak-analiz")
def kaynak_analiz():
    return sistem.kaynak_tum_derinlik_analizi()


@app.post("/api/bulanik-hesapla")
def bulanik_hesapla(istek: BulanikHesapIstegi):
    try:
        return sistem.bulanik_hesapla(
            ates=istek.ates,
            nabiz=istek.nabiz,
            agri_seviyesi=istek.agri_seviyesi,
        )
    except ValueError as hata:
        raise HTTPException(status_code=400, detail=str(hata)) from hata


@app.post("/api/geri-zincirleme")
def geri_zincirleme(istek: GeriZincirlemeIstegi):
    try:
        return sistem.geri_zincirleme_sorgula(
            hedef=istek.hedef,
            hasta_id=istek.hasta_id,
            ad_soyad=istek.ad_soyad,
            yas=istek.yas,
            ates=istek.ates,
            nabiz=istek.nabiz,
            agri_seviyesi=istek.agri_seviyesi,
            semptomlar=istek.semptomlar,
            sistolik_tansiyon=istek.sistolik_tansiyon,
            diyastolik_tansiyon=istek.diyastolik_tansiyon,
            tahlil_sonuclari=istek.tahlil_sonuclari,
        )
    except ValueError as hata:
        raise HTTPException(status_code=400, detail=str(hata)) from hata
