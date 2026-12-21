#!/usr/bin/env python3
"""AliKa içerik deposu kalite kapısı.

Her turkiye/*/*/*.jsonl, japonya/*/*/*.jsonl ve kore/*/*/*.jsonl paketini uygulamanın doğrulayıcısıyla (dogrulayici/tools/pack_validate.py) denetler.
- HATA: bilinen-bulgular.json'da kayıtlı olmayan her HATA kapıyı düşürür (yeni hata yok kuralı).
  Bilinen bulgular uygulama ekibine raporlanmış yanlış alarmlardır; düzeldikçe listeden çıkar.
- ilkokul/gorsel-etkinlikler/*.jsonl görsel etkinlik paketleri ders paketi değildir (pack_validate kuralları uymaz);
  her sorusu uygulamanın visualChoice sözleşmesinden (dogrulayici/windows/visual_choice.py) geçmeli. Bilinen bulgu yoktur.
- ilkokul/yas/*.jsonl (yaş paketleri) ve ilkokul/bilsem/*.jsonl Question/Note 2.2 paketleridir: ders paketleri gibi
  pack_validate'ten geçer (aynı bilinen bulgular kuralı). Yaş aralığı paket başlığındaki ageBand'den çıkar.
- ilkokul/ses/<paket>-ses.zip: yaş paketinin anlatım sesi (narration-assets.json + MP3). Uygulamanın ses paketi
  sınırları (en çok 1000 dosya, 32 MB) ve dosya başına sha256 denetlenir; eşi olan yaş paketindeki her narration
  assetId zip'te bulunmalı.
- KATALOG.json: paket listesi, soru sayıları ve sha256 değerleri dosyalarla birebir olmalı.

Kullanım:
  python dogrulayici/kontrol.py               # denetle (CI)
  python dogrulayici/kontrol.py --katalog-yaz # yeni/ değişen paketten sonra KATALOG.json'u yeniden üret
  python dogrulayici/kontrol.py --temel-yaz   # bilinen bulguları şimdiki duruma eşitle (yalnız onaylı yanlış alarmlar için)
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import zipfile
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
TEMEL = KOK / "dogrulayici" / "bilinen-bulgular.json"
KATALOG = KOK / "KATALOG.json"
# Ülke klasörleri katalog sırasıyla: klasör → (ad, kapsam). Yeni ülke buraya eklenir.
ULKELER = {"turkiye": ("Türkiye", "ortaokul 5–8"), "japonya": ("Japonya", "中学校 1–3 (7–9. sınıf)"),
           "kore": ("Güney Kore", "중학교 1–3 (7–9. sınıf)")}

_spec = importlib.util.spec_from_file_location("pack_validate", KOK / "dogrulayici" / "tools" / "pack_validate.py")
pv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pv)
_vspec = importlib.util.spec_from_file_location("visual_choice", KOK / "dogrulayici" / "windows" / "visual_choice.py")
vc = importlib.util.module_from_spec(_vspec)
_vspec.loader.exec_module(vc)


# İlkokul: görsel etkinlik (visualChoice sözleşmesi) ile Question/Note 2.2 paketleri (yaş paketleri, BİLSEM) ayrı.
GORSEL_KLASOR = "gorsel-etkinlikler"
SORU_KLASORLERI = ("yas", "bilsem")
SES_KLASOR = "ses"
SES_EN_COK_DOSYA = 1000
SES_EN_COK_BAYT = 32 * 1024 * 1024


def paketler() -> list[Path]:
    return [yol for ulke in ULKELER for yol in sorted((KOK / ulke).glob("*/*/*.jsonl"))]


def ilkokul_soru_paketleri() -> list[Path]:
    return [yol for k in SORU_KLASORLERI for yol in sorted((KOK / "ilkokul" / k).glob("*.jsonl"))]


def denetlenen_paketler() -> list[Path]:
    """pack_validate'ten geçen bütün paketler: ülke ders paketleri + ilkokul yaş/BİLSEM paketleri."""
    return paketler() + ilkokul_soru_paketleri()


def ilkokul_paketleri() -> list[Path]:
    return sorted((KOK / "ilkokul" / GORSEL_KLASOR).glob("*.jsonl"))


