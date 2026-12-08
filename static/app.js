const durum = {
    sistemBilgisi: null,
    senaryolar: [],
    sonAnaliz: null,
    sonBulanik: null,
    modul3Analiz: null,
};

const SVG_NS = "http://www.w3.org/2000/svg";

function svgEl(etiket, ozellikler = {}, metin = null) {
    const el = document.createElementNS(SVG_NS, etiket);
    for (const [k, v] of Object.entries(ozellikler)) {
        el.setAttribute(k, String(v));
    }
    if (metin !== null) {
        el.textContent = metin;
    }
    return el;
}

function hataGoster(mesaj) {
    const kutu = document.getElementById("hata-kutusu");
    if (!mesaj) {
        kutu.style.display = "none";
        kutu.textContent = "";
        return;
    }
    kutu.textContent = mesaj;
    kutu.style.display = "block";
}

function triyajRozetSinifi(renk) {
    const harita = {
        "Yeşil": "rozet-yesil",
        "Sarı": "rozet-sari",
        "Turuncu": "rozet-turuncu",
        "Kırmızı": "rozet-kirmizi",
    };
    return harita[renk] || "rozet-mavi";
}

function kisaDugumAdi(ad) {
    return ad ? ad.replaceAll("_", " ") : "";
}

function sekmeKur() {
    document.querySelectorAll(".sekme-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
            document.querySelectorAll(".sekme-btn").forEach((b) => b.classList.remove("aktif"));
            document.querySelectorAll(".sekme-icerik").forEach((s) => s.classList.remove("aktif"));
            btn.classList.add("aktif");
            document.getElementById(btn.dataset.sekme).classList.add("aktif");
        });
    });
}

function hastaneGrafiCiz(svgId, rota) {
    const svg = document.getElementById(svgId);
    svg.innerHTML = "";
    if (!durum.sistemBilgisi) return;

    const graf = durum.sistemBilgisi.hastane_grafi;
    const koord = durum.sistemBilgisi.dugum_koordinatlari;
    const w = 560;
    const h = 320;
    const padX = 64;
    const padY = 40;
    const olcekX = (x) => padX + (x / 12) * (w - 2 * padX);
    const olcekY = (y) => h - padY - (y / 20) * (h - 2 * padY);

    const rotaKenarlari = new Set();
    const rotaDugumleri = new Set(rota || []);
    if (rota && rota.length > 1) {
        for (let i = 0; i < rota.length - 1; i += 1) {
            rotaKenarlari.add(`${rota[i]}|${rota[i + 1]}`);
            rotaKenarlari.add(`${rota[i + 1]}|${rota[i]}`);
        }
    }

    const cizilenKenarlar = new Set();
    for (const [u, komsular] of Object.entries(graf)) {
        for (const [v, maliyet] of Object.entries(komsular)) {
            const anahtar = [u, v].sort().join("|");
            if (cizilenKenarlar.has(anahtar)) continue;
            cizilenKenarlar.add(anahtar);

            const x1 = olcekX(koord[u][0]);
            const y1 = olcekY(koord[u][1]);
            const x2 = olcekX(koord[v][0]);
            const y2 = olcekY(koord[v][1]);
            const rotada = rotaKenarlari.has(`${u}|${v}`);

            svg.appendChild(svgEl("line", {
                x1, y1, x2, y2,
                stroke: rotada ? "#2563eb" : "#cbd5e1",
                "stroke-width": rotada ? 4 : 2,
                "stroke-linecap": "round",
            }));

            const mx = (x1 + x2) / 2;
            const my = (y1 + y2) / 2;
            svg.appendChild(svgEl("rect", {
                x: mx - 12,
                y: my - 9,
                width: 24,
                height: 18,
                rx: 4,
                fill: rotada ? "#dbeafe" : "#ffffff",
                stroke: rotada ? "#2563eb" : "#e2e8f0",
            }));
            svg.appendChild(svgEl("text", {
                x: mx,
                y: my + 4,
                "text-anchor": "middle",
                "font-size": 11,
                "font-weight": rotada ? 700 : 500,
                fill: rotada ? "#1d4ed8" : "#475569",
            }, String(maliyet)));
        }
    }

    for (const [dugum, [x, y]] of Object.entries(koord)) {
        const cx = olcekX(x);
        const cy = olcekY(y);
        const baslangic = rota && rota[0] === dugum;
        const hedef = rota && rota[rota.length - 1] === dugum;
        const rotada = rotaDugumleri.has(dugum);

        let dolgu = "#ffffff";
        let kenar = "#64748b";
        if (baslangic) {
            dolgu = "#16a34a";
            kenar = "#14532d";
        } else if (hedef) {
            dolgu = "#dc2626";
            kenar = "#7f1d1d";
        } else if (rotada) {
            dolgu = "#2563eb";
            kenar = "#1e3a8a";
        }

        svg.appendChild(svgEl("circle", {
            cx, cy, r: 9.5,
            fill: dolgu,
            stroke: kenar,
            "stroke-width": 2.5,
        }));

        svg.appendChild(svgEl("text", {
            x: cx,
            y: cy - 14,
            "text-anchor": "middle",
            "font-size": 11,
            "font-weight": rotada ? 700 : 500,
            fill: "#0f172a",
        }, kisaDugumAdi(dugum)));
    }
}

function centroidEgrisiCiz(egri, skor) {
    const svg = document.getElementById("svg-centroid");
    svg.innerHTML = "";
    const w = 500;
    const h = 230;
    const padL = 40;
    const padR = 20;
    const padT = 22;
    const padB = 32;

    const olcekX = (z) => padL + (z / 100) * (w - padL - padR);
    const olcekY = (mu) => h - padB - mu * (h - padT - padB);

    svg.appendChild(svgEl("line", { x1: padL, y1: h - padB, x2: w - padR, y2: h - padB, stroke: "#94a3b8" }));
    svg.appendChild(svgEl("line", { x1: padL, y1: padT, x2: padL, y2: h - padB, stroke: "#94a3b8" }));

    [0, 25, 50, 75, 100].forEach((t) => {
        svg.appendChild(svgEl("text", {
            x: olcekX(t),
            y: h - padB + 16,
            "text-anchor": "middle",
            "font-size": 11,
            fill: "#64748b",
        }, String(t)));
    });

    [0, 0.5, 1.0].forEach((m) => {
        svg.appendChild(svgEl("text", {
            x: padL - 6,
            y: olcekY(m) + 4,
            "text-anchor": "end",
            "font-size": 11,
            fill: "#64748b",
        }, m.toFixed(1)));
    });

    if (!egri || egri.length === 0) return;

    const noktalar = [`${olcekX(0)},${olcekY(0)}`];
    egri.forEach(([z, mu]) => {
        noktalar.push(`${olcekX(z).toFixed(1)},${olcekY(mu).toFixed(1)}`);
    });
    noktalar.push(`${olcekX(100)},${olcekY(0)}`);

    svg.appendChild(svgEl("polygon", {
        points: noktalar.join(" "),
        fill: "rgba(37, 99, 235, 0.2)",
        stroke: "#2563eb",
        "stroke-width": 2,
    }));

    const cx = olcekX(skor);
    svg.appendChild(svgEl("line", {
        x1: cx, y1: padT,
        x2: cx, y2: h - padB,
        stroke: "#dc2626",
        "stroke-width": 2,
        "stroke-dasharray": "5 4",
    }));
    svg.appendChild(svgEl("text", {
        x: Math.min(Math.max(cx, padL + 42), w - padR - 42),
        y: padT + 11,
        "text-anchor": "middle",
        "font-size": 11.5,
        "font-weight": 700,
        fill: "#dc2626",
    }, `Skor: ${skor}`));
}

