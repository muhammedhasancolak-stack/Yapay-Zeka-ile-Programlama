# Sepet Yönetimi, Kupon Motoru ve Ödeme Akışı (E-Ticaret Projesi – 2. Adım)

**Yapay Zekâ Programlama • Proje Ödevi (2. Adım / 2)**
Kullanılan teknolojiler: Python • Gemini API • HTML5 • CSS3 • JavaScript (localStorage & DOM)

## Projenin Amacı

1. adımda yapay zekâ ile üretilen **TeknoMarket** e-ticaret vitrinine ([`urun_yonetim/`](../urun_yonetim)) şu özellikler eklendi:

- **Kalıcı sepet:** Sepet tarayıcının localStorage alanında tutulur, sayfa yenilense de silinmez.
- **İndirim kuponu motoru:** Sepete kupon kodu uygulanabilir.
- **Ödeme ve sipariş onayı:** Teslimat formu, canlı kredi kartı önizlemesi ve sipariş takip numarası.

1. adımdaki `urun_yonetim/` klasörü **hiç değiştirilmedi.** Dosyaları bu klasöre kopyalandı ve 2. adım kopyanın üzerine kuruldu.

### 1. adımdaki sepet sorunu ve çözümü

1. adımda üst menüdeki **Sepet** ikonu tıklanamayan bir `<div>` olarak üretilmişti. O adımda bir sepet sayfası da istenmediği için ikona tıklayınca hiçbir şey olmuyordu. Bu adımda ikon `cart.html` sayfasına giden bir bağlantıya çevrildi.

## Dosyalar

| Dosya | Rolü | Açıklama |
|---|---|---|
| `eticaret_adim2.py` | Üretici ve entegrasyon betiği | Gemini'ye tek bir istek gönderip `app.js`, `cart.html` ve `checkout.html` dosyalarını üretir. Yanıtı `===APP.JS===`, `===CART.HTML===` ve `===CHECKOUT.HTML===` ayraçlarına göre ayırır, içeriği kontrol eder ve kaydeder. Sonra eski sayfalara `app.js`'i bağlar. |
| `app.js` | Ortak sepet ve durum motoru | Sepeti localStorage'da tutar, sepet ve kupon fonksiyonlarını içerir, menüdeki sayacı günceller ve bildirim (toast) gösterir. |
| `cart.html` | Sepetim ve kupon sistemi | Sepet tablosu, kupon alanı ve sipariş özeti kartı. |
| `checkout.html` | Ödeme ve sipariş onayı | Teslimat adresi formu, sanal kredi kartı ve sipariş fişi. |
| `index.html`, `product.html`, `contact.html` | 1. adım sayfaları | Sadece iki değişiklik yapıldı: `<script src="app.js"></script>` eklendi ve sepet ikonu `cart.html` bağlantısına çevrildi. |
| `products.json` | Ürün verisi | 1. adımdaki 50 ürün, değişmeden. |

## Özellikler

### `app.js` – Ortak sepet motoru

- **localStorage yönetimi:** Sepet `eticaret_sepet` anahtarı altında `[{id, ad, fiyat, gorsel, adet, stok}]` biçiminde bir JSON dizisi olarak saklanır.
- **Sepet fonksiyonları:**
  - `sepeteEkle(urun, adet)`: Ürün sepette varsa adedini artırır, stok sınırını aşmaz.
  - `adetDegistir(id, delta)`, `urunuSil(id)`, `sepetiTemizle()`
- **Global rozet ve bildirim:** Her sayfada menüdeki `#sepet-sayac` rozeti anında güncellenir. Ürün eklenince sağ üstte 3 saniye görünen **"Ürün sepete eklendi!"** bildirimi çıkar.
- **1. adımla uyum:** Eski sayfaların kendi içindeki `sepeteEkle(id)`, `urunuSepeteEkle()` ve `sepetSayaciniGuncelle()` fonksiyonları otomatik olarak yeni motora yönlendirilir. Ürün detay sayfasındaki adet seçici bozulmaz. Eski `sepet` anahtarındaki kayıtlar yeni yapıya bir kez taşınır.

