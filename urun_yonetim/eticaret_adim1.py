"""
Yapay Zekâ Destekli E-Ticaret Vitrini ve Ürün Yönetimi - 1. Adım
Tek bir Gemini API isteğiyle products.json + index.html + product.html + contact.html
dosyalarını üretir, ayraç etiketlerine göre ayrıştırır, JSON'u doğrular ve kaydeder.

Kurulum:
    pip install google-genai
Çalıştırma (önce API anahtarı sorulur):
    python eticaret_adim1.py
Siteyi görüntüleme (fetch için yerel sunucu şart, file:// ile çalışmaz):
    python -m http.server 8000   ->   http://localhost:8000
"""
import json
import os
import sys
import time
from getpass import getpass

from google import genai
from google.genai import errors, types

# API anahtarı koda yazılmaz; program başlarken terminalden istenir.
MODEL_ADI = "gemini-3.5-flash-lite"
# Ana model yoğunsa (503) sırayla denenecek yedek modeller
YEDEK_MODELLER = ["gemini-2.5-flash"]
# Her model için deneme sayısı ve denemeler arası bekleme (saniye)
DENEME_SAYISI = 3
BEKLEME_SURELERI = [10, 20]

# Tek yanıtta 4 dosya + 50 ürün üretileceği için yüksek token sınırı (ödev şartı: en az 16000)
URETIM_AYARLARI = types.GenerateContentConfig(temperature=0.4, max_output_tokens=65536)

# Dosyalar proje klasörüne (bu betiğin yanına) kaydedilir
KLASOR = os.path.dirname(os.path.abspath(__file__))

# Dosya adı -> ayraç etiketi
DOSYALAR = {
    "products.json": "===PRODUCTS.JSON===",
    "index.html": "===INDEX.HTML===",
    "product.html": "===PRODUCT.HTML===",
    "contact.html": "===CONTACT.HTML===",
}

MIN_URUN_SAYISI = 50
ZORUNLU_ALANLAR = ("id", "ad", "kategori", "fiyat", "eski_fiyat", "stok",
                   "puan", "gorsel", "kisa_aciklama", "ozellikler")