function modul2BarCiz(karsilastirma) {
    const svg = document.getElementById("svg-modul2-bar");
    svg.innerHTML = "";
    const w = 560;
    const h = 320;
    const padL = 115;
    const padR = 50;
    const padT = 26;
    const padB = 18;

    const maxGenis = Math.max(1, ...karsilastirma.map((k) => k.genisletilen_dugum_sayisi));
    const maxMaliyet = Math.max(1, ...karsilastirma.map((k) => k.toplam_maliyet || 0));
    const satirH = (h - padT - padB) / karsilastirma.length;
    const barMaxW = w - padL - padR;

    svg.appendChild(svgEl("text", { x: padL, y: 15, "font-size": 11, "font-weight": 600, fill: "#2563eb" }, "■ Genişletilen Düğüm"));
    svg.appendChild(svgEl("text", { x: padL + 150, y: 15, "font-size": 11, "font-weight": 600, fill: "#16a34a" }, "■ Yol Maliyeti"));

    karsilastirma.forEach((satir, idx) => {
        const y = padT + idx * satirH + 4;
        svg.appendChild(svgEl("text", {
            x: padL - 8,
            y: y + 16,
            "text-anchor": "end",
            "font-size": 11,
            "font-weight": 600,
            fill: "#1e293b",
        }, satir.algoritma));

        const wGenis = (satir.genisletilen_dugum_sayisi / maxGenis) * barMaxW;
        svg.appendChild(svgEl("rect", { x: padL, y, width: Math.max(2, wGenis), height: 10, rx: 3, fill: "#2563eb" }));
        svg.appendChild(svgEl("text", { x: padL + wGenis + 5, y: y + 9, "font-size": 10, fill: "#1d4ed8" }, String(satir.genisletilen_dugum_sayisi)));

        const maliyet = satir.toplam_maliyet ?? 0;
        const wMal = (maliyet / maxMaliyet) * barMaxW;
        svg.appendChild(svgEl("rect", { x: padL, y: y + 13, width: Math.max(2, wMal), height: 10, rx: 3, fill: "#16a34a" }));
        svg.appendChild(svgEl("text", { x: padL + wMal + 5, y: y + 22, "font-size": 10, fill: "#15803d" }, String(maliyet)));
    });
}

function modul3BarCiz(derinlikler) {
    const svg = document.getElementById("svg-modul3-bar");
    svg.innerHTML = "";
    const w = 560;
    const h = 280;
    const padL = 48;
    const padR = 20;
    const padT = 32;
    const padB = 40;

    const maxDugum = Math.max(1, ...derinlikler.map((d) => d.minimax.ziyaret_edilen_dugum));
    const grupW = (w - padL - padR) / derinlikler.length;
    const alanH = h - padT - padB;

    svg.appendChild(svgEl("text", { x: padL, y: 18, "font-size": 11, "font-weight": 600, fill: "#dc2626" }, "■ Minimax"));
    svg.appendChild(svgEl("text", { x: padL + 85, y: 18, "font-size": 11, "font-weight": 600, fill: "#16a34a" }, "■ Alfa-Beta"));
    svg.appendChild(svgEl("line", { x1: padL, y1: h - padB, x2: w - padR, y2: h - padB, stroke: "#94a3b8" }));

    derinlikler.forEach((d, idx) => {
        const x0 = padL + idx * grupW + grupW * 0.2;
        const barW = grupW * 0.26;
        const mm = d.minimax.ziyaret_edilen_dugum;
        const ab = d.alfa_beta.ziyaret_edilen_dugum;
        const hMm = (mm / maxDugum) * alanH;
        const hAb = (ab / maxDugum) * alanH;

        svg.appendChild(svgEl("rect", { x: x0, y: h - padB - hMm, width: barW, height: hMm, rx: 3, fill: "#dc2626" }));
        svg.appendChild(svgEl("text", { x: x0 + barW / 2, y: h - padB - hMm - 5, "text-anchor": "middle", "font-size": 11, "font-weight": 700, fill: "#991b1b" }, String(mm)));

        const xAb = x0 + barW + 8;
        svg.appendChild(svgEl("rect", { x: xAb, y: h - padB - hAb, width: barW, height: hAb, rx: 3, fill: "#16a34a" }));
        svg.appendChild(svgEl("text", { x: xAb + barW / 2, y: h - padB - hAb - 5, "text-anchor": "middle", "font-size": 11, "font-weight": 700, fill: "#166534" }, String(ab)));

        svg.appendChild(svgEl("text", {
            x: x0 + barW + 4,
            y: h - padB + 18,
            "text-anchor": "middle",
            "font-size": 11,
            "font-weight": 600,
            fill: "#1e293b",
        }, `D=${d.derinlik} (%${d.arama_tasarrufu_yuzde})`));
    });
}

function modul2TabloOlustur(karsilastirma, seciliAlgoritmaAdi) {
    let html = `<table><thead><tr>
        <th>Yöntem</th><th>Maliyet</th><th>Düğüm</th><th>Süre (ms)</th><th>Optimal</th><th>Rota</th>
    </tr></thead><tbody>`;

    karsilastirma.forEach((s) => {
        const vurgulu = s.algoritma === seciliAlgoritmaAdi ? "satir-vurgulu" : "";
        const opt = s.optimal_mi ? '<span class="rozet rozet-yesil">Evet</span>' : '<span class="rozet rozet-sari">Hayır</span>';
        const rotaMetni = s.rota ? s.rota.map(kisaDugumAdi).join(" → ") : "Rota yok";
        html += `<tr class="${vurgulu}">
            <td>${s.algoritma}</td>
            <td>${s.toplam_maliyet ?? "-"}</td>
            <td>${s.genisletilen_dugum_sayisi}</td>
            <td>${s.islem_suresi_ms}</td>
            <td>${opt}</td>
            <td>${rotaMetni}</td>
        </tr>`;
    });

    html += "</tbody></table>";
    return html;
}