def ses_paketleri() -> list[Path]:
    return sorted((KOK / "ilkokul" / SES_KLASOR).glob("*-ses.zip"))


def ses_esi(zip_yolu: Path) -> Path:
    """Ses ZIP'ini aynı adlı yaş veya BİLSEM soru paketiyle eşleştir."""
    ad = zip_yolu.name[:-len("-ses.zip")] + ".jsonl"
    adaylar = [KOK / "ilkokul" / klasor / ad for klasor in SORU_KLASORLERI]
    bulunan = [p for p in adaylar if p.is_file()]
    if len(bulunan) > 1:
        raise ValueError(f"Birden fazla eşleşme: {ad}")
    return bulunan[0] if bulunan else adaylar[0]


def yas_araligi(bas: dict) -> list:
    """Paket ageBand [alt, üst) → katalog [en küçük, en büyük] yaş (ör. [6, 7] → [6, 6]; BİLSEM [6, 10] → [6, 9])."""
    band = bas.get("ageBand")
    if not (isinstance(band, list) and len(band) == 2 and all(isinstance(x, int) for x in band) and band[0] < band[1]):
        return None
    return [band[0], band[1] - 1]


def narration_kimlikleri(satir: list[dict]) -> set:
    gerek = set()
    for r in satir:
        n = r.get("narration")
        if isinstance(n, dict):
            gerek.update(x for x in (n.get("stem"), n.get("feedback")) if isinstance(x, str) and x)
            gerek.update(x for x in (n.get("choices") or []) if isinstance(x, str) and x)
    return gerek


def ses_okur(zip_yolu: Path) -> tuple[list[dict], list[str]]:
    """(varlık listesi, hatalar): narration-assets.json, dosya sayısı/boyutu, dosya başına sha256."""
    hatalar = []
    try:
        with zipfile.ZipFile(zip_yolu) as z:
            varliklar = json.loads(z.read("narration-assets.json").decode("utf-8")).get("assets")
            if not isinstance(varliklar, list) or not varliklar:
                return [], ["narration-assets.json assets boş"]
            if len(varliklar) > SES_EN_COK_DOSYA:
                hatalar.append(f"{len(varliklar)} dosya > {SES_EN_COK_DOSYA}")
            toplam, yollar = 0, set()
            for a in varliklar:
                yol, kim = a.get("path"), a.get("assetId")
                if not (isinstance(yol, str) and yol.startswith("assets/narration/") and yol.endswith(".mp3")):
                    hatalar.append(f"{kim}: path geçersiz")
                    continue
                veri = z.read(yol)
                toplam += len(veri)
                yollar.add(yol)
                if hashlib.sha256(veri).hexdigest() != a.get("sha256"):
                    hatalar.append(f"{kim}: sha256 uyuşmuyor")
                if not isinstance(a.get("durationMs"), int) or a["durationMs"] <= 0:
                    hatalar.append(f"{kim}: durationMs yok")
            fazla = {n for n in z.namelist() if n.startswith("assets/")} - yollar
            if fazla:
                hatalar.append(f"manifestte olmayan {len(fazla)} dosya")
            if toplam > SES_EN_COK_BAYT:
                hatalar.append(f"toplam {toplam} bayt > {SES_EN_COK_BAYT}")
            return varliklar, hatalar
    except (zipfile.BadZipFile, KeyError, json.JSONDecodeError, UnicodeDecodeError) as e:
        return [], [f"okunamadı: {e}"]


def ses_hatalari() -> list[str]:
    hatalar = []
    for z in ses_paketleri():
        rel = z.relative_to(KOK).as_posix()
        varliklar, h = ses_okur(z)
        hatalar += [f"{rel}|{x}" for x in h]
        es = ses_esi(z)
        if not es.exists():
            hatalar.append(f"{rel}|eşi olan yaş paketi yok: {es.relative_to(KOK).as_posix()}")
            continue
        eksik = narration_kimlikleri(kayitlar(es)) - {a.get("assetId") for a in varliklar}
        if eksik:
            hatalar.append(f"{rel}|yaş paketindeki {len(eksik)} narration assetId zip'te yok (ör. {sorted(eksik)[0]})")
    for yol in ilkokul_soru_paketleri():
        if narration_kimlikleri(kayitlar(yol)) and not (KOK / "ilkokul" / SES_KLASOR / (yol.stem + "-ses.zip")).exists():
            hatalar.append(f"{yol.relative_to(KOK).as_posix()}|narration var ama ses zip'i yok")
    return hatalar


