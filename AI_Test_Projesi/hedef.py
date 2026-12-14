"""
hedef.py - Test edilecek kaynak kod (DOĞRU çalışan sürüm).

Sipariş tutarı hesaplama kuralları:
- fiyat: 0'dan büyük sayı (int veya float) olmalı, aksi halde ValueError.
- adet: 1 veya daha büyük tam sayı olmalı, aksi halde ValueError.
- indirim_orani: 0 ile 100 arasında (0 ve 100 dahil) yüzde değeri, aksi halde ValueError.
- İndirimli tutar = fiyat * adet * (1 - indirim_orani / 100)
- İndirimli tutar 1000 TL veya üzerindeyse kargo ücretsizdir,
  1000 TL'nin altındaysa 49.90 TL kargo ücreti eklenir.
- Sonuç 2 ondalık basamağa yuvarlanarak döndürülür.
"""

KARGO_ESIGI = 1000
KARGO_UCRETI = 49.90


def siparis_tutari_hesapla(fiyat, adet, indirim_orani=0):
    """Siparişin kargo dahil toplam tutarını hesaplar."""
    if isinstance(fiyat, bool) or not isinstance(fiyat, (int, float)):
        raise ValueError("Fiyat sayısal bir değer olmalıdır.")
    if fiyat <= 0:
        raise ValueError("Fiyat 0'dan büyük olmalıdır.")

    if isinstance(adet, bool) or not isinstance(adet, int):
        raise ValueError("Adet tam sayı olmalıdır.")
    if adet < 1:
        raise ValueError("Adet en az 1 olmalıdır.")

    if isinstance(indirim_orani, bool) or not isinstance(indirim_orani, (int, float)):
        raise ValueError("İndirim oranı sayısal bir değer olmalıdır.")
    if indirim_orani < 0 or indirim_orani > 100:
        raise ValueError("İndirim oranı 0 ile 100 arasında olmalıdır.")

    ara_toplam = fiyat * adet
    indirimli_tutar = ara_toplam * (1 - indirim_orani / 100)

    if indirimli_tutar >= KARGO_ESIGI:
        kargo = 0
    else:
        kargo = KARGO_UCRETI

    return round(indirimli_tutar + kargo, 2)