function modul4AdimlariGoster(m4) {
    const nihai = document.getElementById("modul4-nihai");
    const k = m4.karar;
    nihai.innerHTML = `<strong>Karar:</strong> ${k.on_tani} → <strong>${kisaDugumAdi(k.hedef_birim)}</strong>` +
        (k.kural_id ? ` <span class="rozet rozet-mavi">${k.kural_id} (Öncelik: ${k.oncelik})</span>` : "");

    const kutu = document.getElementById("modul4-adimlar");
    kutu.innerHTML = "";

    if (!m4.adimlar || m4.adimlar.length === 0) {
        kutu.innerHTML = `<p class="kucuk-not">Özel bir risk kuralı tetiklenmedi, standart muayene birimine yönlendirildi.</p>`;
        return;
    }

    m4.adimlar.forEach((a) => {
        const kart = document.createElement("div");
        kart.className = "kural-adim";

        let tipRozet = '<span class="rozet rozet-sari">Ara Çıkarım</span>';
        if (a.sonuc_tipi === "nihai") {
            tipRozet = a.kural_id === k.kural_id
                ? '<span class="rozet rozet-mavi">Seçilen Nihai Karar</span>'
                : '<span class="rozet rozet-yesil">Nihai Aday</span>';
        }

        let icerik = `
            <div class="kural-adim-ust">
                <span>Adım ${a.tur} — ${a.kural_id}: ${a.kural_adi}</span>
                <span>${tipRozet}</span>
            </div>
            <div class="kural-adim-detay">
                <strong>Sağlanan Koşullar:</strong> ${a.kosullar.join(" ve ")}<br>
                <strong>Sonuç:</strong> ${a.sonuc}
            </div>
        `;
        if (a.cakisma) {
            icerik += `<div class="kural-cakisma">Çakışma seçimi: ${a.cakisma}</div>`;
        }
        kart.innerHTML = icerik;
        kutu.appendChild(kart);
    });
}

function modul1Guncelle() {
    if (!durum.sistemBilgisi) return;

    let ortamHtml = `<table><thead><tr><th>Özellik</th><th>Durum</th><th>Gerekçe</th></tr></thead><tbody>`;
    for (const [ozellik, detay] of Object.entries(durum.sistemBilgisi.ortam_karakteristigi)) {
        ortamHtml += `<tr><td><strong>${ozellik}</strong></td><td>${detay.Secim}</td><td>${detay.Aciklama}</td></tr>`;
    }
    ortamHtml += "</tbody></table>";
    document.getElementById("modul1-ortam-tablo").innerHTML = ortamHtml;

    const sonCiktilar = {};
    if (durum.sonAnaliz) {
        const a = durum.sonAnaliz;
        sonCiktilar["AJAN-01"] = `Hasta ${a.hasta.hasta_id} tüm modüllerden geçirildi (${a.modul4_cikarim.karar.hedef_birim})`;
        sonCiktilar["AJAN-02"] = `${a.modul2_navigasyon.algoritma} → ${a.modul2_navigasyon.rota.map(kisaDugumAdi).join(" → ")} (Maliyet: ${a.modul2_navigasyon.toplam_maliyet})`;
        sonCiktilar["AJAN-02B"] = sonCiktilar["AJAN-02"];
        sonCiktilar["AJAN-03"] = `Slot ${a.modul3_kaynak.alfa_beta.secilen_slot} (Puan: ${a.modul3_kaynak.alfa_beta.puan}, Budanan: ${a.modul3_kaynak.budanan_dugum})`;
        sonCiktilar["AJAN-04"] = `${a.modul4_cikarim.karar.kural_id || "Standart"}: ${a.modul4_cikarim.karar.on_tani}`;
        sonCiktilar["AJAN-05"] = `Aciliyet: ${a.modul5_fuzzy.aciliyet_skoru}/100 (${a.modul5_fuzzy.triyaj.seviye})`;
    }

    const kartlar = document.getElementById("modul1-peas-kartlar");
    kartlar.innerHTML = "";
    durum.sistemBilgisi.ajanlar.forEach((a) => {
        const div = document.createElement("div");
        div.className = "kart";
        let icerik = `<h3>${a.ajan_kodu} — ${a.ajan_adi}</h3><p class="kucuk-not">${a.hedef_modul}</p>`;
        for (const [bilesen, deger] of Object.entries(a.peas)) {
            if (Array.isArray(deger)) {
                icerik += `<div style="margin-top:8px;"><strong>${bilesen}:</strong><ul class="liste-temiz">${deger.map((i) => `<li>${i}</li>`).join("")}</ul></div>`;
            } else {
                icerik += `<div style="margin-top:8px;"><strong>${bilesen}:</strong> ${deger}</div>`;
            }
        }
        if (sonCiktilar[a.ajan_kodu]) {
            icerik += `<div class="ajan-sonuc"><strong>Son Vaka Çıktısı:</strong> ${sonCiktilar[a.ajan_kodu]}</div>`;
        }
        div.innerHTML = icerik;
        kartlar.appendChild(div);
    });
}

function modul3TabloGuncelle() {
    if (!durum.modul3Analiz) return;
    const veri = durum.modul3Analiz;
    const aktifDerinlik = durum.sonAnaliz ? durum.sonAnaliz.modul3_kaynak.derinlik : null;

    let slotHtml = `<table><thead><tr><th>Slot</th><th>Acil Servis (MAX)</th><th>Planlı Operasyon (MIN)</th></tr></thead><tbody>`;
    for (const [slot, [mx, mn]] of Object.entries(veri.slotlar)) {
        slotHtml += `<tr><td><strong>${slot}</strong></td><td>${mx}</td><td>${mn}</td></tr>`;
    }
    slotHtml += "</tbody></table>";
    document.getElementById("modul3-slot-tablo").innerHTML = slotHtml;

    modul3BarCiz(veri.derinlikler);

    let html = `<table><thead><tr>
        <th>Derinlik</th><th>Seçilen Slot</th><th>Puan</th><th>Minimax Düğüm</th><th>Alfa-Beta Düğüm</th><th>Budanan</th><th>Tasarruf</th><th>Aynı Sonuç</th>
    </tr></thead><tbody>`;
    veri.derinlikler.forEach((d) => {
        const vurgulu = aktifDerinlik === d.derinlik ? "satir-vurgulu" : "";
        html += `<tr class="${vurgulu}">
            <td>${d.derinlik}</td>
            <td><strong>${d.alfa_beta.secilen_slot}</strong></td>
            <td>${d.alfa_beta.puan}</td>
            <td>${d.minimax.ziyaret_edilen_dugum}</td>
            <td>${d.alfa_beta.ziyaret_edilen_dugum}</td>
            <td>${d.budanan_dugum}</td>
            <td><span class="rozet rozet-yesil">%${d.arama_tasarrufu_yuzde}</span></td>
            <td>${d.ayni_karar ? "Evet" : "Hayır"}</td>
        </tr>`;
    });
    html += "</tbody></table>";
    document.getElementById("modul3-analiz-tablo").innerHTML = html;
}

