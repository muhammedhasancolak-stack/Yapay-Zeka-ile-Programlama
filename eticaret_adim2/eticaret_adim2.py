"""
Yapay Zekâ Destekli E-Ticaret - 2. Adım
Sepet Yönetimi, Kupon Motoru ve Ödeme Akışı

Tek bir Gemini API isteğiyle app.js + cart.html + checkout.html dosyalarını üretir,
===APP.JS=== / ===CART.HTML=== / ===CHECKOUT.HTML=== ayraçlarına göre ayrıştırır,
proje klasörüne kaydeder ve 1. adımdaki sayfalara (index, product, contact)
ortak sepet motorunu (app.js) otomatik bağlar.

Tasarım tutarlılığı için 1. adımdaki index.html'den renk paleti (:root),
font ailesi ve navbar (<header>) HTML'i okunup sistem talimatına bağlam olarak verilir.

Kurulum:
    pip install google-genai
Çalıştırma:
    python eticaret_adim2.py                 -> Gemini ile üret + entegre et
    python eticaret_adim2.py --sadece-entegre -> API çağırmadan yalnızca entegrasyon
Siteyi görüntüleme (fetch için yerel sunucu şart, file:// ile çalışmaz):
    python -m http.server 8000   ->   http://localhost:8000
"""
import os
import re
import shutil
import sys
import time
from datetime import datetime
from getpass import getpass

# API anahtarı koda yazılmaz; program başlarken terminalden istenir.
MODEL_ADI = "gemini-3.5-flash-lite"
YEDEK_MODELLER = ["gemini-2.5-flash"]
DENEME_SAYISI = 3
BEKLEME_SURELERI = [10, 20]

# Dosyalar bu betiğin bulunduğu proje klasörüne kaydedilir (1. adım dosyalarıyla aynı klasör)
KLASOR = os.path.dirname(os.path.abspath(__file__))

# Dosya adı -> ayraç etiketi
DOSYALAR = {
    "app.js": "===APP.JS===",
    "cart.html": "===CART.HTML===",
    "checkout.html": "===CHECKOUT.HTML===",
}

# 1. adımda üretilen ve app.js'e bağlanacak sayfalar
ONCEKI_SAYFALAR = ["index.html", "product.html", "contact.html"]

# Basit içerik doğrulaması: her dosyada bulunması zorunlu ifadeler
ZORUNLU_ICERIK = {
    "app.js": ["eticaret_sepet", "sepeteEkle", "adetDegistir", "urunuSil",
               "sepetiTemizle", "sepet-sayac", "localStorage"],
    "cart.html": ["app.js", "OGRENCI20", "HOSGELDIN100", "checkout.html", "sepet-sayac"],
    "checkout.html": ["app.js", "SP-", "sepet-sayac", "rotateY"],
}

SCRIPT_ETIKETI = '<script src="app.js"></script>'


def utf8_ayarla():
    """Windows konsolunda Türkçe karakterlerin bozulmaması için giriş/çıkışı UTF-8 yapar."""
    for akis in (sys.stdin, sys.stdout, sys.stderr):
        try:
            akis.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def dosya_oku(dosya_adi):
    # newline="" -> dosyanın satır sonları (CRLF/LF) olduğu gibi korunur
    with open(os.path.join(KLASOR, dosya_adi), "r", encoding="utf-8", newline="") as f:
        return f.read()


def dosya_yaz(dosya_adi, icerik):
    with open(os.path.join(KLASOR, dosya_adi), "w", encoding="utf-8", newline="") as f:
        f.write(icerik)