### `cart.html` – Sepetim

- Sepet tablosunda her ürün için görsel, ad, birim fiyat, **− / +** adet butonları, satır toplamı ve **Sil** butonu bulunur.
- Sepet boşsa **"Sepetiniz şu an boş"** mesajı ve **Alışverişe Dön** butonu gösterilir.
- **Kuponlar:**

  | Kod | İndirim |
  |---|---|
  | `OGRENCI20` | Ara toplamdan %20 |
  | `HOSGELDIN100` | 100 TL sabit |

  Geçersiz kod girilince kırmızı uyarı çıkar.
- **Sipariş özeti** sırasıyla şöyle hesaplanır:
  1. Ara toplam
  2. İndirim
  3. Kargo: indirimli tutar 1500 TL ve üzeriyse ücretsiz, altındaysa 75 TL
  4. KDV: indirimli tutarın %20'si
  5. Genel toplam

  **Ödemeye Geç** butonu `checkout.html` sayfasına götürür.

### `checkout.html` – Ödeme

- **Teslimat formu:** Ad Soyad, Telefon, İl, İlçe ve Açık Adres. Telefon `05XX XXX XX XX` biçiminde kendiliğinden düzenlenir ve kontrol edilir.
- **Sanal kredi kartı:** Kart numarası 4'lü gruplar halinde, kart sahibi ve son kullanma tarihi yazıldıkça kartın üzerinde görünür. CVV alanına tıklanınca kart CSS 3D efektiyle döner ve arka yüzü görünür.
- **Doğrulama kuralları:** Kart numarası 16 hane, son kullanma tarihi geçerli ve geçmemiş, CVV 3 hane olmalıdır. Hatalı alanların altında kırmızı mesaj çıkar.
- **Sipariş onayı:** **Siparişi Onayla** butonuna basılınca sepet temizlenir ve `#SP-2026-4819` gibi rastgele bir sipariş numarasıyla sipariş fişi gösterilir.
- Kart bilgileri hiçbir yere kaydedilmez veya gönderilmez. Bu bir eğitim projesidir.

## Çalıştırma

Ürünler `products.json` dosyasından okunduğu için site bir yerel sunucuyla açılmalıdır. Dosyaya çift tıklayarak (`file://`) açılırsa çalışmaz.

Bu klasörde şu komutu çalıştırın:

```bash
python -m http.server 8000
```

Ardından tarayıcıda `http://localhost:8000` adresini açın.

### Python betiği

```bash
pip install google-genai
```

Gemini ile dosyaları üretip sayfalara bağlamak için çalıştırın. API anahtarı terminalden sorulur; var olan dosyalar önce `yedek/` klasörüne alınır:

```bash
python eticaret_adim2.py
```

API'yi çağırmadan sadece entegrasyonu yapmak için:

```bash
python eticaret_adim2.py --sadece-entegre
```

Betik, tasarım tutarlılığı için 1. adımın `index.html` dosyasından renk paletini (`:root`), font ailesini ve menü (navbar) HTML'ini okuyup Gemini'ye bağlam olarak verir.

## Test Senaryosu Kontrol Listesi

- [x] Ana sayfadan 2 farklı ürün sepete eklenince menüdeki sayaç güncelleniyor.
- [x] Sayfa yenilenince (F5) sepet içeriği kaybolmuyor.
- [x] `cart.html` sayfasında `OGRENCI20` kuponu %20 indirimi genel toplama yansıtıyor. Örnek: 11.000 TL − 2.200 TL + 1.760 TL KDV = **10.560 TL**
- [x] `checkout.html` sayfasında canlı kart önizlemesi, kartın dönmesi ve sipariş onay numarası çalışıyor.

## Ekran Kaydı ve Ekran Görüntüleri

