"""Uygulamaya özgü hata sınıfları. Mesajları doğrudan kullanıcıya gösterilir."""


class UygulamaHatasi(Exception):
    """Kullanıcıya gösterilebilen, menüye dönülerek atlatılan tüm hatalar."""


class DosyaAtlandi(UygulamaHatasi):
    """Dosya işlenmeye uygun değil (boş, desteklenmiyor, çok büyük...)."""


class YapayZekaHatasi(UygulamaHatasi):
    """API isteği başarısız oldu veya kullanılabilir bir yanıt dönmedi."""
