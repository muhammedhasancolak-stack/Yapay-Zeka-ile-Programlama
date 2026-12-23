"""Gemini API anahtarını açılışta gizli olarak sorar.

Anahtar ekrana, dosyaya veya günlüğe yazılmaz; yalnızca program açıkken bellekte tutulur.
"""
import getpass
import os
import re
import sys

from yapay_zeka import anahtar_hatasi


def temizle(metin: str) -> str:
    """Yapıştırırken karışan boşluk, tırnak, terminal kodu ve tekrarları atar."""
    metin = re.sub(r"\x1b?\[20[01]~", "", metin)  # bazı terminallerin yapıştırma işaretleri
    metin = "".join(k for k in metin if k.isprintable()).strip().strip("\"'").strip()
    # Ekranda görünmediği için anahtar birden çok kez yapıştırılmış olabilir.
    tekrar = re.fullmatch(r"(.{20,}?)\1+", metin)
    return tekrar[1] if tekrar else metin


def gecerli_mi(anahtar: str) -> bool:
    """Yalnızca biçime bakar; anahtarın çalıştığını garanti etmez."""
    return bool(anahtar) and anahtar.isascii() and " " not in anahtar


def anahtar_iste() -> bool:
    """Anahtarı sorup bu çalıştırma için tanımlar. Alınamazsa False döndürür."""
    # Gerçek terminal yoksa getpass yazılanı gösterebilir; bu durumda hiç sorma.
    if not (sys.stdin and sys.stdin.isatty()):
        print("[HATA] Anahtar gizli alınamıyor. Programı bir terminalden çalıştırın.")
        return False

    kayitli = any(os.getenv(ad, "").strip() for ad in ("GEMINI_API_KEY", "GOOGLE_API_KEY"))
    print("\n[UYARI] Bu program için Gemini API anahtarı gerekiyor.")
    print("Anahtarı yapıştırıp Enter'a basın (Ctrl+V olmazsa sağ tıklayın).")
    print("Güvenlik için yapıştırdığınız anahtar ekranda GÖRÜNMEZ.")
    if kayitli:
        print("Bilgisayarınızda kayıtlı bir anahtar var; onu kullanmak için boş bırakıp Enter'a basın.")

    while True:
        try:
            anahtar = temizle(getpass.getpass("Gemini API anahtarı: "))
        except (EOFError, KeyboardInterrupt):
            print("\nÇıkış yapıldı.")
            return False
        if not anahtar:
            if kayitli:
                hata = anahtar_hatasi()
                if not hata:
                    print("[OK] Kayıtlı anahtar kullanılacak.")
                    return True
                print(f"[HATA] {hata} Başka bir anahtar yapıştırın.")
            else:
                print("Anahtar boş olamaz. Tekrar deneyin (çıkmak için Ctrl+C).")
        elif not gecerli_mi(anahtar):
            print("Bu bir API anahtarına benzemiyor. Yeniden kopyalayıp deneyin.")
        else:
            eski = os.environ.get("GEMINI_API_KEY", "")
            os.environ["GEMINI_API_KEY"] = anahtar  # yalnızca bu program için geçerli
            hata = anahtar_hatasi()
            if not hata:
                print(f"[OK] Anahtar alındı ({len(anahtar)} karakter).")
                return True
            os.environ["GEMINI_API_KEY"] = eski
            print(f"[HATA] {hata}")
            print("Anahtarı yeniden kopyalayıp BİR kez yapıştırın.")