sistem_mesaji = """Sen deneyimli bir e-ticaret ön yüz (front-end) geliştiricisi ve veri modelleme uzmanısın.
Kullanıcının mağaza talebine göre TEK YANITTA TAM OLARAK 4 dosya üret:
products.json, index.html, product.html, contact.html.

=== 1) products.json ===
- Geçerli bir JSON DİZİSİ olmalı (yorum satırı, sondaki virgül vb. OLMAYACAK).
- EN AZ 50 farklı ürün içermeli (50'den az OLMAYACAK); ürünler mağaza konseptine uygun ve en az 5 farklı kategoride olmalı.
- Yer kazanmak için products.json'ı tek satırlık nesneler halinde, gereksiz boşluk olmadan yaz.
- Her ürün nesnesi TAM OLARAK şu anahtarları içermeli:
  {
    "id": 1,                                   (tam sayı, 1'den başlayıp sırayla artan, benzersiz)
    "ad": "Kablosuz Mekanik Klavye Pro",       (metin)
    "kategori": "Klavye",                      (metin)
    "fiyat": 2450,                             (sayı, TL)
    "eski_fiyat": 2900,                        (sayı, fiyattan büyük veya eşit)
    "stok": 14,                                (tam sayı; en az 2 üründe 5'ten küçük olsun)
    "puan": 4.8,                               (0-5 arası ondalık sayı)
    "gorsel": "https://placehold.co/600x400/1a1a2e/00f5d4?text=Mekanik+Klavye",
    "kisa_aciklama": "RGB aydınlatmalı, hot-swappable red switch mekanik klavye.",
    "ozellikler": ["Bluetooth 5.3 & 2.4GHz", "Alüminyum Kasa", "4000 mAh Batarya"]
  }
- Görsel URL'leri MUTLAKA https://placehold.co/600x400/ARKAPLAN/YAZIRENGI?text=Urun+Adi formatında olsun;
  renkler # işareti olmadan hex kodu, metin ürün adına özel ve boşluklar + ile yazılsın
  (Türkçe karakter kullanma: ş->s, ğ->g, ı->i, ö->o, ü->u, ç->c).

=== 2) ORTAK KURALLAR (3 HTML sayfası için) ===
- Üç sayfa AYNI tasarım dilini, AYNI üst menüyü (navbar) ve AYNI alt bilgiyi (footer) paylaşsın.
- Ortak Navbar: marka logosu/adı, sayfa linkleri (Ana Sayfa -> index.html, İletişim -> contact.html, Sepetim)
  ve sağ üstte canlı ürün sayacı rozeti taşıyan Sepet ikonu. Rozetin id değeri TAM OLARAK id='sepet-sayac' olsun.
- Sepet, sayfalar arasında korunması için localStorage'da 'sepet' anahtarıyla [{id, adet}] dizisi olarak tutulsun;
  her sayfa açılışında sepet-sayac rozeti sepetteki toplam ürün adedini göstersin.
- CSS ve JavaScript harici dosya OLMASIN; her HTML dosyasının içine <style> ve <script> olarak göm.
- Modern JavaScript (ES6+: const/let, arrow function, template literal, async/await) kullan.
- Mobil uyumlu (responsive) olsun: media query ile telefon, tablet ve masaüstünde düzgün görünsün.
- Kullanıcının belirttiği tema modu ve renk paletini tutarlı şekilde CSS değişkenleri (:root) ile uygula.
- Tüm sayfalar <html lang="tr"> ve <meta charset="UTF-8"> içersin; arayüz metinleri Türkçe olsun.

=== 3) index.html (Ana Sayfa & Ürün Vitrini) ===
- Hero Banner: kampanya duyurusu, mağaza sloganı ve ürünler bölümüne yumuşak kaydırma yapan buton.
- Arama: ürün adına göre anlık arama kutusu ('input' eventi ile, büyük/küçük harf duyarsız).
- Filtreleme: products.json içindeki kategorilerden DİNAMİK oluşturulan filtre butonları
  ("Tümü" + her kategori). Aktif buton vurgulansın. Arama ve kategori filtresi BİRLİKTE çalışsın.
- Dinamik Kart Gridi: fetch('products.json') ile veriyi oku ve kartları JavaScript ile oluştur.
  Her kartta: görsel, ad, kategori, fiyat, üstü çizili eski fiyat,
  indirim oranı rozeti (%, eski_fiyat > fiyat ise), stok < 5 ise 'Son X ürün!' uyarısı,
  'Detaylar' butonu (product.html?id=ÜRÜN_ID bağlantısı) ve 'Sepete Ekle' butonu.
- Sonuç bulunamazsa "Aradığınız kriterlere uygun ürün bulunamadı" mesajı göster.
- fetch hatasında kullanıcıya uyarı göster (yerel sunucu gerektiğini belirt).

=== 4) product.html (Ürün Detay Sayfası) ===
- URL parametresi: new URLSearchParams(window.location.search).get('id') ile id'yi oku,
  fetch('products.json') ile ilgili ürünü bul. Geçersiz/bulunamayan ID'de 'Ürün bulunamadı' uyarısı
  ve ana sayfaya dönüş bağlantısı göster.
- Detay görünümü: büyük ürün görseli, kategori etiketi, yıldız puanı (★ ile görsel + sayısal puan),
  eski/yeni fiyat (ve indirim oranı), teknik özellikler listesi (<ul> içinde <li>) ve stok bilgisi.
- Adet seçici: (-) ve (+) butonları; adet 1'in altına inemesin ve stok adedini AŞAMASIN.
  Stok 0 ise 'Sepete Ekle' butonu pasif olsun.
- 'Sepete Ekle' butonu seçilen adedi sepete eklesin ve sepet-sayac rozetini güncellesin.

=== 5) contact.html (Mağaza & İletişim) ===
- Mağaza bilgi kartları: kargo süresi, garanti koşulları ve müşteri memnuniyeti.
- SSS (Akordeon): EN AZ 4 sorudan oluşan, tıklandığında açılıp kapanan Sıkça Sorulan Sorular.
- İletişim formu: Ad Soyad, E-posta, Konu ve Mesaj alanları.
  JavaScript doğrulaması: boş alan kontrolü ve e-posta format (regex) kontrolü;
  hatalı alanın altında kırmızı hata mesajı, başarılı gönderimde yeşil başarı mesajı göster ve formu temizle.

=== ÇIKTI FORMATI (ÇOK ÖNEMLİ) ===
Yanıtı YALNIZCA aşağıdaki 4 ayraç etiketiyle ver. Etiketlerin dışında hiçbir açıklama, yorum
veya Markdown yazma. Her etiketin altına o dosyanın TAM içeriğini yaz:

===PRODUCTS.JSON===
(products.json içeriği)
===INDEX.HTML===
(index.html kodu)
===PRODUCT.HTML===
(product.html kodu)
===CONTACT.HTML===
(contact.html kodu)
"""