def kayitlar(yol: Path) -> list[dict]:
    return [json.loads(s) for s in yol.read_text(encoding="utf-8").splitlines() if s.strip()]


def gorsel_hatalari() -> list[str]:
    """İlkokul görsel paketleri: pack başlığı, tekil id ve her sorunun visualChoice sözleşmesi."""
    hatalar = []
    for yol in ilkokul_paketleri():
        rel = yol.relative_to(KOK).as_posix()
        satir = kayitlar(yol)
        if not satir or satir[0].get("type") != "pack":
            hatalar.append(f"{rel}|paket|ilk satır pack başlığı değil")
            continue
        labels = satir[0].get("labels") or {}
        sorular = [r for r in satir if r.get("type") == "question"]
        if not sorular:
            hatalar.append(f"{rel}|paket|soru yok")
        idler: set = set()
        for r in sorular:
            kid = r.get("id")
            if kid in idler:
                hatalar.append(f"{rel}|{kid}|id tekrarı")
            idler.add(kid)
            try:
                vc.validate_visual_choice(r.get("visualChoice"), r.get("choices"), r.get("correct"), labels)
            except ValueError as e:
                hatalar.append(f"{rel}|{kid}|{e}")
    return hatalar


def kayit_kimligi(yol: Path) -> dict[int, str]:
    kim = {}
    for i, s in enumerate(yol.read_text(encoding="utf-8").splitlines(), 1):
        if s.strip():
            try:
                kim[i] = json.loads(s).get("id", "")
            except json.JSONDecodeError:
                kim[i] = ""
    return kim


def bulgular() -> tuple[set, int]:
    """(HATA anahtarları, UYARI sayısı). Anahtar: yol|kayıt kimliği|kural|mesaj — satır kaymasından etkilenmez."""
    hatalar, uyari = set(), 0
    for yol in denetlenen_paketler():
        kim = kayit_kimligi(yol)
        for b in pv.validate_file(yol):
            if b.seviye == "HATA":
                hatalar.add(f"{yol.relative_to(KOK).as_posix()}|{kim.get(b.satir, 'paket')}|{b.kural}|{b.mesaj}")
            elif b.seviye == "UYARI":
                uyari += 1
    return hatalar, uyari


