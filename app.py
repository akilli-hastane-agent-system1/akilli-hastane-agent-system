# -*- coding: utf-8 -*-
"""
ISE 315 - Akıllı Hastane ve Otonom Acil Müdahale Sistemi
FastAPI Web Sunucusu (Başlangıç Taslağı)
"""

from pathlib import Path
from typing import Dict, List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from entegrasyon import SistemEntegrasyonu

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="Akıllı Hastane ve Otonom Acil Müdahale Sistemi",
    description="ISE 315 Yapay Zeka Dersi Dönem Projesi - Entegrasyon ve Arayüz API",
    version="0.1.0",
)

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


@app.get("/")
def ana_sayfa():
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.get("/api/saglik")
def saglik_kontrolu():
    return {
        "durum": "calisiyor",
        "aktif_moduller": [1, 2, 3, 4],
        "beklenen_moduller": [5],
    }


@app.get("/api/sistem-bilgisi")
def sistem_bilgisi():
    return sistem.sistem_bilgisini_getir()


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