# ---------------------------------------------------------------------------
# 1) Mevcut siteden tasarım bağlamını çıkar
# ---------------------------------------------------------------------------
def tasarim_baglami_cikar():
    """index.html'den :root renk paleti, font ailesi, navbar HTML'i ve
    1. adım sayfalarındaki gömülü JS fonksiyon adlarını çıkarır."""
    index_yolu = os.path.join(KLASOR, "index.html")
    if not os.path.exists(index_yolu):
        raise FileNotFoundError(
            "index.html bulunamadı. Bu betiği 1. adımın proje klasöründe çalıştırın.")

    index = dosya_oku("index.html")

    root = re.search(r":root\s*\{[^}]*\}", index)
    font = re.search(r"font-family\s*:\s*([^;]+);", index)
    header = re.search(r"<header\b.*?</header>", index, re.S)
    nav_css = re.search(r"/\*\s*Navbar\s*\*/(.*?)/\*\s*Hero", index, re.S)

    fonksiyonlar = {}
    for sayfa in ONCEKI_SAYFALAR:
        yol = os.path.join(KLASOR, sayfa)
        if os.path.exists(yol):
            adlar = re.findall(r"function\s+(\w+)\s*\(([^)]*)\)", dosya_oku(sayfa))
            fonksiyonlar[sayfa] = [f"{ad}({param.strip()})" for ad, param in adlar]

    return {
        "root": root.group(0) if root else "(bulunamadı)",
        "font": font.group(1).strip() if font else "'Segoe UI', sans-serif",
        "header": header.group(0) if header else "(bulunamadı)",
        "nav_css": nav_css.group(1).strip() if nav_css else "",
        "fonksiyonlar": fonksiyonlar,
    }


