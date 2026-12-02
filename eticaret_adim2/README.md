# E-Ticaret Projesi – 2. Adım: Sepet, Kupon Motoru ve Ödeme Akışı

1. adımdaki vitrine (`urun_yonetim/`) dokunmadan, onun bir kopyası üzerine inşa edilmiştir.

| Dosya | Açıklama |
|---|---|
| `eticaret_adim2.py` | Gemini ile `app.js`, `cart.html`, `checkout.html` üretir (`===APP.JS===`, `===CART.HTML===`, `===CHECKOUT.HTML===` ayraçları), doğrular, kaydeder ve 1. adım sayfalarına `app.js`'i bağlar |
| `app.js` | Ortak sepet motoru: `eticaret_sepet` (localStorage), `sepeteEkle`, `adetDegistir`, `urunuSil`, `sepetiTemizle`, kupon/özet hesabı, `#sepet-sayac` rozeti, Toast bildirimi |
| `cart.html` | Sepet tablosu, `OGRENCI20` (%20) / `HOSGELDIN100` (100 TL) kuponları, sipariş özeti (kargo 1500 TL ve üzeri ücretsiz, altı 75 TL; KDV %20) |
| `checkout.html` | Teslimat formu (05XX telefon kontrolü), canlı sanal kredi kartı (CVV'de 3D flip), `#SP-YYYY-XXXX` sipariş numaralı fiş |
| `index.html`, `product.html`, `contact.html`, `products.json` | 1. adım dosyaları; yalnızca `<script src="app.js">` eklendi ve sepet ikonu `cart.html` bağlantısına çevrildi |

## Çalıştırma

```bash
python -m http.server 8000
```

Tarayıcıda `http://localhost:8000` adresini açın (`fetch` nedeniyle `file://` ile çalışmaz).

- Gemini ile yeniden üretmek için: `python eticaret_adim2.py` (API anahtarı sorulur, eski dosyalar `yedek/` klasörüne alınır)
- Yalnızca entegrasyon için: `python eticaret_adim2.py --sadece-entegre`