# Kullanıcı boş bırakırsa ödevdeki örnek talep kullanılır
ORNEK_TALEP = (
    "Modern, fütüristik bir oyuncu ekipmanları ve teknoloji mağazası (CyberGear) oluştur. "
    "Koyu tema (Dark Mode) üzerine neon turkuaz ve mor vurgular kullan. Ana sayfa, ürün detay "
    "ve iletişim sayfaları aynı üst menü (navbar) ve alt bilgi (footer) tasarımını paylaşsın. "
    "Ürünler ortak bir JSON dosyasından çekilsin; kategori filtreleme ve canlı arama çalışsın."
)


def utf8_ayarla():
    """Windows konsolunda Türkçe karakterlerin bozulmaması için giriş/çıkışı UTF-8 yapar."""
    for akis in (sys.stdin, sys.stdout, sys.stderr):
        try:
            akis.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def magaza_talebi_al():
    """Kullanıcıdan sektör, marka adı, tema modu ve renk paletini alıp tek bir talep metni oluşturur."""
    print("=" * 60)
    print("  YZ DESTEKLİ E-TİCARET VİTRİNİ ÜRETİCİ - 1. ADIM")
    print("=" * 60)
    print("Mağaza konseptinizi tanımlayın (hepsini boş bırakırsanız örnek CyberGear talebi kullanılır).\n")

    sektor = input("Sektör (örn. oyuncu ekipmanları ve teknoloji): ").strip()
    marka = input("Marka adı (örn. CyberGear): ").strip()
    tema = input("Tema modu (Dark Mode / Light Mode): ").strip()
    renkler = input("Ana renk paleti (örn. neon turkuaz ve mor): ").strip()

    if not any((sektor, marka, tema, renkler)):
        print("\n[Bilgi] Örnek talep kullanılıyor.")
        return ORNEK_TALEP

    return (
        f"Sektör: {sektor or 'genel e-ticaret'}\n"
        f"Marka adı: {marka or 'Mağazam'}\n"
        f"Tema modu: {tema or 'Dark Mode'}\n"
        f"Ana renk paleti: {renkler or 'mağaza konseptine uygun modern renkler'}\n"
        "Ana sayfa, ürün detay ve iletişim sayfaları aynı üst menü (navbar) ve alt bilgi (footer) "
        "tasarımını paylaşsın. Ürünler ortak bir JSON dosyasından çekilsin; kategori filtreleme "
        "ve canlı arama çalışsın."
    )


def api_anahtari_al():
    """Gemini API anahtarını terminalden ister (yazarken ekranda görünmez)."""
    while True:
        anahtar = getpass("Gemini API anahtarınızı girin (yapıştırıp Enter'a basın): ").strip()
        if anahtar:
            return anahtar
        print("[UYARI] API anahtarı boş olamaz, tekrar deneyin.")


def gemini_istegi(api_anahtari, magaza_talebi):
    """Sistem mesajı + kullanıcı talebini Gemini'ye gönderir, ham metin yanıtını döndürür."""
    client = genai.Client(api_key=api_anahtari)
    icerik = sistem_mesaji + "\n\nKullanıcı Mağaza Talebi:\n" + magaza_talebi

    response = None
    for model in [MODEL_ADI] + YEDEK_MODELLER:
        for deneme in range(1, DENEME_SAYISI + 1):
            try:
                print(f"  -> {model} (deneme {deneme}/{DENEME_SAYISI})")
                response = client.models.generate_content(
                    model=model, contents=icerik, config=URETIM_AYARLARI)
                break
            except errors.ServerError as hata:
                # 503/500: sunucu yoğun -> bekleyip tekrar dene
                print(f"     [UYARI] Sunucu yoğun ({hata.code}).", end=" ")
                if deneme < DENEME_SAYISI:
                    bekle = BEKLEME_SURELERI[min(deneme - 1, len(BEKLEME_SURELERI) - 1)]
                    print(f"{bekle} sn sonra tekrar denenecek...")
                    time.sleep(bekle)
                else:
                    print("Sonraki modele geçiliyor.")
        if response is not None:
            break

    if response is None:
        raise RuntimeError("Tüm modeller şu an yoğun. Birkaç dakika sonra tekrar deneyin.")
    ham_cikti = response.text
    if not ham_cikti or not ham_cikti.strip():
        raise ValueError("API boş yanıt döndürdü.")
    return ham_cikti