def sistem_mesaji_olustur(baglam):
    fonksiyon_listesi = "\n".join(
        f"  - {sayfa}: {', '.join(adlar) or '(yok)'}" for sayfa, adlar in baglam["fonksiyonlar"].items())

    return f"""Sen deneyimli bir e-ticaret ön yüz (front-end) geliştiricisisin.
1. adımda üretilmiş bir e-ticaret vitrinine (index.html, product.html, contact.html, products.json)
sepet yönetimi, kupon motoru ve ödeme akışı ekliyorsun.
TEK YANITTA TAM OLARAK 3 dosya üret: app.js, cart.html, checkout.html.

=== MEVCUT SİTENİN TASARIM BAĞLAMI (BİREBİR UY) ===
Yeni sayfalar mevcut siteyle birebir görsel uyum sağlamalı. Aynı renk paletini, aynı fontu
ve AYNI navbar HTML yapısını kullan (sepet ikonu <a href="cart.html" class="cart-icon"> olsun).

Renk paleti (CSS değişkenleri):
{baglam["root"]}

Font ailesi: {baglam["font"]}

Navbar CSS:
{baglam["nav_css"]}

Navbar HTML (1. adımdaki):
{baglam["header"]}

Footer: <footer><p>&copy; 2025 TeknoMarket. Tüm hakları saklıdır. Cyberpunk Teknoloji Üssü.</p></footer>

=== 1) app.js (Ortak Sepet & Durum Motoru) ===
- localStorage Yönetimi: Sepet verilerini 'eticaret_sepet' anahtarı altında JSON dizisi
  [{{id, ad, fiyat, gorsel, adet, stok}}] olarak saklama ve okuma (bozuk JSON'da boş dizi dön).
- Sepet Fonksiyonları:
  * sepeteEkle(urun, adet): ürün sepette varsa adedini artırır, stok sınırını AŞMAZ.
    'urun' bir ürün nesnesi VEYA ürün id'si olabilir; id gelirse fetch('products.json') ile ürünü bul.
  * adetDegistir(id, delta), urunuSil(id), sepetiTemizle()
- Kupon motoru: 'OGRENCI20' -> ara toplamdan %20 indirim, 'HOSGELDIN100' -> 100 TL sabit indirim.
  Uygulanan kupon 'eticaret_kupon' anahtarında saklansın (checkout sayfası da kullanacak).
- Sipariş özeti hesaplama fonksiyonu: Ara Toplam, İndirim, Kargo (indirimli tutar 1500 TL ve üzeri
  ücretsiz, altında 75 TL), KDV (%20, indirimli tutar üzerinden), Genel Toplam.
- Global Rozet & Bildirim: Tüm sayfalarda üst menüdeki #sepet-sayac rozetini anlık güncelle;
  ürün eklendiğinde sağ üstte 3 saniye görünüp kaybolan Toast bildirimi ('Ürün sepete eklendi!').
  Toast'un CSS'ini app.js JavaScript ile <head>'e eklesin (1. adım sayfalarında stil yok).
- Navbar'daki .cart-icon öğesi <div> ise tıklandığında cart.html'e yönlendirsin.
- 1. ADIM UYUMLULUĞU (ÇOK ÖNEMLİ): app.js, 1. adımdaki sayfalara </body> öncesinde, sayfanın kendi
  gömülü <script>'inden SONRA eklenecek. Bu sayfalarda şu global fonksiyonlar tanımlı:
{fonksiyon_listesi}
  Bu sayfalar eski 'sepet' anahtarına [{{id, adet}}] yazıyor ve alert() kullanıyor.
  app.js bu fonksiyonları ortak motora yönlendirmeli:
  * index.html'deki sepeteEkle(id) çağrısı yeni sepeteEkle() ile çalışmalı.
  * sepetSayaciniGuncelle() yeni rozet güncelleme fonksiyonuna yönlendirilmeli.
  * product.html'deki urunuSepeteEkle(), global 'guncelUrun' ve #adet-input değeriyle sepeteEkle()'yi çağırmalı.
  * product.html'deki adetDegistir('azalt'|'artir') (tek parametre) adet seçicisi BOZULMAMALI:
    app.js'teki adetDegistir tek parametreyle çağrılırsa sayfanın orijinal fonksiyonunu çalıştırsın.
    Bunun için orijinali window.adetDegistir'den yakala ve yeni fonksiyonu 'function' bildirimiyle
    DEĞİL, window.adetDegistir = function(...) ataması ile tanımla (hoisting orijinali ezer).
  * Eski 'sepet' anahtarındaki kayıtları products.json yardımıyla bir kez yeni yapıya taşı.

=== 2) cart.html (Sepetim & Kupon Sistemi) ===
- Dinamik Sepet Tablosu: ürün görseli, adı, birim fiyatı, (- / +) adet kontrolü, satır toplamı ve
  silme butonu. Sepet boşsa 'Sepetiniz şu an boş' mesajı ve 'Alışverişe Dön' butonu (index.html).
- İndirim Kuponu: kupon alanı + Uygula butonu; geçerli kodda başarı mesajı, geçersiz kodda kırmızı uyarı.
- Sipariş Özeti Kartı: Ara Toplam, İndirim Tutarı, Kargo Ücreti, KDV (%20), Genel Toplam dinamik
  hesaplansın; 'Ödemeye Geç' butonu checkout.html'e yönlendirsin.
- Para birimi tr-TR formatında 'TL' ile gösterilsin.

=== 3) checkout.html (Ödeme & Sipariş Onayı) ===
- Teslimat Adresi Formu: Ad Soyad, Telefon (05XX XXX XX XX format kontrolü, regex /^05\\d{{9}}$/),
  İl, İlçe ve Açık Adres alanları. Hatalı alanların altında kırmızı hata mesajı.
- İnteraktif Sanal Kredi Kartı: Kart Numarası (4'lü gruplar halinde), Kart Sahibi ve Son Kullanma
  Tarihi (AA/YY) ekrandaki görsel kart üzerinde anlık güncellensin; CVV alanına odaklanınca
  kartın arka yüzü CSS 3D flip ile dönsün (perspective, transform-style: preserve-3d,
  backface-visibility: hidden, rotateY(180deg)); CVV alanından çıkınca ön yüze dönsün.
- Kart doğrulama: 16 hane, geçerli ve geçmemiş son kullanma tarihi, 3 haneli CVV.
- Sipariş Onayı & Takip Kodu: Doğrulamalar geçince 'Siparişi Onayla' butonuyla sepet temizlensin,
  rastgele Sipariş Numarası (#SP-YYYY-XXXX, ör. #SP-2026-4819) ile sipariş özet fişi gösterilsin.
- Sepet boşsa ödeme formu yerine boş sepet mesajı göster. Kart bilgilerini HİÇBİR YERE kaydetme.

=== ORTAK KURALLAR ===
- cart.html ve checkout.html, </body> öncesinde <script src="app.js"></script> ile app.js'i yüklesin,
  ardından kendi sayfa betiklerini gömülü <script> olarak içersin. CSS sayfa içinde <style> olsun.
- Modern JavaScript (ES6+), responsive tasarım, <html lang="tr">, <meta charset="UTF-8">, Türkçe arayüz.
- Kullanıcı verisini innerHTML'e eklerken HTML kaçışı (escape) yap.

=== ÇIKTI FORMATI (ÇOK ÖNEMLİ) ===
Yanıtı YALNIZCA aşağıdaki 3 ayraç etiketiyle ver. Etiketlerin dışında hiçbir açıklama, yorum
veya Markdown yazma. Her etiketin altına o dosyanın TAM içeriğini yaz:

===APP.JS===
(app.js kodu)
===CART.HTML===
(cart.html kodu)
===CHECKOUT.HTML===
(checkout.html kodu)
"""