def katalog_uret() -> dict:
    eski = json.loads(KATALOG.read_text(encoding="utf-8")) if KATALOG.exists() else {}
    liste = []
    for yol in paketler():
        veri = yol.read_bytes()
        satir = [json.loads(s) for s in veri.decode("utf-8").splitlines() if s.strip()]
        bas = next((r for r in satir if r.get("type") == "pack"), {})
        rel = yol.relative_to(KOK)
        liste.append({
            "yol": rel.as_posix(), "paketId": bas.get("id"), "sinif": int(rel.parts[1].split("-")[0]),
            "ders": bas.get("subject"), "dersKlasoru": rel.parts[2], "lang": bas.get("lang"),
            "schemaVersion": bas.get("schemaVersion"), "curriculum": bas.get("curriculum"),
            "soru": sum(1 for r in satir if r.get("type") == "question"),
            "not": sum(1 for r in satir if r.get("type") == "note"),
            "reviewStatus": bas.get("reviewStatus"), "sha256": hashlib.sha256(veri).hexdigest()})
    sira = list(ULKELER)
    liste.sort(key=lambda k: (sira.index(k["yol"].split("/")[0]), k["sinif"], k["dersKlasoru"], k["yol"]))
    ulkeler = [u for u in ULKELER if any(k["yol"].startswith(u + "/") for k in liste)]
    ilkokul = []
    for yol in ilkokul_paketleri():
        satir = kayitlar(yol)
        bas = next((r for r in satir if r.get("type") == "pack"), {})
        sorular = [r for r in satir if r.get("type") == "question"]
        yaslar = [r["ageBand"] for r in sorular if isinstance(r.get("ageBand"), list) and len(r["ageBand"]) == 2]
        rel = yol.relative_to(KOK)
        ilkokul.append({
            "yol": rel.as_posix(), "paketId": bas.get("id"), "tur": rel.parts[1], "lang": bas.get("lang"),
            "yas": [min(a for a, _ in yaslar), max(b for _, b in yaslar)] if yaslar else None,
            "soru": len(sorular), "reviewStatus": bas.get("reviewStatus"),
            "sha256": hashlib.sha256(yol.read_bytes()).hexdigest()})
    for yol in ilkokul_soru_paketleri():
        satir = kayitlar(yol)
        bas = next((r for r in satir if r.get("type") == "pack"), {})
        rel = yol.relative_to(KOK)
        ilkokul.append({
            "yol": rel.as_posix(), "paketId": bas.get("id"), "tur": rel.parts[1], "lang": bas.get("lang"),
            "yas": yas_araligi(bas), "sinif": bas.get("grade") if rel.parts[1] == "yas" else None,
            "ders": bas.get("subject"), "baslik": bas.get("title"),
            "soru": sum(1 for r in satir if r.get("type") == "question"),
            "not": sum(1 for r in satir if r.get("type") == "note"),
            "reviewStatus": bas.get("reviewStatus"), "sha256": hashlib.sha256(yol.read_bytes()).hexdigest()})
    for yol in ses_paketleri():
        es = ses_esi(yol)
        bas = next((r for r in kayitlar(es) if r.get("type") == "pack"), {}) if es.exists() else {}
        varliklar, _ = ses_okur(yol)
        ilkokul.append({
            "yol": yol.relative_to(KOK).as_posix(), "paketId": bas.get("id"), "tur": "narration",
            "yas": yas_araligi(bas), "dosya": len(varliklar),
            "sha256": hashlib.sha256(yol.read_bytes()).hexdigest()})
    return {"ulke": ", ".join(ULKELER[u][0] for u in ulkeler),
            "kapsam": "; ".join(f"{ULKELER[u][0]} {ULKELER[u][1]}" for u in ulkeler),
            "ogretimYili": eski.get("ogretimYili", "2026–2027"), "paketSayisi": len(liste),
            "soruSayisi": sum(k["soru"] for k in liste),
            "ulkeler": {u: {"ad": ULKELER[u][0], "paket": sum(1 for k in liste if k["yol"].startswith(u + "/")),
                            "soru": sum(k["soru"] for k in liste if k["yol"].startswith(u + "/"))} for u in ulkeler},
            "paketler": liste, "ilkokul": ilkokul}


def main(argv: list[str]) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if "--katalog-yaz" in argv:
        KATALOG.write_text(json.dumps(katalog_uret(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("KATALOG.json yazıldı")
        return 0
    hatalar, uyari = bulgular()
    if "--temel-yaz" in argv:
        TEMEL.write_text(json.dumps(sorted(hatalar), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"bilinen-bulgular.json: {len(hatalar)} kayıt")
        return 0
    temel = set(json.loads(TEMEL.read_text(encoding="utf-8"))) if TEMEL.exists() else set()
    yeni = sorted(hatalar - temel)
    duzelen = len(temel - hatalar)
    sorun = 0
    for h in yeni:
        print("YENİ HATA", h)
    sorun += len(yeni)
    gorsel = gorsel_hatalari()
    for h in gorsel:
        print("GÖRSEL HATA", h)
    sorun += len(gorsel)
    ses = ses_hatalari()
    for h in ses:
        print("SES HATA", h)
    sorun += len(ses)
    if KATALOG.exists():
        if json.loads(KATALOG.read_text(encoding="utf-8")) != katalog_uret():
            print("KATALOG.json dosyalarla uyuşmuyor: python dogrulayici/kontrol.py --katalog-yaz")
            sorun += 1
    else:
        print("KATALOG.json yok")
        sorun += 1
    print(f"paket {len(paketler())} + ilkokul yaş/BİLSEM {len(ilkokul_soru_paketleri())}, HATA {len(hatalar)} "
          f"(bilinen {len(hatalar) - len(yeni)}, yeni {len(yeni)}), düzelen bilinen {duzelen}, UYARI {uyari}")
    print(f"ilkokul görsel paket {len(ilkokul_paketleri())}, görsel HATA {len(gorsel)}")
    print(f"ilkokul ses paketi {len(ses_paketleri())}, ses HATA {len(ses)}")
    return 1 if sorun else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
