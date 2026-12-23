"""Kaynak dosyaları bulma ve değiştirmeden okuma (TODO 02)."""
import os
import re
from dataclasses import dataclass
from pathlib import Path

import config
from hatalar import DosyaAtlandi, UygulamaHatasi

# Koda gömülmüş olabilecek gizli bilgiler. Kesin bir tarama değildir; ek önlemdir.
GIZLI_BILGI_DESENLERI = [
    re.compile(r"\bsk-[A-Za-z0-9_-]{16,}"),
    re.compile(r"\bAIza[A-Za-z0-9_-]{30,}"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(
        r"(?i)(api_?key|password|passwd|secret|parola|sifre)\w*\s*=\s*[\"'][^\"'\s]{8,}[\"']"
    ),
]


@dataclass(frozen=True)
class KaynakDosya:
    ad: str  # belgelerde görünen göreli yol, "/" ayraçlı
    dil: str
    kod: str

    @property
    def satir_sayisi(self) -> int:
        return len(self.kod.splitlines())

    @property
    def karakter_sayisi(self) -> int:
        return len(self.kod)


def yol_coz(metin: str, klasor_mu: bool) -> Path:
    """Kullanıcının yazdığı yolu doğrular; varlığını ve türünü kontrol eder."""
    metin = metin.strip().strip("\"'")
    if not metin:
        raise UygulamaHatasi("Yol boş bırakılamaz.")
    yol = Path(metin).expanduser()
    if not yol.exists():
        raise UygulamaHatasi(f"Yol bulunamadı: {metin}")
    if klasor_mu and not yol.is_dir():
        raise UygulamaHatasi(f"Bu bir klasör değil: {metin}")
    if not klasor_mu and not yol.is_file():
        raise UygulamaHatasi(f"Bu bir dosya değil: {metin}")
    return yol


def dil_belirle(yol: Path) -> str | None:
    """Uzantıya göre programlama dilini döndürür; desteklenmiyorsa None."""
    return config.DILLER.get(Path(yol).suffix.lower())


def kaynak_dosya_oku(yol: Path, ad: str | None = None) -> KaynakDosya:
    """Dosyayı salt okunur açar. Uygun değilse nedenini içeren DosyaAtlandi yükseltir."""
    dil = dil_belirle(yol)
    if dil is None:
        raise DosyaAtlandi("Desteklenmeyen uzantı")
    try:
        # newline="" satır sonlarının dönüştürülmesini engeller.
        with open(yol, encoding="utf-8-sig", newline="") as dosya:
            kod = dosya.read()
    except UnicodeDecodeError:
        raise DosyaAtlandi("Okunamadı: UTF-8 metin değil") from None
    except OSError as hata:
        raise DosyaAtlandi(f"Okunamadı: {hata.strerror}") from None
    if not kod.strip():
        raise DosyaAtlandi("Dosya boş")
    if len(kod) > config.KARAKTER_SINIRI:
        raise DosyaAtlandi(
            f"Karakter sınırı aşıldı ({len(kod)} > {config.KARAKTER_SINIRI})"
        )
    if any(desen.search(kod) for desen in GIZLI_BILGI_DESENLERI):
        raise DosyaAtlandi("Gizli bilgi içeriyor olabilir; API'ye gönderilmedi")
    return KaynakDosya(ad or yol.name, dil, kod)


def dosyalari_tara(klasor: Path) -> list[tuple[Path, str]]:
    """Alt klasörler dahil tüm dosyaları (yol, görünen ad) olarak sıralı döndürür.

    Görünen ad seçilen klasörün adıyla başlar: src/temel/hesaplama.py
    """
    haric_yollar = {config.CIKTI_KLASORU.resolve(), config.LOG_KLASORU.resolve()}
    kok = klasor.resolve()
    bulunan = []
    for ust, alt_klasorler, dosyalar in os.walk(kok):
        # Listeyi yerinde değiştirmek os.walk'un bu klasörlere girmesini önler.
        alt_klasorler[:] = [
            k
            for k in alt_klasorler
            if k not in config.HARIC_KLASORLER and Path(ust, k) not in haric_yollar
        ]
        for dosya in dosyalar:
            yol = Path(ust, dosya)
            bulunan.append((yol, f"{kok.name}/{yol.relative_to(kok).as_posix()}"))
    return sorted(bulunan, key=lambda kayit: kayit[1])