# ---------------------------------------------------------------------------
# 2) Gemini isteği
# ---------------------------------------------------------------------------
def api_anahtari_al():
    """Gemini API anahtarını terminalden ister (yazarken ekranda görünmez)."""
    while True:
        anahtar = getpass("Gemini API anahtarınızı girin (yapıştırıp Enter'a basın): ").strip()
        if anahtar:
            return anahtar
        print("[UYARI] API anahtarı boş olamaz, tekrar deneyin.")


def gemini_istegi(api_anahtari, sistem_mesaji):
    """Sistem mesajını Gemini'ye gönderir, ham metin yanıtını döndürür (503'te yeniden dener)."""
    from google import genai
    from google.genai import errors, types

    ayarlar = types.GenerateContentConfig(temperature=0.3, max_output_tokens=65536)
    client = genai.Client(api_key=api_anahtari)
    icerik = sistem_mesaji + "\n\nKullanıcı Talebi:\nYukarıdaki kurallara göre 3 dosyayı üret."

    response = None
    for model in [MODEL_ADI] + YEDEK_MODELLER:
        for deneme in range(1, DENEME_SAYISI + 1):
            try:
                print(f"  -> {model} (deneme {deneme}/{DENEME_SAYISI})")
                response = client.models.generate_content(
                    model=model, contents=icerik, config=ayarlar)
                break
            except errors.ServerError as hata:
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


# ---------------------------------------------------------------------------
# 3) Ayrıştırma & doğrulama
# ---------------------------------------------------------------------------
def markdown_temizle(metin):
    """Olası ```javascript, ```js, ```html ve ``` işaretlerini temizler."""
    metin = re.sub(r"```[a-zA-Z]*", "", metin)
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


def icerik_dogrula(parcalar):
    """Her dosyada zorunlu ifadelerin bulunduğunu ve HTML'lerin tam olduğunu kontrol eder."""
    for dosya_adi, ifadeler in ZORUNLU_ICERIK.items():
        icerik = parcalar[dosya_adi]
        eksikler = [ifade for ifade in ifadeler if ifade not in icerik]
        if eksikler:
            raise ValueError(f"{dosya_adi} içinde eksik ifade(ler): {', '.join(eksikler)}")
        if dosya_adi.endswith(".html") and "</html>" not in icerik.lower():
            raise ValueError(f"{dosya_adi} eksik görünüyor (</html> yok, yanıt kesilmiş olabilir).")


def dosyalari_kaydet(parcalar):
    """Var olan dosyaları yedek/ klasörüne yedekleyip yenilerini UTF-8 olarak kaydeder."""
    yedek_klasoru = os.path.join(KLASOR, "yedek", datetime.now().strftime("%Y%m%d_%H%M%S"))
    for dosya_adi, icerik in parcalar.items():
        yol = os.path.join(KLASOR, dosya_adi)
        if os.path.exists(yol):
            os.makedirs(yedek_klasoru, exist_ok=True)
            shutil.copy2(yol, os.path.join(yedek_klasoru, dosya_adi))
        dosya_yaz(dosya_adi, icerik)
        print(f"  [OK] Kaydedildi: {dosya_adi}")
    if os.path.isdir(yedek_klasoru):
        print(f"  [Bilgi] Önceki sürümler yedeklendi: {os.path.relpath(yedek_klasoru, KLASOR)}")


