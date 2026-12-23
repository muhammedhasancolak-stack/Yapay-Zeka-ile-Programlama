"""Yapay Zekâ Destekli Akıllı Kod Dokümantasyon Sistemi - terminal menüsü."""
import sys
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import config
from anahtar import anahtar_iste
from belge import belge_adlari, dosya_kaydet, kapsam_disi_ekle, readme_yolu
from gecmis import gecmis_goster, islem_kaydet
from hatalar import DosyaAtlandi, UygulamaHatasi, YapayZekaHatasi
from kalite import KaliteSonucu, kalite_kontrol_et, rapor_metni
from kaynak import KaynakDosya, dosyalari_tara, kaynak_dosya_oku, yol_coz
from yapay_zeka import kod_analiz_et, readme_uret

MENU = """
=== Akıllı Kod Dokümantasyon Sistemi ===
1 - Tek kaynak dosyadan dokümantasyon üret
2 - Klasördeki kaynak dosyaları analiz et
3 - Son oluşturulan belgeyi doğrula
4 - İşlem geçmişini görüntüle
0 - Çıkış"""


@dataclass
class Calisma:
    """Son başarılı üretimin girdileri; 3. seçenekteki düzeltme için saklanır."""

    proje_adi: str
    analizler: list[tuple[KaynakDosya, str]]
    kapsam_disi: list[tuple[str, str]]

    @property
    def kaynak_kod(self) -> str:
        return "\n".join(kaynak.kod for kaynak, _ in self.analizler)


son_calisma: Calisma | None = None


def menu_goster() -> str:
    print(MENU)
    return input("Seçiminiz: ").strip()


def onay_al(soru: str) -> bool:
    return input(f"{soru} (e/h): ").strip().lower() in {"e", "evet"}


def readme_iste(calisma: Calisma, onceki: str = "", eksikler: list[str] | None = None) -> str:
    metin = readme_uret(calisma.proje_adi, calisma.analizler, onceki, eksikler)
    return kapsam_disi_ekle(metin, calisma.kapsam_disi)


def denetle_ve_duzelt(calisma: Calisma, metin: str) -> tuple[str, KaliteSonucu, KaliteSonucu, str]:
    """Belgeyi puanlar; 100'ün altındaysa en fazla bir kez yeniden ürettirir.

    Döndürür: (kullanılacak metin, ilk sonuç, son sonuç, yeniden üretim durumu)
    """
    ilk = kalite_kontrol_et(metin, calisma.kaynak_kod)
    if ilk.puan == 100:
        return metin, ilk, ilk, "gerekmedi"
    print(f"Kalite {ilk.puan}/100. Eksikler: {'; '.join(ilk.eksikler)}")
    print("Belge bir kez yeniden üretiliyor...")
    try:
        yeni = readme_iste(calisma, metin, ilk.eksikler)
    except YapayZekaHatasi as hata:
        print(f"[HATA] Yeniden üretim başarısız: {hata}")
        return metin, ilk, ilk, f"başarısız ({hata})"
    son = kalite_kontrol_et(yeni, calisma.kaynak_kod)
    if son.puan < ilk.puan:
        return metin, ilk, ilk, f"yapıldı, puan düştüğü için ({son.puan}) ilk belge korundu"
    return yeni, ilk, son, "yapıldı"


def readme_yaz(metin: str, sonuc: KaliteSonucu, rapor: str) -> None:
    yedek = dosya_kaydet(readme_yolu(), metin, yedekle=True)
    if yedek:
        print(f"Önceki README yedeklendi: {yedek.name}")
    dosya_kaydet(config.CIKTI_KLASORU / "kalite_raporu.txt", rapor)
    print(f"[OK] README.md oluşturuldu. Kalite: {sonuc.puan}/100")
    for uyari in sonuc.uyarilar:
        print(f"[UYARI] {uyari}")


def zaman_metni() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def belgele(
    yollar: list[tuple[Path, str]], proje_adi: str, klasor_modu: bool, onayla=onay_al
) -> None:
    """1. ve 2. seçeneğin ortak akışı: oku, analiz et, README üret, denetle, yaz.

    onayla: soruyu alıp True/False döndüren işlev (arayüz kendi onayını verir).
    """
    global son_calisma
    kaynaklar, atlanan, basarisiz, analizler = [], [], [], []

    for yol, ad in yollar:
        baslangic = time.perf_counter()
        try:
            kaynaklar.append(kaynak_dosya_oku(yol, ad))
        except DosyaAtlandi as neden:
            print(f"[ATLANDI] {ad} | {neden}")
            atlanan.append((ad, f"Atlandı: {neden}"))
            islem_kaydet(ad, "-", "ATLANDI", time.perf_counter() - baslangic, str(neden))

    def ozet():
        print(
            f"Sonuç: {len(analizler)} başarılı, {len(atlanan)} atlanan, "
            f"{len(basarisiz)} başarısız"
        )

    if not kaynaklar:
        print("Analiz edilecek uygun dosya yok.")
        ozet()
        return

    print("\nAPI'ye gönderilecek dosyalar:")
    for k in kaynaklar:
        print(f"  {k.ad} | {k.dil} | {k.satir_sayisi} satır | {k.karakter_sayisi} karakter")
    print(f"Model: {config.model_adi()}")
    if not onayla("Bu kodları paylaşma izniniz var ve gizli bilgi içermiyorlar mı?"):
        print("İşlem iptal edildi; hiçbir şey gönderilmedi.")
        return

    adlar = belge_adlari([k.ad for k in kaynaklar])
    for k in kaynaklar:
        baslangic = time.perf_counter()
        try:
            analiz = kod_analiz_et(k)
            if klasor_modu:
                dosya_kaydet(config.CIKTI_KLASORU / "docs" / adlar[k.ad], analiz)
        except UygulamaHatasi as hata:
            print(f"[HATA] {k.ad} | {hata}")
            basarisiz.append((k.ad, f"Başarısız: {hata}"))
            islem_kaydet(k.ad, k.dil, "BASARISIZ", time.perf_counter() - baslangic, str(hata))
            continue
        analizler.append((k, analiz))
        belge_notu = f"docs/{adlar[k.ad]}" if klasor_modu else ""
        islem_kaydet(k.ad, k.dil, "BASARILI", time.perf_counter() - baslangic, belge_notu)
        print(f"[OK] {k.ad} | {k.dil} | {k.satir_sayisi} satır")

    if not analizler:
        print("Hiçbir dosya analiz edilemedi; mevcut belgeler korunuyor.")
        ozet()
        return

    calisma = Calisma(proje_adi, analizler, atlanan + basarisiz)
    baslangic = time.perf_counter()
    try:
        metin, ilk, son, uretim = denetle_ve_duzelt(calisma, readme_iste(calisma))
        readme_yaz(metin, son, rapor_metni("KALİTE RAPORU", zaman_metni(), ilk, son, uretim))
    except UygulamaHatasi as hata:
        print(f"[HATA] README.md | {hata} Mevcut README korunuyor.")
        islem_kaydet("README.md", "Markdown", "BASARISIZ", time.perf_counter() - baslangic, str(hata))
    else:
        son_calisma = calisma
        islem_kaydet(
            "README.md", "Markdown", "BASARILI", time.perf_counter() - baslangic, f"Kalite {son.puan}/100"
        )
    ozet()