function modul4TabloGuncelle() {
    if (!durum.sistemBilgisi) return;

    const m4 = durum.sonAnaliz ? durum.sonAnaliz.modul4_cikarim : null;
    const ozetEl = document.getElementById("modul4-canli-ozet");
    const tetiklenenIdler = new Set(m4 ? m4.tetiklenen_kurallar.map((k) => k.kural_id) : []);
    const nihaiId = m4 ? m4.karar.kural_id : null;

    if (m4) {
        const dogrular = Object.entries(m4.onermeler)
            .filter(([, deger]) => deger === true)
            .map(([ad]) => `<span class="rozet rozet-yesil">${ad}</span>`);

        ozetEl.innerHTML = `
            <div><strong>Son Hasta (${durum.sonAnaliz.hasta.ad_soyad}):</strong> ${m4.karar.on_tani} → <strong>${kisaDugumAdi(m4.karar.hedef_birim)}</strong></div>
            <div class="onerme-listesi">
                ${dogrular.length ? dogrular.join(" ") : '<span class="kucuk-not">Sağlanan risk önermesi yok</span>'}
            </div>
        `;
    }

    let html = `<table><thead><tr>
        <th>Kod</th><th>Durum</th><th>Kural Adı</th><th>Koşullar</th><th>Sonuç</th><th>Tip</th><th>Hedef Birim</th><th>Öncelik</th>
    </tr></thead><tbody>`;
    durum.sistemBilgisi.kural_tabani.forEach((k) => {
        const kosulListesi = k.kosullar.join(", ");
        let satirSinif = "";
        let durumRozet = '<span class="kucuk-not">Tetiklenmedi</span>';

        if (m4) {
            if (k.kural_id === nihaiId) {
                satirSinif = "satir-vurgulu";
                durumRozet = '<span class="rozet rozet-mavi">Seçilen Nihai Karar</span>';
            } else if (tetiklenenIdler.has(k.kural_id)) {
                satirSinif = "satir-tetiklendi";
                durumRozet = k.sonuc_tipi === "nihai"
                    ? '<span class="rozet rozet-yesil">Nihai Aday</span>'
                    : '<span class="rozet rozet-sari">Tetiklendi (Ara)</span>';
            } else {
                satirSinif = "satir-pasif";
            }
        }

        html += `<tr class="${satirSinif}">
            <td><strong>${k.kural_id}</strong></td>
            <td>${durumRozet}</td>
            <td>${k.kural_adi}</td>
            <td>${kosulListesi}</td>
            <td>${k.sonuc}</td>
            <td>${k.sonuc_tipi}</td>
            <td>${k.hedef_birim ? kisaDugumAdi(k.hedef_birim) : "-"}</td>
            <td>${k.oncelik}</td>
        </tr>`;
    });
    html += "</tbody></table>";
    document.getElementById("modul4-kurallar-tablo").innerHTML = html;
}

function uyelikGrafigiCiz(svgId, evren, kumeler, renkHarita, aktifDeger = null, esikler = null) {
    const svg = document.getElementById(svgId);
    if (!svg || !evren || !kumeler) return;
    svg.innerHTML = "";

    const [xMin, xMax] = evren;
    const w = 480;
    const h = 205;
    const padL = 34;
    const padR = 14;
    const padT = 14;
    const padB = 46;

    const olcekX = (x) => padL + ((x - xMin) / (xMax - xMin)) * (w - padL - padR);
    const olcekY = (y) => h - padB - y * (h - padT - padB);

    // Yatay 0.5 ve 1.0 klavuz çizgileri
    [0.0, 0.5, 1.0].forEach((yVal) => {
        const y = olcekY(yVal);
        if (yVal > 0) {
            svg.appendChild(svgEl("line", {
                x1: padL, y1: y, x2: w - padR, y2: y,
                stroke: "#e2e8f0",
                "stroke-dasharray": "3 3",
            }));
        }
        svg.appendChild(svgEl("text", {
            x: padL - 6, y: y + 4,
            "text-anchor": "end",
            "font-size": 10.5,
            fill: "#64748b",
        }, yVal.toFixed(1)));
    });

    // Dış çerçeve çizgileri
    svg.appendChild(svgEl("line", { x1: padL, y1: padT, x2: padL, y2: olcekY(0), stroke: "#cbd5e1" }));
    svg.appendChild(svgEl("line", { x1: padL, y1: olcekY(0), x2: w - padR, y2: olcekY(0), stroke: "#cbd5e1" }));

    // X ekseni 5 eşit etiket
    for (let i = 0; i <= 4; i += 1) {
        const xVal = xMin + (i / 4) * (xMax - xMin);
        const etiket = Number.isInteger(xVal) ? String(xVal) : String(Number(xVal.toFixed(1)));
        svg.appendChild(svgEl("text", {
            x: olcekX(xVal), y: olcekY(0) + 15,
            "text-anchor": "middle",
            "font-size": 10.5,
            fill: "#64748b",
        }, etiket));
    }

    // Çıkış grafiğindeki triyaj eşikleri (30, 60, 80)
    if (esikler) {
        esikler.forEach((e) => {
            const ex = olcekX(e);
            svg.appendChild(svgEl("line", {
                x1: ex, y1: padT, x2: ex, y2: olcekY(0),
                stroke: "#94a3b8",
                "stroke-dasharray": "2 3",
            }));
            svg.appendChild(svgEl("text", {
                x: ex + 3, y: padT + 12,
                "font-size": 10,
                "font-weight": 600,
                fill: "#475569",
            }, `Eşik ${e}`));
        });
    }

    // Üyelik kümelerini çiz
    const kumeListesi = Object.entries(kumeler);
    kumeListesi.forEach(([ad, tanim]) => {
        const renk = renkHarita[ad] || { cizgi: "#2563eb", dolgu: "rgba(37, 99, 235, 0.14)" };
        const p = tanim.parametreler;
        const noktalar = tanim.tip === "ucgen"
            ? [[p[0], 0], [p[1], 1], [p[2], 0]]
            : [[p[0], 0], [p[1], 1], [p[2], 1], [p[3], 0]];

        const dolguNoktalari = noktalar.map(([x, y]) => `${olcekX(x).toFixed(1)},${olcekY(y).toFixed(1)}`).join(" ");
        svg.appendChild(svgEl("polygon", {
            points: dolguNoktalari,
            fill: renk.dolgu,
        }));

        const cizgiNoktalari = [[xMin, 0], ...noktalar, [xMax, 0]]
            .map(([x, y]) => `${olcekX(x).toFixed(1)},${olcekY(y).toFixed(1)}`)
            .join(" ");
        svg.appendChild(svgEl("polyline", {
            points: cizgiNoktalari,
            fill: "none",
            stroke: renk.cizgi,
            "stroke-width": 2,
            "stroke-linejoin": "round",
        }));
    });

    // Seçili hasta değeri için dik siyah kesikli çizgi
    if (aktifDeger !== null && aktifDeger !== undefined && Number.isFinite(aktifDeger)) {
        const sinirli = Math.min(Math.max(aktifDeger, xMin), xMax);
        const cx = olcekX(sinirli);
        svg.appendChild(svgEl("line", {
            x1: cx, y1: padT, x2: cx, y2: olcekY(0),
            stroke: "#0f172a",
            "stroke-width": 2,
            "stroke-dasharray": "4 3",
        }));
    }

    // Alt açıklama (legend)
    let lx = padL;
    const ly = h - 10;
    kumeListesi.forEach(([ad]) => {
        const renk = renkHarita[ad] || { cizgi: "#2563eb" };
        const etiket = ad.replaceAll("_", " ");
        svg.appendChild(svgEl("rect", { x: lx, y: ly - 9, width: 9, height: 9, rx: 2, fill: renk.cizgi }));
        svg.appendChild(svgEl("text", { x: lx + 13, y: ly - 1, "font-size": 10.5, fill: "#334155" }, etiket));
        lx += 24 + etiket.length * 6.2;
    });
}

