"""Belge adları, güvenli yazma ve yedekleme (TODO 04)."""
import hashlib
import os
import re
import shutil
from datetime import datetime
from pathlib import Path

import config
from hatalar import UygulamaHatasi


def readme_yolu() -> Path:
    return config.CIKTI_KLASORU / "README.md"


def belge_adlari(adlar: list[str]) -> dict[str, str]:
    """src/temel/a.py -> src_temel_a_py.md. Çakışan adlara yolun özeti eklenir."""
    temel = {ad: re.sub(r"[^\w-]+", "_", ad).strip("_") for ad in adlar}
    # Windows ve macOS büyük/küçük harf ayırmadığı için karşılaştırma küçük harfle yapılır.
    sayim: dict[str, int] = {}
    for deger in temel.values():
        sayim[deger.lower()] = sayim.get(deger.lower(), 0) + 1
    sonuc = {}
    for ad, deger in temel.items():
        if sayim[deger.lower()] > 1:
            deger += "_" + hashlib.sha256(ad.encode()).hexdigest()[:8]
        sonuc[ad] = deger + ".md"
    return sonuc


def dosya_kaydet(yol: Path, metin: str, yedekle: bool = False) -> Path | None:
    """UTF-8 yazar. Önce geçici dosyaya yazdığı için hata olursa eski belge bozulmaz.

    yedekle=True ise var olan dosyanın zaman damgalı yedeğini alıp yolunu döndürür.
    """
    gecici = yol.with_name(yol.name + ".tmp")
    yedek = None
    try:
        yol.parent.mkdir(parents=True, exist_ok=True)
        if yedekle and yol.exists():
            damga = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            yedek = config.CIKTI_KLASORU / "yedekler" / f"{yol.stem}_{damga}{yol.suffix}"
            yedek.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(yol, yedek)
        gecici.write_text(metin.rstrip() + "\n", encoding="utf-8")
        os.replace(gecici, yol)
    except OSError as hata:
        raise UygulamaHatasi(f"Yazma hatası ({yol.name}): {hata.strerror}") from None
    return yedek


def kapsam_disi_ekle(readme: str, kapsam_disi: list[tuple[str, str]]) -> str:
    """Atlanan/başarısız dosyaları 5. bölümün sonuna ekler (modele bırakılmaz)."""
    # Yeniden üretimde model önceki belgedeki bölümü kopyalamış olabilir.
    readme = re.sub(
        r"^### Kapsam Dışı Dosyalar\s*?\n.*?(?=^#{1,6}\s|\Z)", "", readme, flags=re.MULTILINE | re.DOTALL
    )
    if not kapsam_disi:
        return readme
    not_metni = "### Kapsam Dışı Dosyalar\n\n" + "\n".join(
        f"- `{ad}`: {neden}" for ad, neden in kapsam_disi
    )
    altinci = re.search(r"^#{1,6}\s+(?:6\s*[.)]\s*)?Sınıf ve Metotlar\s*$", readme, re.MULTILINE)
    if not altinci:
        return f"{readme.rstrip()}\n\n{not_metni}"
    return f"{readme[:altinci.start()].rstrip()}\n\n{not_metni}\n\n{readme[altinci.start():]}"