Site yerel sunucuda (`python -m http.server`) Chromium tarayıcısında açıldı. Testler Playwright ile otomatik olarak çalıştırılırken ekran kaydı ve ekran görüntüleri alındı.

**Video:** [`ekran_kaydi_sepet_yonetimi.mp4`](ekran_kaydi_sepet_yonetimi.mp4) (yaklaşık 50 saniye). Videoda şu akış var:

1. Ana sayfadan iki ürün sepete ekleniyor ve bildirim çıkıyor.
2. Sayfa yenileniyor (F5).
3. Ürün detayından adet seçilerek ürün ekleniyor.
4. Sepet sayfasında önce geçersiz, sonra `OGRENCI20` kuponu deneniyor.
5. Ödeme formu dolduruluyor, canlı kart önizlemesi görünüyor ve CVV'de kart dönüyor.
6. Sipariş onaylanıyor ve takip numarası çıkıyor.
7. Sepet boşalıyor.

| # | Ekran görüntüsü | Gösterilen |
|---|---|---|
| 1 | [01_ana_sayfa.png](ekran_goruntuleri/01_ana_sayfa.png) | Ana sayfa (vitrin) |
| 2 | [02_sepete_ekleme_bildirimi.png](ekran_goruntuleri/02_sepete_ekleme_bildirimi.png) | Sepete ekleme bildirimi ve sayacın 2 olması |
| 3 | [03_urun_detay_sepete_ekle.png](ekran_goruntuleri/03_urun_detay_sepete_ekle.png) | Ürün detayından adet seçerek ekleme |
| 4 | [04_sepet.png](ekran_goruntuleri/04_sepet.png) | Sepet tablosu |
| 5 | [05_gecersiz_kupon.png](ekran_goruntuleri/05_gecersiz_kupon.png) | Geçersiz kupon uyarısı |
| 6 | [06_kupon_uygulanmis_sepet.png](ekran_goruntuleri/06_kupon_uygulanmis_sepet.png) | `OGRENCI20` uygulanmış sipariş özeti |
| 7 | [07_odeme_dogrulama_hatalari.png](ekran_goruntuleri/07_odeme_dogrulama_hatalari.png) | Boş formda doğrulama hataları |
| 8 | [08_canli_kart_onizleme.png](ekran_goruntuleri/08_canli_kart_onizleme.png) | Canlı kredi kartı önizlemesi |
| 9 | [09_kart_arka_yuz_cvv.png](ekran_goruntuleri/09_kart_arka_yuz_cvv.png) | CVV alanında kartın arka yüzüne dönmesi |
| 10 | [10_siparis_onay_takip_no.png](ekran_goruntuleri/10_siparis_onay_takip_no.png) | Sipariş onayı ve takip numarası |
| 11 | [10b_siparis_fisi_tam.png](ekran_goruntuleri/10b_siparis_fisi_tam.png) | Sipariş fişinin tamamı |
| 12 | [11_bos_sepet.png](ekran_goruntuleri/11_bos_sepet.png) | Sipariş sonrası boş sepet |
| 13 | [12_mobil_sepet.png](ekran_goruntuleri/12_mobil_sepet.png) | Mobil görünüm |

![Kupon uygulanmış sepet](ekran_goruntuleri/06_kupon_uygulanmis_sepet.png)
![Canlı kart önizleme](ekran_goruntuleri/08_canli_kart_onizleme.png)
![Sipariş onayı](ekran_goruntuleri/10_siparis_onay_takip_no.png)

> **Not:** Ürün görselleri normalde `placehold.co` sitesinden geliyor, ama kaydın alındığı ortamda bu siteye erişim engelliydi. Bu yüzden kayıt sırasında görseller aynı renk ve ürün adıyla yerelde oluşturulan benzer yer tutucularla değiştirildi. Kendi bilgisayarınızda site gerçek `placehold.co` görselleriyle açılır. Sitenin kodunda bu yüzden hiçbir değişiklik yapılmadı.