function modul5GrafikleriGuncelle() {
    if (!durum.sistemBilgisi || !durum.sistemBilgisi.bulanik_kumeler.evren) return;
    const { evren, giris, cikis } = durum.sistemBilgisi.bulanik_kumeler;
    const b = durum.sonBulanik;

    const mavi = { cizgi: "#2563eb", dolgu: "rgba(37, 99, 235, 0.14)" };
    const yesil = { cizgi: "#16a34a", dolgu: "rgba(22, 163, 74, 0.14)" };
    const sari = { cizgi: "#d97706", dolgu: "rgba(217, 119, 6, 0.14)" };
    const turuncu = { cizgi: "#ea580c", dolgu: "rgba(234, 88, 12, 0.14)" };
    const kirmizi = { cizgi: "#dc2626", dolgu: "rgba(220, 38, 38, 0.14)" };

    uyelikGrafigiCiz(
        "svg-m5-ates",
        evren.ates,
        giris.ates,
        { Dusuk: mavi, Normal: yesil, Hafif_Ates: sari, Yuksek_Ates: kirmizi },
        b ? b.sinirli_girisler.ates : null
    );
    uyelikGrafigiCiz(
        "svg-m5-nabiz",
        evren.nabiz,
        giris.nabiz,
        { Dusuk: mavi, Normal: yesil, Tasikardi: kirmizi },
        b ? b.sinirli_girisler.nabiz : null
    );
    uyelikGrafigiCiz(
        "svg-m5-agri",
        evren.agri_seviyesi,
        giris.agri_seviyesi,
        { Hafif: yesil, Orta: sari, Siddetli: kirmizi },
        b ? b.sinirli_girisler.agri_seviyesi : null
    );
    uyelikGrafigiCiz(
        "svg-m5-aciliyet",
        evren.aciliyet,
        cikis,
        { Dusuk: yesil, Orta: sari, Yuksek: turuncu, Kritik: kirmizi },
        b ? b.aciliyet_skoru : null,
        [30, 60, 80]
    );
}

function modul5TabloGuncelle() {
    if (!durum.sistemBilgisi) return;
    modul5GrafikleriGuncelle();
    const b = durum.sonBulanik;

    const sonucOzet = document.getElementById("modul5-sonuc-ozet");
    const cikisOzet = document.getElementById("modul5-cikis-ozet");

    if (b) {
        const t = b.triyaj;
        sonucOzet.innerHTML = `<strong>Sonuç:</strong> Aciliyet Skoru = <strong>${b.aciliyet_skoru} / 100</strong>
            <span class="rozet ${triyajRozetSinifi(t.renk_kodu)}">${t.seviye} (${t.renk_kodu})</span>
            — ${t.aciklama} &nbsp;|&nbsp; Pay/Payda: ${b.durulastirma.pay} / ${b.durulastirma.payda}`;

        const aktifCikis = Object.entries(b.cikis_kuvvetleri)
            .filter(([, v]) => v > 0)
            .map(([k, v]) => `${k}=${v.toFixed(2)}`)
            .join(", ");
        cikisOzet.textContent = `Tetiklenen ${b.tetiklenen_kurallar.length} kural | Birleştirilmiş çıkış zarfı (MAX): ${aktifCikis || "Yok"}`;
    }

    let kumeHtml = `<table><thead><tr><th>Değişken</th><th>Küme</th><th>Tip</th><th>Parametreler</th><th>Anlık Üyelik (μ)</th></tr></thead><tbody>`;
    for (const [degisken, kumeler] of Object.entries(durum.sistemBilgisi.bulanik_kumeler.giris)) {
        for (const [ad, tanim] of Object.entries(kumeler)) {
            const mu = b ? b.uyelik_dereceleri[degisken][ad] : null;
            const aktif = mu !== null && mu > 0;
            const satirSinif = b ? (aktif ? "satir-tetiklendi" : "satir-pasif") : "";
            const muHucre = mu === null ? "-" : (aktif ? `<span class="rozet rozet-yesil">${mu.toFixed(2)}</span>` : "0.00");

            kumeHtml += `<tr class="${satirSinif}">
                <td>${degisken}</td><td>${ad}</td><td>${tanim.tip}</td><td>(${tanim.parametreler.join(", ")})</td><td>${muHucre}</td>
            </tr>`;
        }
    }
    for (const [ad, tanim] of Object.entries(durum.sistemBilgisi.bulanik_kumeler.cikis)) {
        const alfa = b ? b.cikis_kuvvetleri[ad] : null;
        const aktif = alfa !== null && alfa > 0;
        const satirSinif = b ? (aktif ? "satir-vurgulu" : "satir-pasif") : "";
        const alfaHucre = alfa === null ? "-" : (aktif ? `<span class="rozet rozet-mavi">MAX: ${alfa.toFixed(2)}</span>` : "0.00");

        kumeHtml += `<tr class="${satirSinif}">
            <td>aciliyet (çıkış)</td><td>${ad}</td><td>${tanim.tip}</td><td>(${tanim.parametreler.join(", ")})</td><td>${alfaHucre}</td>
        </tr>`;
    }
    kumeHtml += "</tbody></table>";
    document.getElementById("modul5-kumeler-tablo").innerHTML = kumeHtml;

    const tetikHarita = {};
    if (b) {
        b.tetiklenen_kurallar.forEach((k) => {
            tetikHarita[k.kural_id] = k.atesleme_derecesi;
        });
    }

    let kuralHtml = `<table><thead><tr><th>Kod</th><th>Ateş</th><th>Nabız</th><th>Ağrı</th><th>Aciliyet</th><th>Ateşleme (α = min)</th></tr></thead><tbody>`;
    durum.sistemBilgisi.bulanik_kurallar.forEach((k) => {
        const alfa = tetikHarita[k.kural_id];
        const aktif = alfa !== undefined;
        const satirSinif = b ? (aktif ? "satir-tetiklendi" : "satir-pasif") : "";
        const alfaHucre = !b ? "-" : (aktif ? `<span class="rozet rozet-yesil">${alfa.toFixed(2)}</span>` : "0.00");

        kuralHtml += `<tr class="${satirSinif}">
            <td><strong>${k.kural_id}</strong></td>
            <td>${k.kosullar.ates}</td>
            <td>${k.kosullar.nabiz}</td>
            <td>${k.kosullar.agri_seviyesi}</td>
            <td>${k.sonuc}</td>
            <td>${alfaHucre}</td>
        </tr>`;
    });
    kuralHtml += "</tbody></table>";
    document.getElementById("modul5-kurallar-tablo").innerHTML = kuralHtml;
}

function formuDoldur(vaka) {
    document.getElementById("hasta-id").value = vaka.hasta_id || "H-001";
    document.getElementById("ad-soyad").value = vaka.ad_soyad || "Hasta";
    document.getElementById("yas").value = vaka.yas;
    document.getElementById("ates").value = vaka.ates;
    document.getElementById("nabiz").value = vaka.nabiz;
    document.getElementById("agri").value = vaka.agri_seviyesi;
    document.getElementById("baslangic-konumu").value = vaka.baslangic_konumu || "Acil_Giris";
    document.getElementById("sistolik").value = vaka.sistolik_tansiyon ?? "";
    document.getElementById("diyastolik").value = vaka.diyastolik_tansiyon ?? "";

    const tahlil = vaka.tahlil_sonuclari || {};
    document.getElementById("wbc").value = tahlil.wbc ?? "";
    document.getElementById("crp").value = tahlil.crp ?? "";
    document.getElementById("hemoglobin").value = tahlil.hemoglobin ?? "";
}