# ---------------------------------------------------------------------------
# 4) 1. adım sayfalarına entegrasyon
# ---------------------------------------------------------------------------
def sepet_ikonunu_baglantiya_cevir(icerik):
    """<div class="cart-icon">...</div> -> <a href="cart.html" class="cart-icon">...</a>"""
    return re.sub(
        r'<div(\s+)class="cart-icon"([^>]*)>(.*?)</div>',
        r'<a href="cart.html"\1class="cart-icon"\2>\3</a>',
        icerik, count=1, flags=re.S)


def onceki_sayfalari_entegre_et():
    """1. adımdaki sayfalara app.js'i bağlar ve sepet ikonunu cart.html'e yönlendirir."""
    for sayfa in ONCEKI_SAYFALAR:
        yol = os.path.join(KLASOR, sayfa)
        if not os.path.exists(yol):
            print(f"  [ATLANDI] {sayfa} bulunamadı.")
            continue

        icerik = dosya_oku(sayfa)
        yeni = icerik
        degisiklikler = []

        if "app.js" not in yeni:
            # Son </body> etiketinden önce ekle (sayfanın kendi script'inden SONRA yüklenmeli)
            konum = yeni.rfind("</body>")
            if konum == -1:
                print(f"  [UYARI] {sayfa} içinde </body> yok, script eklenemedi.")
            else:
                satir_sonu = "\r\n" if "\r\n" in yeni else "\n"
                yeni = yeni[:konum] + SCRIPT_ETIKETI + satir_sonu + yeni[konum:]
                degisiklikler.append("app.js bağlandı")

        if 'href="cart.html"' not in yeni:
            guncel = sepet_ikonunu_baglantiya_cevir(yeni)
            if guncel != yeni:
                yeni = guncel
                degisiklikler.append("sepet ikonu -> cart.html")

        if yeni != icerik:
            dosya_yaz(sayfa, yeni)
            print(f"  [OK] {sayfa}: {', '.join(degisiklikler)}")
        else:
            print(f"  [OK] {sayfa}: zaten entegre")


def main():
    utf8_ayarla()
    sadece_entegre = "--sadece-entegre" in sys.argv

    print("=" * 64)
    print("  YZ DESTEKLİ E-TİCARET - 2. ADIM: SEPET, KUPON VE ÖDEME")
    print("=" * 64)

    if not sadece_entegre:
        try:
            baglam = tasarim_baglami_cikar()
        except FileNotFoundError as hata:
            print(f"[HATA] {hata}")
            sys.exit(1)
        print("[OK] Tasarım bağlamı index.html'den okundu (renk paleti, font, navbar).")

        api_anahtari = api_anahtari_al()
        print(f"\nGemini ({MODEL_ADI}) ile app.js, cart.html ve checkout.html üretiliyor...")
        try:
            ham_cikti = gemini_istegi(api_anahtari, sistem_mesaji_olustur(baglam))
            parcalar = yaniti_ayristir(ham_cikti)
            icerik_dogrula(parcalar)
        except Exception as hata:
            print(f"\n[HATA] {hata}")
            print("Hiçbir dosya değiştirilmedi. Lütfen tekrar deneyin.")
            sys.exit(1)

        print("\n[OK] Yanıt ayrıştırıldı ve doğrulandı.")
        dosyalari_kaydet(parcalar)

    print("\n1. adım sayfaları ortak sepet motoruna bağlanıyor...")
    onceki_sayfalari_entegre_et()

    print("\nTamamlandı! Siteyi görüntülemek için bu klasörde şu komutu çalıştırın:")
    print("  python -m http.server 8000")
    print("Ardından tarayıcıda açın: http://localhost:8000")


if __name__ == "__main__":
    main()