def markdown_temizle(metin):
    """Olası ```json, ```html ve ``` işaretlerini temizler."""
    for isaret in ("```json", "```html", "```"):
        metin = metin.replace(isaret, "")
    return metin.strip()


def yaniti_ayristir(ham_cikti):
    """Ayraç etiketlerine göre yanıtı {dosya_adi: icerik} sözlüğüne böler."""
    konumlar = []
    for dosya_adi, etiket in DOSYALAR.items():
        indeks = ham_cikti.find(etiket)
        if indeks == -1:
            raise ValueError(
                f"Yanıtta {etiket} etiketi bulunamadı (yanıt yarıda kesilmiş olabilir).")
        konumlar.append((indeks, dosya_adi, etiket))
    konumlar.sort()

    parcalar = {}
    for i, (baslangic, dosya_adi, etiket) in enumerate(konumlar):
        icerik_baslangic = baslangic + len(etiket)
        bitis = konumlar[i + 1][0] if i + 1 < len(konumlar) else len(ham_cikti)
        icerik = markdown_temizle(ham_cikti[icerik_baslangic:bitis])
        if not icerik:
            raise ValueError(f"{dosya_adi} içeriği boş geldi.")
        parcalar[dosya_adi] = icerik
    return parcalar


def json_dogrula(json_metni):
    """products.json içeriğini json.loads() ile doğrular; ürün listesini döndürür."""
    try:
        urunler = json.loads(json_metni)
    except json.JSONDecodeError as hata:
        raise ValueError(f"products.json geçerli bir JSON değil: {hata}")

    if not isinstance(urunler, list):
        raise ValueError("products.json bir JSON dizisi değil.")
    if len(urunler) < MIN_URUN_SAYISI:
        raise ValueError(
            f"products.json en az {MIN_URUN_SAYISI} ürün içermeli, {len(urunler)} ürün geldi.")

    for sira, urun in enumerate(urunler, start=1):
        if not isinstance(urun, dict):
            raise ValueError(f"{sira}. kayıt bir JSON nesnesi değil.")
        eksikler = [alan for alan in ZORUNLU_ALANLAR if alan not in urun]
        if eksikler:
            raise ValueError(f"{sira}. üründe eksik alan(lar): {', '.join(eksikler)}")
        if not str(urun["gorsel"]).startswith("https://placehold.co/600x400/"):
            raise ValueError(f"{sira}. ürünün görseli placehold.co/600x400 formatında değil.")

    return urunler


def dosyalari_kaydet(parcalar, urunler):
    """Dosyaları UTF-8 kodlamasıyla proje klasörüne kaydeder."""
    for dosya_adi, icerik in parcalar.items():
        yol = os.path.join(KLASOR, dosya_adi)
        with open(yol, "w", encoding="utf-8") as dosya:
            if dosya_adi == "products.json":
                # Doğrulanmış veriyi düzgün girintili olarak yaz
                json.dump(urunler, dosya, ensure_ascii=False, indent=2)
            else:
                dosya.write(icerik)
        print(f"  [OK] Kaydedildi: {dosya_adi}")


def main():
    utf8_ayarla()
    api_anahtari = api_anahtari_al()
    magaza_talebi = magaza_talebi_al()

    print(f"\nGemini ({MODEL_ADI}) ile 4 dosya üretiliyor, lütfen bekleyin...")
    try:
        ham_cikti = gemini_istegi(api_anahtari, magaza_talebi)
        parcalar = yaniti_ayristir(ham_cikti)
        urunler = json_dogrula(parcalar["products.json"])
    except Exception as hata:
        print(f"\n[HATA] {hata}")
        print("Hiçbir dosya kaydedilmedi. Lütfen tekrar deneyin.")
        sys.exit(1)

    print(f"\n[OK] products.json doğrulandı: {len(urunler)} ürün, "
          f"{len({u['kategori'] for u in urunler})} kategori.")
    dosyalari_kaydet(parcalar, urunler)

    print("\nTamamlandı! Siteyi görüntülemek için bu klasörde şu komutu çalıştırın:")
    print("  python -m http.server 8000")
    print("Ardından tarayıcıda açın: http://localhost:8000")


if __name__ == "__main__":
    main()