function formVerisiniOku() {
    const wbcVal = document.getElementById("wbc").value;
    const crpVal = document.getElementById("crp").value;
    const hbVal = document.getElementById("hemoglobin").value;
    let tahlil = null;
    if (wbcVal !== "" || crpVal !== "" || hbVal !== "") {
        tahlil = {};
        if (wbcVal !== "") tahlil.wbc = Number(wbcVal);
        if (crpVal !== "") tahlil.crp = Number(crpVal);
        if (hbVal !== "") tahlil.hemoglobin = Number(hbVal);
    }

    const sistolikVal = document.getElementById("sistolik").value;
    const diyastolikVal = document.getElementById("diyastolik").value;

    return {
        hasta_id: document.getElementById("hasta-id").value.trim() || "H-001",
        ad_soyad: document.getElementById("ad-soyad").value.trim() || "Hasta",
        yas: Number(document.getElementById("yas").value),
        ates: Number(document.getElementById("ates").value),
        nabiz: Number(document.getElementById("nabiz").value),
        agri_seviyesi: Number(document.getElementById("agri").value),
        baslangic_konumu: document.getElementById("baslangic-konumu").value,
        sistolik_tansiyon: sistolikVal !== "" ? Number(sistolikVal) : null,
        diyastolik_tansiyon: diyastolikVal !== "" ? Number(diyastolikVal) : null,
        tahlil_sonuclari: tahlil,
        arama_algoritmasi: document.getElementById("algoritma-secim").value,
        sezgisel: document.getElementById("sezgisel-secim").value,
        kaynak_derinligi: Number(document.getElementById("derinlik-secim").value),
    };
}

async function hastaAnaliziCalistir() {
    hataGoster("");
    const istek = formVerisiniOku();

    const yanit = await fetch("/api/hasta-analiz", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(istek),
    });

    const veri = await yanit.json();
    if (!yanit.ok) {
        const mesaj = Array.isArray(veri.detail)
            ? veri.detail.map((d) => d.msg).join(", ")
            : (veri.detail || "Analiz sırasında hata oluştu.");
        hataGoster(mesaj);
        return;
    }

    durum.sonAnaliz = veri;
    durum.sonBulanik = veri.modul5_fuzzy;

    // Modül 5 hızlı test alanlarını senkronize et
    document.getElementById("m5-ates").value = istek.ates;
    document.getElementById("m5-nabiz").value = istek.nabiz;
    document.getElementById("m5-agri").value = istek.agri_seviyesi;

    const m5 = veri.modul5_fuzzy;
    const m4 = veri.modul4_cikarim;
    const m2 = veri.modul2_navigasyon;
    const m3 = veri.modul3_kaynak;

    const triyaj = m5.triyaj;
    document.getElementById("kpi-fuzzy-skor").innerHTML =
        `${m5.aciliyet_skoru} / 100 <span class="rozet ${triyajRozetSinifi(triyaj.renk_kodu)}">${triyaj.seviye}</span>`;
    document.getElementById("kpi-fuzzy-alt").textContent = `${triyaj.renk_kodu} Kod — ${triyaj.aciklama}`;

    document.getElementById("kpi-tani").textContent = kisaDugumAdi(m4.karar.hedef_birim);
    document.getElementById("kpi-birim").textContent = m4.karar.on_tani;

    document.getElementById("kpi-rota-maliyet").textContent = `Maliyet: ${m2.toplam_maliyet ?? "-"}`;
    document.getElementById("kpi-rota-yol").textContent = m2.rota ? m2.rota.map(kisaDugumAdi).join(" → ") : "Rota bulunamadı";

    document.getElementById("kpi-kaynak-slot").textContent = `Slot ${m3.alfa_beta.secilen_slot} (Puan: ${m3.alfa_beta.puan})`;
    document.getElementById("kpi-kaynak-alt").textContent = `${m3.budanan_dugum} düğüm budandı (%${m3.arama_tasarrufu_yuzde})`;

    // Modül 5 Üyelikleri
    const uyelikKutu = document.getElementById("fuzzy-uyelikler");
    uyelikKutu.innerHTML = "";
    const etiketler = { ates: "Ateş", nabiz: "Nabız", agri_seviyesi: "Ağrı" };
    for (const [degisken, kumeler] of Object.entries(m5.uyelik_dereceleri)) {
        const aktifler = Object.entries(kumeler).filter(([, mu]) => mu > 0);
        const baslik = document.createElement("div");
        baslik.style.fontWeight = "600";
        baslik.style.fontSize = "0.84rem";
        baslik.style.marginTop = "8px";
        baslik.textContent = etiketler[degisken] || degisken;
        uyelikKutu.appendChild(baslik);

        aktifler.forEach(([terim, mu]) => {
            const satir = document.createElement("div");
            satir.className = "bar-satir";
            satir.innerHTML = `<div class="bar-ust"><span>${terim.replaceAll("_", " ")}</span><span>${mu.toFixed(2)}</span></div>
                <div class="bar-zemin"><div class="bar-dolgu" style="width:${(mu * 100).toFixed(0)}%"></div></div>`;
            uyelikKutu.appendChild(satir);
        });
    }

    const kuralKutu = document.getElementById("fuzzy-kurallar");
    kuralKutu.innerHTML = `<div style="font-weight:600;font-size:0.84rem;margin-bottom:4px;">Tetiklenen Kurallar (${m5.tetiklenen_kurallar.length})</div>`;
    m5.tetiklenen_kurallar.slice(0, 5).forEach((k) => {
        const div = document.createElement("div");
        div.className = "kucuk-not";
        div.textContent = `${k.kural_id}: Ateş=${k.kosullar.ates}, Nabız=${k.kosullar.nabiz}, Ağrı=${k.kosullar.agri_seviyesi} → ${k.sonuc} (α=${k.atesleme_derecesi})`;
        kuralKutu.appendChild(div);
    });

    centroidEgrisiCiz(m5.durulastirma.egri, m5.aciliyet_skoru);
    document.getElementById("centroid-ozet").textContent =
        `Pay / Payda: ${m5.durulastirma.pay} / ${m5.durulastirma.payda} (${m5.durulastirma.ornek_sayisi} nokta)`;

    // Modül 4
    modul4AdimlariGoster(m4);

    // Modül 2
    hastaneGrafiCiz("svg-hastane-canli", m2.rota);
    document.getElementById("canli-rota-detay").textContent =
        `${m2.algoritma} — Genişletilen düğüm: ${m2.genisletilen_dugum_sayisi} | OPEN: [${m2.open_list.join(", ")}] | CLOSED: [${m2.closed_list.join(", ")}]`;
    document.getElementById("canli-modul2-tablo").innerHTML = modul2TabloOlustur(veri.modul2_karsilastirma, m2.algoritma);

    // Modül 3
    // DEGISIKLIK: hastaya özel slot tablosu eklendi (slot değerleri Modül 5 aciliyet skoruna göre hesaplanır)
    const slotSatirlari = Object.entries(m3.slotlar).map(([slot, [mx, mn]]) => {
        const secili = slot === m3.alfa_beta.secilen_slot ? ' class="satir-vurgulu"' : "";
        const zaman = m3.slot_zamanlari ? m3.slot_zamanlari[slot] : "";
        return `<tr${secili}><td><strong>${slot}</strong></td><td>${zaman}</td><td>${mx}</td><td>${mn}</td></tr>`;
    }).join("");
    document.getElementById("canli-modul3-ozet").innerHTML = `
        <p class="kucuk-not" style="margin-top: 0;">Aciliyet skoru <strong>${m3.aciliyet_skoru ?? "-"}</strong> →
        Acil (MAX) değeri = (skor / 100) × zaman ağırlığı − kaynak maliyeti &nbsp;|&nbsp; Planlı (MIN) değerleri sabit</p>
        <table style="margin-bottom: 10px;">
            <thead><tr><th>Slot</th><th>Zaman</th><th>Acil Servis (MAX)</th><th>Planlı Operasyon (MIN)</th></tr></thead>
            <tbody>${slotSatirlari}</tbody>
        </table>
        <table>
            <thead><tr><th>Derinlik</th><th>Seçilen Slot</th><th>Puan</th><th>Minimax Düğüm</th><th>Alfa-Beta Düğüm</th><th>Budanan</th><th>Tasarruf</th></tr></thead>
            <tbody><tr>
                <td>${m3.derinlik}</td>
                <td><strong>${m3.alfa_beta.secilen_slot}</strong></td>
                <td>${m3.alfa_beta.puan}</td>
                <td>${m3.minimax.ziyaret_edilen_dugum}</td>
                <td>${m3.alfa_beta.ziyaret_edilen_dugum}</td>
                <td>${m3.budanan_dugum}</td>
                <td><span class="rozet rozet-yesil">%${m3.arama_tasarrufu_yuzde}</span></td>
            </tr></tbody>
        </table>`;

    // Diğer modül sekmelerindeki dinamik vurguları güncelle
    modul1Guncelle();
    modul3TabloGuncelle();
    modul4TabloGuncelle();
    geriZincirlemeHedefleriniDoldur();
    modul5TabloGuncelle();
}