def tek_dosya_modu() -> None:
    yol = yol_iste("Dosya yolu: ", klasor_mu=False)
    belgele([(yol, yol.name)], yol.stem, klasor_modu=False)


def klasor_modu() -> None:
    klasor = yol_iste("Klasör yolu: ", klasor_mu=True)
    belgele(dosyalari_tara(klasor), klasor.resolve().name, klasor_modu=True)


def yol_iste(soru: str, klasor_mu: bool) -> Path:
    girilen = input(soru)
    try:
        return yol_coz(girilen, klasor_mu)
    except UygulamaHatasi as hata:
        islem_kaydet(girilen.strip() or "-", "-", "BASARISIZ", 0, str(hata))
        raise


def belge_dogrula(onayla=onay_al) -> None:
    yol = readme_yolu()
    baslangic = time.perf_counter()
    try:
        metin = yol.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise UygulamaHatasi("Henüz oluşturulmuş bir README yok.") from None
    except (OSError, UnicodeDecodeError):
        raise UygulamaHatasi("README.md okunamadı.") from None

    sonuc = kalite_kontrol_et(metin, son_calisma.kaynak_kod if son_calisma else None)
    print(f"README.md kalite puanı: {sonuc.puan}/100")
    for eksik in sonuc.eksikler:
        print(f"  - {eksik}")
    if not sonuc.eksikler:
        print("  Eksik bulunamadı.")

    ilk, uretim = sonuc, "yapılmadı"
    if sonuc.puan < 100:
        if son_calisma is None:
            print("Düzeltme için önce 1 veya 2 ile bu oturumda belge üretin.")
        elif onayla("Eksikler modele gönderilip belge yeniden üretilsin mi?"):
            yeni, ilk, sonuc, uretim = denetle_ve_duzelt(son_calisma, metin)
            if uretim == "yapıldı":
                dosya_kaydet(yol, yeni, yedekle=True)
                print(f"[OK] README.md düzeltildi. Kalite: {ilk.puan} -> {sonuc.puan}/100")

    # Üretim raporu kaybolmasın diye doğrulama sonucu sona eklenir.
    rapor_yolu = config.CIKTI_KLASORU / "kalite_raporu.txt"
    try:
        eski = rapor_yolu.read_text(encoding="utf-8") if rapor_yolu.exists() else ""
    except (OSError, UnicodeDecodeError):
        raise UygulamaHatasi("kalite_raporu.txt okunamadı.") from None
    yeni_rapor = rapor_metni("YENİDEN DOĞRULAMA", zaman_metni(), ilk, sonuc, uretim)
    dosya_kaydet(rapor_yolu, f"{eski.rstrip()}\n\n{yeni_rapor}".lstrip())
    islem_kaydet(
        "README.md", "Markdown", "DOGRULAMA", time.perf_counter() - baslangic, f"Kalite {sonuc.puan}/100"
    )


def main() -> None:
    for akis in (sys.stdin, sys.stdout):
        if hasattr(akis, "reconfigure"):
            akis.reconfigure(encoding="utf-8")
    islemler = {
        "1": tek_dosya_modu,
        "2": klasor_modu,
        "3": belge_dogrula,
        "4": gecmis_goster,
    }
    while True:
        try:
            secim = menu_goster()
        except (EOFError, KeyboardInterrupt):
            print("\nÇıkış yapıldı.")
            return
        if secim == "0":
            print("Çıkış yapıldı.")
            return
        islem = islemler.get(secim)
        if islem is None:
            print("Geçersiz seçim. Lütfen 0, 1, 2, 3 veya 4 girin.")
            continue
        try:
            islem()
        except UygulamaHatasi as hata:
            print(f"[HATA] {hata}")
        except (EOFError, KeyboardInterrupt):
            print("\nİşlem iptal edildi.")
        except Exception as hata:  # son güvenlik ağı: program kapanmasın
            print(f"[HATA] Beklenmeyen hata ({type(hata).__name__}). Menüye dönülüyor.")


if __name__ == "__main__":
    if not anahtar_iste():
        sys.exit(1)
    main()
