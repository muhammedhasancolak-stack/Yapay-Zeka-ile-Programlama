"""İşlem geçmişinin CSV olarak tutulması (TODO 06)."""
import csv
from datetime import datetime
from pathlib import Path

import config
from hatalar import UygulamaHatasi

SUTUNLAR = ["zaman", "dosya_adi", "dil", "durum", "sure_sn", "aciklama"]


def gecmis_yolu() -> Path:
    return config.LOG_KLASORU / "islem_gecmisi.csv"


def islem_kaydet(dosya_adi: str, dil: str, durum: str, sure: float, aciklama: str = "") -> None:
    """Bir satır ekler. Günlük yazılamazsa asıl işlemi durdurmaz, uyarı verir."""
    yol = gecmis_yolu()
    try:
        yol.parent.mkdir(parents=True, exist_ok=True)
        yeni = not yol.exists() or yol.stat().st_size == 0
        # utf-8-sig: Excel'in Türkçe karakterleri doğru açması için
        with open(yol, "a", encoding="utf-8-sig", newline="") as dosya:
            yazici = csv.writer(dosya)
            if yeni:
                yazici.writerow(SUTUNLAR)
            zaman = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            yazici.writerow([zaman, dosya_adi, dil, durum, f"{sure:.2f}", aciklama])
    except OSError as hata:
        print(f"[UYARI] İşlem geçmişi yazılamadı: {hata.strerror}")


def kayitlari_oku(adet: int) -> list[dict[str, str]]:
    """Son kayıtları eskiden yeniye döndürür."""
    yol = gecmis_yolu()
    if not yol.exists():
        return []
    try:
        with open(yol, encoding="utf-8-sig", newline="") as dosya:
            return list(csv.DictReader(dosya, restval=""))[-adet:]
    except (OSError, UnicodeDecodeError, csv.Error):
        raise UygulamaHatasi("İşlem geçmişi okunamadı.") from None


def gecmis_goster(adet: int = 5) -> None:
    kayitlar = kayitlari_oku(adet)
    if not kayitlar:
        print("Henüz işlem kaydı yok.")
        return
    print(f"Son {len(kayitlar)} kayıt:")
    for k in kayitlar:
        satir = f"{k['zaman']} | {k['durum']:<9} | {k['dosya_adi']} | {k['dil']} | {k['sure_sn']} sn"
        print(satir + (f" | {k['aciklama']}" if k["aciklama"] else ""))