async function modul5HizliHesapla() {
    hataGoster("");
    const ates = Number(document.getElementById("m5-ates").value);
    const nabiz = Number(document.getElementById("m5-nabiz").value);
    const agri = Number(document.getElementById("m5-agri").value);

    const yanit = await fetch("/api/bulanik-hesapla", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ates, nabiz, agri_seviyesi: agri }),
    });
    const veri = await yanit.json();
    if (!yanit.ok) {
        const mesaj = Array.isArray(veri.detail)
            ? veri.detail.map((d) => d.msg).join(", ")
            : (veri.detail || "Bulanık hesaplama sırasında hata oluştu.");
        hataGoster(mesaj);
        return;
    }
    durum.sonBulanik = veri;
    modul5TabloGuncelle();
}

async function navigasyonLabCalistir() {
    hataGoster("");
    const baslangic = document.getElementById("lab-baslangic").value;
    const hedef = document.getElementById("lab-hedef").value;
    const [alg, sez] = document.getElementById("lab-algoritma").value.split("|");

    const yanit = await fetch("/api/rota-karsilastir", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            baslangic,
            hedef,
            secili_algoritma: alg,
            secili_sezgisel: sez,
        }),
    });
    const veri = await yanit.json();
    if (!yanit.ok) {
        const mesaj = Array.isArray(veri.detail)
            ? veri.detail.map((d) => d.msg).join(", ")
            : (veri.detail || "Karşılaştırma sırasında hata oluştu.");
        hataGoster(mesaj);
        return;
    }

    hastaneGrafiCiz("svg-hastane-lab", veri.secili_sonuc.rota);
    modul2BarCiz(veri.karsilastirma);
    document.getElementById("lab-karsilastirma-tablo").innerHTML = modul2TabloOlustur(
        veri.karsilastirma,
        veri.secili_sonuc.algoritma
    );

    let sezHtml = `<table><thead><tr><th>Düğüm</th><th>Manhattan</th><th>SLD</th><th>Gerçek (h*)</th><th>h ≤ h*</th></tr></thead><tbody>`;
    veri.sezgisel_tablosu.forEach((r) => {
        const badge = r.kabul_edilebilir ? '<span class="rozet rozet-yesil">Evet</span>' : '<span class="rozet rozet-kirmizi">Hayır</span>';
        sezHtml += `<tr><td>${kisaDugumAdi(r.dugum)}</td><td>${r.manhattan}</td><td>${r.sld}</td><td>${r.gercek_maliyet ?? "-"}</td><td>${badge}</td></tr>`;
    });
    sezHtml += "</tbody></table>";
    document.getElementById("lab-sezgisel-tablo").innerHTML = sezHtml;

    const adimlar = veri.secili_sonuc.adim_izi;
    if (!adimlar || adimlar.length === 0) {
        document.getElementById("lab-adim-izi").innerHTML =
            `<p class="kucuk-not">${veri.secili_sonuc.algoritma} için kalan OPEN: [${veri.secili_sonuc.open_list.join(", ")}] | CLOSED: [${veri.secili_sonuc.closed_list.join(", ")}]</p>`;
    } else {
        let izHtml = `<table><thead><tr><th>Adım</th><th>Genişletilen</th><th>g</th><th>h</th><th>f</th><th>OPEN</th></tr></thead><tbody>`;
        adimlar.forEach((a) => {
            izHtml += `<tr><td>${a.adim}</td><td>${kisaDugumAdi(a.genisletilen)}</td><td>${a.g}</td><td>${a.h}</td><td>${a.f}</td><td>${a.open.map(kisaDugumAdi).join(", ")}</td></tr>`;
        });
        izHtml += "</tbody></table>";
        document.getElementById("lab-adim-izi").innerHTML = izHtml;
    }
}

async function navigasyonGenelOzetCalistir() {
    const yanit = await fetch("/api/navigasyon-ozet");
    const veri = await yanit.json();

    document.getElementById("lab-genel-ozet-kart").style.display = "block";
    let html = `<table><thead><tr>
        <th>Yöntem</th><th>Ort. Maliyet</th><th>Ort. Düğüm</th><th>Ort. Süre (ms)</th><th>Optimal Oranı</th>
    </tr></thead><tbody>`;
    veri.ozet.forEach((s) => {
        html += `<tr>
            <td>${s.algoritma}</td>
            <td>${s.ort_maliyet}</td>
            <td>${s.ort_genisletilen}</td>
            <td>${s.ort_sure_ms}</td>
            <td>${s.optimal_sayisi}/${s.toplam_cift} (%${s.optimal_yuzde})</td>
        </tr>`;
    });
    html += "</tbody></table>";
    document.getElementById("lab-genel-ozet-tablo").innerHTML = html;
}

async function modul3Yukle() {
    const yanit = await fetch("/api/kaynak-analiz");
    durum.modul3Analiz = await yanit.json();
    modul3TabloGuncelle();
}

// Modül 4 (Ek): Geriye doğru zincirleme sorgusu
function geriZincirlemeHedefleriniDoldur() {
    const sel = document.getElementById("gz-hedef");
    if (sel.options.length > 0) return; // listeyi bir kez doldur, kullanıcının seçimini koru
    sel.innerHTML = "";
    (durum.sistemBilgisi.geri_zincirleme_hedefleri || []).forEach((h) => {
        const opt = document.createElement("option");
        opt.value = h.hedef;
        opt.textContent = `${h.kural_id} – ${h.aciklama} (${h.sonuc_tipi})`;
        sel.appendChild(opt);
    });
    sel.value = "kardiyak_risk_suphesi";
}

