"""README biçim denetimi ve kalite raporu (TODO 05).

Puan yalnızca biçimi ölçer; açıklamaların doğruluğunu garanti etmez.
"""
import re
from dataclasses import dataclass, field

import config

BASLIK_DESENI = re.compile(r"^#{1,6}\s+(?:\d+\s*[.)]\s*)?(.+?)\s*#*\s*$")
AYRAC_HUCRESI = re.compile(r":?-+:?")


@dataclass
class KaliteSonucu:
    puan: int
    eksik_basliklar: list[str]
    tablo_var: bool
    kod_blogu_var: bool
    uyarilar: list[str] = field(default_factory=list)  # puanı etkilemez

    @property
    def eksikler(self) -> list[str]:
        """Modele gönderilecek düzeltme listesi."""
        liste = [f"Eksik başlık: {baslik}" for baslik in self.eksik_basliklar]
        if not self.tablo_var:
            liste.append("Geçerli bir Markdown tablosu yok")
        if not self.kod_blogu_var:
            liste.append("Boş olmayan çitli kod bloğu yok")
        return liste + self.uyarilar


def _kucult(metin: str) -> str:
    return metin.replace("İ", "i").replace("I", "ı").lower().strip(" *:")


def _satirlari_ayir(metin: str) -> tuple[list[tuple[int, str]], list[tuple[int, str]]]:
    """Belgeyi (kod dışı satırlar, kapanmış kod blokları) olarak satır numarasıyla ayırır."""
    disarida, bloklar = [], []
    cit, baslangic, icerik = None, 0, []
    for no, satir in enumerate(metin.splitlines()):
        eslesme = re.match(r"\s*(`{3,}|~{3,})(.*)$", satir)
        if cit is None:
            if eslesme:
                cit, baslangic, icerik = eslesme[1], no, []
            else:
                disarida.append((no, satir))
        elif eslesme and eslesme[1].startswith(cit) and not eslesme[2].strip():
            bloklar.append((baslangic, "\n".join(icerik)))
            cit = None
        else:
            icerik.append(satir)
    return disarida, bloklar


def _hucreler(satir: str) -> list[str]:
    satir = satir.strip()
    if "|" not in satir:
        return []
    satir = re.sub(r"(?<!\\)\|$", "", satir.removeprefix("|"))
    return [hucre.strip() for hucre in re.split(r"(?<!\\)\|", satir)]


def _tablo_satirlari(satirlar: list[tuple[int, str]]) -> list[list[str]]:
    """Geçerli tabloların veri satırlarını döndürür (başlık + ayraç + eşit sütun sayısı)."""
    veri = []
    hucreler = [_hucreler(satir) for _, satir in satirlar]
    i = 1
    while i < len(hucreler):
        baslik, ayrac = hucreler[i - 1], hucreler[i]
        i += 1
        if not baslik or len(baslik) != len(ayrac):
            continue
        if not all(AYRAC_HUCRESI.fullmatch(hucre) for hucre in ayrac):
            continue
        while i < len(hucreler) and len(hucreler[i]) == len(baslik):
            veri.append(hucreler[i])
            i += 1
    return veri


def _bolum_sinirlari(satirlar: list[tuple[int, str]]) -> dict[str, tuple[int, int]]:
    """Bulunan her zorunlu başlık için (başlangıç, bitiş) satır numaraları."""
    aranan = {_kucult(baslik): baslik for baslik in config.ZORUNLU_BASLIKLAR}
    bulunan = []
    for no, satir in satirlar:
        eslesme = BASLIK_DESENI.match(satir)
        baslik = aranan.get(_kucult(eslesme[1])) if eslesme else None
        if baslik and baslik not in [ad for ad, _ in bulunan]:
            bulunan.append((baslik, no))
    bitisler = [no for _, no in bulunan[1:]] + [10**9]
    return {ad: (no, bitis) for (ad, no), bitis in zip(bulunan, bitisler)}


def kalite_kontrol_et(metin: str, kaynak_kod: str | None = None) -> KaliteSonucu:
    """README metnini 100 üzerinden puanlar.

    kaynak_kod verilirse 6. bölümdeki tabloda olup kodda geçmeyen adlar uyarı olur.
    """
    if not metin.strip():
        return KaliteSonucu(0, list(config.ZORUNLU_BASLIKLAR), False, False, ["Belge boş"])

    satirlar, bloklar = _satirlari_ayir(metin)
    bolumler = _bolum_sinirlari(satirlar)
    eksik = [baslik for baslik in config.ZORUNLU_BASLIKLAR if baslik not in bolumler]
    tablo_var = bool(_tablo_satirlari(satirlar))
    dolu_bloklar = [no for no, icerik in bloklar if icerik.strip()]
    puan = 10 * len(bolumler) + 10 * tablo_var + 10 * bool(dolu_bloklar)

    uyarilar = []
    if list(bolumler) != [b for b in config.ZORUNLU_BASLIKLAR if b in bolumler]:
        uyarilar.append("Başlıklar istenen sırada değil")
    if "Kullanım" in bolumler:
        bas, bitis = bolumler["Kullanım"]
        if not any(bas < no < bitis for no in dolu_bloklar):
            uyarilar.append("Kullanım bölümünde kod örneği yok")
    if kaynak_kod is not None and "Sınıf ve Metotlar" in bolumler:
        bas, bitis = bolumler["Sınıf ve Metotlar"]
        bolum = [(no, satir) for no, satir in satirlar if bas < no < bitis]
        bilinmeyen = []
        for hucreler in _tablo_satirlari(bolum):
            # "Sinif.metot(int x)" -> Sinif, metot
            for ad in re.findall(r"[^\W\d]\w*", hucreler[0].split("(")[0]):
                if not re.search(rf"\b{re.escape(ad)}\b", kaynak_kod) and ad not in bilinmeyen:
                    bilinmeyen.append(ad)
        if bilinmeyen:
            uyarilar.append("Tabloda olup kodda bulunamayan adlar: " + ", ".join(bilinmeyen))
    return KaliteSonucu(puan, eksik, tablo_var, bool(dolu_bloklar), uyarilar)


def rapor_metni(baslik: str, zaman: str, ilk: KaliteSonucu, son: KaliteSonucu, uretim: str) -> str:
    def liste(ogeler):
        return ", ".join(ogeler) or "yok"

    return (
        f"{baslik}\n"
        f"Zaman: {zaman}\n"
        f"İlk kalite puanı: {ilk.puan}/100\n"
        f"Son kalite puanı: {son.puan}/100\n"
        f"Eksik başlıklar (ilk): {liste(ilk.eksik_basliklar)}\n"
        f"Eksik başlıklar (son): {liste(son.eksik_basliklar)}\n"
        f"Markdown tablosu: {'var' if son.tablo_var else 'yok'}\n"
        f"Kod bloğu: {'var' if son.kod_blogu_var else 'yok'}\n"
        f"Yeniden üretim: {uretim}\n"
        f"Uyarılar: {liste(son.uyarilar)}\n"
        "Not: Puan yalnızca biçimi ölçer, açıklamaların doğruluğunu garanti etmez.\n"
    )