function ispatSatiriniRenklendir(satir) {
    const guvenli = satir.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    return guvenli
        .replace("[EVET]", '<span class="gz-evet">[EVET]</span>')
        .replace("[HAYIR]", '<span class="gz-hayir">[HAYIR]</span>')
        .replace("[BILINMIYOR]", '<span class="gz-bilinmiyor">[BILINMIYOR]</span>')
        .replace(/(\(budandi.*\))/, '<span class="gz-budama">$1</span>');
}

async function geriZincirlemeSorgula() {
    hataGoster("");
    const form = formVerisiniOku();
    const istek = {
        hedef: document.getElementById("gz-hedef").value,
        hasta_id: form.hasta_id,
        ad_soyad: form.ad_soyad,
        yas: form.yas,
        ates: form.ates,
        nabiz: form.nabiz,
        agri_seviyesi: form.agri_seviyesi,
        sistolik_tansiyon: form.sistolik_tansiyon,
        diyastolik_tansiyon: form.diyastolik_tansiyon,
        tahlil_sonuclari: form.tahlil_sonuclari,
    };

    const yanit = await fetch("/api/geri-zincirleme", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(istek),
    });
    const veri = await yanit.json();
    if (!yanit.ok) {
        hataGoster("Geriye zincirleme hatası: " + JSON.stringify(veri.detail));
        return;
    }

    const rozet = veri.sonuc === true ? "rozet-yesil" : veri.sonuc === false ? "rozet-kirmizi" : "rozet-sari";
    document.getElementById("gz-ozet").innerHTML = `
        <div><strong>${form.ad_soyad}</strong> için <code>${veri.hedef}</code> doğru mu?
        <span class="rozet ${rozet}">${veri.sonuc_metni}</span></div>`;

    // İlk satır soru, son satır cevap; aradaki satırlar ağaç
    const agacSatirlari = veri.aciklama.slice(1, -1);
    document.getElementById("gz-agac").innerHTML = agacSatirlari.map(ispatSatiriniRenklendir).join("\n");

    const k = veri.karsilastirma;
    const g = veri.tum_nihai_hedefler;
    const ileri = veri.ileri_zincirleme_karari;
    document.getElementById("gz-karsilastirma").innerHTML = `
        <table><thead><tr><th>Ölçüt</th><th>Geri (Hedef Odaklı)</th><th>İleri (Veri Odaklı)</th></tr></thead>
        <tbody>
            <tr><td>Kontrol edilen kural sayısı</td><td><strong>${k.geri_kontrol_edilen_kural}</strong></td><td>${k.ileri_kontrol_edilen_kural}</td></tr>
            <tr><td>Kontrol edilen / tetiklenen kurallar</td><td>${k.geri_denenen_kurallar.join(" → ") || "-"}</td><td>${k.ileri_tetiklenen_kurallar.join(", ") || "-"}</td></tr>
            <tr><td>Bu hedef için sonuç aynı mı?</td><td colspan="2">${k.ileri_sonucu_ayni ? "Evet" : "Hayır (eksik veri: geri zincirleme BİLİNMİYOR der)"}</td></tr>
            <tr><td>Arama tasarrufu</td><td colspan="2"><strong>%${k.tasarruf_yuzde}</strong></td></tr>
            <tr><td>Tüm nihai hedefler sorgulanınca karar</td><td>${g.karar.kural_id || "Yok"} → ${kisaDugumAdi(g.karar.hedef_birim)} (${g.kontrol_edilen_kural} kontrol)</td><td>${ileri.kural_id || "Yok"} → ${kisaDugumAdi(ileri.hedef_birim)}</td></tr>
            <tr><td>Kararlar tutarlı mı?</td><td colspan="2">${veri.kararlar_tutarli ? '<span class="rozet rozet-yesil">Tutarlı</span>' : '<span class="rozet rozet-kirmizi">Farklı</span>'}</td></tr>
        </tbody></table>`;
}

async function baslat() {
    sekmeKur();

    const [sistemR, senaryoR] = await Promise.all([
        fetch("/api/sistem-bilgisi"),
        fetch("/api/hazir-senaryolar"),
    ]);

    durum.sistemBilgisi = await sistemR.json();
    const senaryoVeri = await senaryoR.json();
    durum.senaryolar = senaryoVeri.senaryolar;

    const dugumler = Object.keys(durum.sistemBilgisi.hastane_grafi);
    ["baslangic-konumu", "lab-baslangic", "lab-hedef"].forEach((id) => {
        const sel = document.getElementById(id);
        sel.innerHTML = "";
        dugumler.forEach((d) => {
            const opt = document.createElement("option");
            opt.value = d;
            opt.textContent = kisaDugumAdi(d);
            sel.appendChild(opt);
        });
    });
    document.getElementById("baslangic-konumu").value = "Acil_Giris";
    document.getElementById("lab-baslangic").value = "Acil_Giris";
    document.getElementById("lab-hedef").value = "Ameliyathane_Kat2";

    const senaryoSel = document.getElementById("hazir-senaryo");
    const bosOpt = document.createElement("option");
    bosOpt.value = "";
    bosOpt.textContent = "-- Hazır Senaryo Seçin --";
    senaryoSel.appendChild(bosOpt);

    durum.senaryolar.forEach((s, i) => {
        const opt = document.createElement("option");
        opt.value = String(i);
        opt.textContent = s.senaryo_adi;
        senaryoSel.appendChild(opt);
    });
    senaryoSel.value = "0";

    senaryoSel.addEventListener("change", () => {
        if (senaryoSel.value === "") return;
        const secilen = durum.senaryolar[Number(senaryoSel.value)];
        formuDoldur(secilen);
        hastaAnaliziCalistir();
    });

    document.getElementById("btn-rastgele-vaka").addEventListener("click", async () => {
        const r = await fetch("/api/rastgele-vaka");
        const vaka = await r.json();
        senaryoSel.value = "";
        formuDoldur(vaka);
        hastaAnaliziCalistir();
    });

    document.getElementById("hasta-formu").addEventListener("input", () => {
        senaryoSel.value = "";
    });

    document.getElementById("hasta-formu").addEventListener("submit", (e) => {
        e.preventDefault();
        hastaAnaliziCalistir();
    });

    document.getElementById("btn-lab-karsilastir").addEventListener("click", navigasyonLabCalistir);
    document.getElementById("btn-lab-ozet").addEventListener("click", navigasyonGenelOzetCalistir);
    document.getElementById("btn-m5-hesapla").addEventListener("click", modul5HizliHesapla);
    document.getElementById("btn-gz-sorgula").addEventListener("click", geriZincirlemeSorgula);

    modul1Guncelle();
    modul4TabloGuncelle();
    geriZincirlemeHedefleriniDoldur();
    modul5TabloGuncelle();

    await Promise.all([
        modul3Yukle(),
        navigasyonLabCalistir(),
    ]);
    await hastaAnaliziCalistir();
}

baslat().catch((err) => {
    hataGoster("Başlatma hatası: " + err.message);
});
