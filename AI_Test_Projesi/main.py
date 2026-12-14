"""
YAPAY ZEKÂ DESTEKLİ OTOMATİK BİRİM TEST VE HATA ANALİZ SİSTEMİ

Seçilen Python kaynak kodunu okur, sözdizimini kontrol eder, Gemini API ile
unittest testleri üretir, testleri subprocess ile çalıştırır, başarısız testleri
yapay zekâya analiz ettirir ve sonuçları rapor.txt dosyasına yazar.
"""

import ast
import datetime
import getpass
import os
import re
import subprocess
import sys

try:
    from google import genai
    from google.genai import errors as genai_errors
    from google.genai import types as genai_types
    GENAI_YUKLU = True
except ImportError:
    GENAI_YUKLU = False


# ----------------------------------------------------------------------------
# Sabitler
# ----------------------------------------------------------------------------
KLASOR = os.path.dirname(os.path.abspath(__file__))
VARSAYILAN_HEDEF = "hedef.py"
TEST_DOSYASI = "test_uretilen.py"
RAPOR_DOSYASI = "rapor.txt"
HARIC_DOSYALAR = {"main.py", TEST_DOSYASI}
MODEL_ADI = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")
TEST_ZAMAN_ASIMI = 120  # saniye

# Windows terminalinde Türkçe karakter ve ANSI renk desteği
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except AttributeError:
    pass
if os.name == "nt":
    os.system("")  # ANSI renk kodlarını etkinleştirir

RENK = {
    "OK": "\033[92m",
    "UYARI": "\033[93m",
    "HATA": "\033[91m",
    "AI": "\033[96m",
    "BILGI": "\033[94m",
    "KALIN": "\033[1m",
    "SIFIRLA": "\033[0m",
}

# Programın o anki durumu (aşamalar arasında paylaşılır)
durum = {
    "hedef_dosya": VARSAYILAN_HEDEF,
    "kaynak_kod": None,
    "sozdizimi_ok": False,
    "test_kodu": None,
    "test_kaydedildi": False,
    "test_sonucu": None,
    "analiz": None,
    "ai_analiz": None,
}
istemci = None


# ----------------------------------------------------------------------------
# Yardımcı ekran fonksiyonları
# ----------------------------------------------------------------------------
def etiket(tur, mesaj):
    """[OK], [UYARI], [HATA], [AI] gibi renkli durum etiketiyle mesaj yazar."""
    renk = RENK.get(tur, "")
    print(f"{renk}[{tur}]{RENK['SIFIRLA']} {mesaj}")


def asama(no, mesaj, sonuc=None):
    """[AŞAMA n] biçiminde aşama satırı yazar."""
    satir = f"{RENK['KALIN']}[AŞAMA {no}]{RENK['SIFIRLA']} {mesaj}"
    if sonuc:
        renk = RENK.get(sonuc, "")
        satir = f"{satir:<70} {renk}[{sonuc}]{RENK['SIFIRLA']}"
    print(satir)


def cizgi(karakter="=", uzunluk=60):
    print(karakter * uzunluk)


def baslik_yaz():
    """Program başlığını ve menüyü düzenli biçimde gösterir."""
    print()
    cizgi()
    print(f"{RENK['KALIN']}  YAPAY ZEKÂ DESTEKLİ OTOMATİK BİRİM TEST VE HATA ANALİZ SİSTEMİ{RENK['SIFIRLA']}")
    cizgi()
    print(f"  Hedef dosya : {durum['hedef_dosya']}")
    print(f"  Model       : {MODEL_ADI}")
    cizgi("-")
    print("  1 - Kaynak kodu göster")
    print("  2 - Kaynak kodu sözdizimi kontrolü yap")
    print("  3 - Yapay zekâ ile test üret")
    print("  4 - Üretilen testleri göster")
    print("  5 - Testleri çalıştır")
    print("  6 - Test sonuçlarını analiz et")
    print("  7 - Yapay zekâ ile hata analizi yap")
    print("  8 - Rapor oluştur / göster")
    print("  9 - Tüm işlemleri sırayla otomatik çalıştır")
    print("  0 - Çıkış")
    cizgi()


# ----------------------------------------------------------------------------
# Dosya seçimi ve kaynak kod işlemleri
# ----------------------------------------------------------------------------
def python_dosyalarini_listele():
    """Klasördeki test edilebilir .py dosyalarını listeler."""
    dosyalar = []
    for ad in sorted(os.listdir(KLASOR)):
        if ad.endswith(".py") and ad not in HARIC_DOSYALAR and not ad.startswith("test_"):
            dosyalar.append(ad)
    return dosyalar


def durumu_sifirla():
    """Hedef dosya değişince önceki aşamaların sonuçlarını temizler."""
    for anahtar in ("kaynak_kod", "test_kodu", "test_sonucu", "analiz", "ai_analiz"):
        durum[anahtar] = None
    durum["sozdizimi_ok"] = False
    durum["test_kaydedildi"] = False


def dosya_sec():
    """Kullanıcının test edilecek .py dosyasını listeden ya da adını yazarak seçmesini sağlar."""
    dosyalar = python_dosyalarini_listele()
    if not dosyalar:
        etiket("UYARI", "Klasörde test edilebilecek .py dosyası bulunamadı.")
        return

    print("\nKlasördeki Python dosyaları:")
    for i, ad in enumerate(dosyalar, 1):
        isaret = "  <- seçili" if ad == durum["hedef_dosya"] else ""
        print(f"  {i} - {ad}{isaret}")

    secim = input(f"Dosya numarası veya adı (Enter = {durum['hedef_dosya']}): ").strip()
    if not secim:
        return

    if secim.isdigit() and 1 <= int(secim) <= len(dosyalar):
        yeni = dosyalar[int(secim) - 1]
    else:
        yeni = secim if secim.endswith(".py") else secim + ".py"
        if not os.path.isfile(os.path.join(KLASOR, yeni)):
            etiket("HATA", f"'{yeni}' dosyası bulunamadı. Seçim değiştirilmedi.")
            return
        if yeni in HARIC_DOSYALAR:
            etiket("UYARI", f"'{yeni}' test edilecek dosya olarak seçilemez.")
            return

    if yeni != durum["hedef_dosya"]:
        durum["hedef_dosya"] = yeni
        durumu_sifirla()
    etiket("OK", f"Hedef dosya: {yeni}")


def kaynak_kodu_oku():
    """Hedef dosyayı varlığını kontrol ederek UTF-8 ile güvenli biçimde okur."""
    yol = os.path.join(KLASOR, durum["hedef_dosya"])
    if not os.path.isfile(yol):
        etiket("HATA", f"{durum['hedef_dosya']} dosyası bulunamadı: {yol}")
        return None
    try:
        with open(yol, "r", encoding="utf-8") as f:
            kod = f.read()
    except UnicodeDecodeError:
        etiket("HATA", f"{durum['hedef_dosya']} UTF-8 olarak okunamadı.")
        return None
    except OSError as hata:
        etiket("HATA", f"Dosya okunamadı: {hata}")
        return None

    if not kod.strip():
        etiket("UYARI", f"{durum['hedef_dosya']} dosyası boş.")
        return None

    durum["kaynak_kod"] = kod
    return kod


def kaynak_kodu_goster():
    """Menü 1: dosya seçtirir ve kaynak kodu satır numaralarıyla gösterir."""
    dosya_sec()
    kod = kaynak_kodu_oku()
    if kod is None:
        return
    print()
    cizgi("-")
    for no, satir in enumerate(kod.splitlines(), 1):
        print(f"{no:4} | {satir}")
    cizgi("-")
    etiket("OK", f"{durum['hedef_dosya']} okundu ({len(kod.splitlines())} satır).")


def kod_kontrol(kod=None, dosya_adi=None, sessiz=False):
    """ast.parse() ile Python sözdizimini kontrol eder. Hata varsa satır ve mesajı gösterir."""
    if kod is None:
        kod = durum["kaynak_kod"] or kaynak_kodu_oku()
        if kod is None:
            return False
        dosya_adi = durum["hedef_dosya"]
    try:
        ast.parse(kod, filename=dosya_adi or "<kod>")
    except SyntaxError as hata:
        if not sessiz:
            etiket("HATA", f"Sözdizimi hatası! Satır {hata.lineno}: {hata.msg}")
            if hata.text:
                print(f"       {hata.text.rstrip()}")
                if hata.offset:
                    print("       " + " " * (hata.offset - 1) + "^")
        return False
    return True


def sozdizimi_kontrolu_yap():
    """Menü 2: kaynak kodun sözdizimini kontrol eder ve sonucu duruma kaydeder."""
    kod = kaynak_kodu_oku()
    if kod is None:
        durum["sozdizimi_ok"] = False
        return False
    sonuc = kod_kontrol(kod, durum["hedef_dosya"])
    durum["sozdizimi_ok"] = sonuc
    if sonuc:
        etiket("OK", f"{durum['hedef_dosya']} sözdizimi geçerli.")
    else:
        etiket("UYARI", "Sözdizimi hatalı kod yapay zekâya gönderilmeyecek.")
    return sonuc


# ----------------------------------------------------------------------------
# Yapay zekâ (Gemini) işlemleri
# ----------------------------------------------------------------------------
def api_anahtari_al():
    """API anahtarını önce ortam değişkeninden alır, yoksa terminalden gizli olarak sorar."""
    anahtar = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if anahtar:
        return anahtar.strip()

    etiket("BILGI", "GEMINI_API_KEY ortam değişkeni bulunamadı.")
    try:
        anahtar = getpass.getpass("Gemini API anahtarını yapıştırın (ekranda görünmez): ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return None
    if not anahtar:
        etiket("UYARI", "API anahtarı girilmedi.")
        return None
    os.environ["GEMINI_API_KEY"] = anahtar  # sadece bu oturum için saklanır
    return anahtar


def istemci_olustur():
    """Gemini istemcisini (bir kez) oluşturur."""
    global istemci
    if istemci is not None:
        return istemci
    if not GENAI_YUKLU:
        etiket("HATA", "google-genai paketi yüklü değil. Kurulum: py -m pip install google-genai")
        return None
    anahtar = api_anahtari_al()
    if not anahtar:
        return None
    try:
        istemci = genai.Client(api_key=anahtar)
    except Exception as hata:
        etiket("HATA", f"Gemini istemcisi oluşturulamadı: {hata}")
        istemci = None
    return istemci


def ai_iste(sistem_mesaji, kullanici_mesaji):
    """Gemini'ye istek gönderir; her türlü hatayı yakalayıp None döndürür."""
    global istemci
    if istemci_olustur() is None:
        return None
    try:
        cevap = istemci.models.generate_content(
            model=MODEL_ADI,
            contents=kullanici_mesaji,
            config=genai_types.GenerateContentConfig(
                system_instruction=sistem_mesaji,
                temperature=0.2,
            ),
        )
        metin = cevap.text
    except genai_errors.APIError as hata:
        etiket("HATA", f"Gemini API hatası ({hata.code}): {hata.message}")
        if hata.code in (401, 403) or "API key" in str(hata.message):
            # Anahtar geçersiz olabilir: bir sonraki denemede yeniden sorulsun
            istemci = None
            os.environ.pop("GEMINI_API_KEY", None)
            os.environ.pop("GOOGLE_API_KEY", None)
        return None
    except Exception as hata:
        etiket("HATA", f"Yapay zekâya bağlanılamadı: {hata}")
        return None

    if not metin or not metin.strip():
        etiket("UYARI", "Yapay zekâdan boş cevap geldi.")
        return None
    return metin


def kod_blogunu_temizle(metin):
    """AI cevabındaki ```python ... ``` gibi Markdown kalıntılarını temizler."""
    eslesme = re.search(r"```(?:python|py)?\s*\n(.*?)```", metin, re.DOTALL)
    if eslesme:
        return eslesme.group(1).strip() + "\n"
    return metin.strip() + "\n"


TEST_SISTEM_MESAJI = """Sen kıdemli bir Python QA/test otomasyon mühendisisin.
Görevin, verilen Python kaynak kodu için Python'un standart `unittest` modülüyle birim testleri yazmaktır.

Kurallar:
1. YALNIZCA çalıştırılabilir Python kodu döndür. Açıklama, Markdown, ``` işaretleri kullanma.
2. Test edilecek modülü `from {modul} import *` satırıyla içe aktar (modül adı: {modul}).
3. `unittest.TestCase` sınıfından türeyen bir test sınıfı yaz.
4. EN AZ 8 anlamlı test metodu yaz. Her metot tek bir durumu test etsin ve açıklayıcı bir isme sahip olsun.
5. Aşağıdaki test türlerinin hepsini mümkün olduğunca kapsa:
   - Normal durum (geçerli pozitif değerler)
   - Sınır değerler (ör. %0 ve %100 indirim, eşik değerin hemen altı/tam eşik/üstü)
   - Hatalı girdi (negatif değer, sıfır, negatif adet vb.)
   - Geçersiz oran (izin verilen aralığın dışı)
   - Ondalıklı değer (ör. 99.90 gibi float)
   - İstisna testi (assertRaises ile ValueError beklentisi)
   - İş kuralları (ör. ücretsiz kargo eşiğinin altı ve üstü)
   - Büyük değerler
6. Beklenen değerleri kaynak koddaki docstring ve kurallara göre ELLE hesapla; float karşılaştırmada assertAlmostEqual kullan.
7. Dosyanın sonunda `if __name__ == "__main__": unittest.main()` bulunsun.
"""

DUZELTME_SISTEM_MESAJI = """Sen bir Python uzmanısın. Sana sözdizimi hatası içeren bir unittest kodu verilecek.
Hatayı düzelt ve YALNIZCA düzeltilmiş, çalıştırılabilir Python kodunu döndür. Açıklama veya Markdown kullanma."""


def test_kodu_uret():
    """Kaynak kodu yapay zekâya göndererek unittest kodu üretir; bozuk gelirse bir kez düzelttirir."""
    if not durum["sozdizimi_ok"]:
        etiket("UYARI", "Önce 2 numaralı seçenekle sözdizimi kontrolü yapılmalı ve kod geçerli olmalı.")
        return None

    modul = os.path.splitext(durum["hedef_dosya"])[0]
    sistem = TEST_SISTEM_MESAJI.format(modul=modul)
    istek = f"Modül adı: {modul}\n\nKaynak kod:\n{durum['kaynak_kod']}"

    etiket("AI", f"Gemini ({MODEL_ADI}) test kodu üretiyor, lütfen bekleyin...")
    cevap = ai_iste(sistem, istek)
    if cevap is None:
        etiket("HATA", "Test kodu üretilemedi.")
        return None

    kod = kod_blogunu_temizle(cevap)
    if not kod.strip():
        etiket("HATA", "Üretilen test kodu boş.")
        return None

    if not kod_kontrol(kod, TEST_DOSYASI):
        etiket("UYARI", "AI'dan gelen test kodu bozuk. Bir kez otomatik düzeltme isteniyor...")
        cevap = ai_iste(DUZELTME_SISTEM_MESAJI, f"Düzeltilecek kod:\n{kod}")
        if cevap is None:
            return None
        kod = kod_blogunu_temizle(cevap)
        if not kod_kontrol(kod, TEST_DOSYASI):
            etiket("HATA", "Düzeltilmiş kod da geçersiz. Test üretimi durduruldu.")
            return None
        etiket("OK", "Test kodu düzeltildi.")

    test_sayisi = len(re.findall(r"^\s+def test_\w+", kod, re.MULTILINE))
    if test_sayisi < 8:
        etiket("UYARI", f"AI {test_sayisi} test üretti (en az 8 istenmişti).")

    durum["test_kodu"] = kod
    durum["test_kaydedildi"] = False
    durum["test_sonucu"] = durum["analiz"] = durum["ai_analiz"] = None
    etiket("OK", f"{test_sayisi} test metodu üretildi.")
    return kod


def test_dosyasini_kaydet(kod=None):
    """Üretilen kodu test_uretilen.py dosyasına kaydeder ve boş olmadığını kontrol eder."""
    kod = kod or durum["test_kodu"]
    if not kod:
        etiket("UYARI", "Kaydedilecek test kodu yok. Önce 3 numaralı seçenekle test üretin.")
        return False
    yol = os.path.join(KLASOR, TEST_DOSYASI)
    try:
        with open(yol, "w", encoding="utf-8") as f:
            f.write(kod)
    except OSError as hata:
        etiket("HATA", f"{TEST_DOSYASI} kaydedilemedi: {hata}")
        return False

    if os.path.getsize(yol) == 0:
        etiket("HATA", f"{TEST_DOSYASI} boş kaydedildi.")
        return False
    durum["test_kaydedildi"] = True
    return True


def uretilen_testleri_goster():
    """Menü 4: test_uretilen.py dosyasının içeriğini gösterir."""
    yol = os.path.join(KLASOR, TEST_DOSYASI)
    if not os.path.isfile(yol):
        etiket("UYARI", f"{TEST_DOSYASI} henüz yok. Önce 3 numaralı seçenekle test üretin.")
        return
    with open(yol, "r", encoding="utf-8") as f:
        icerik = f.read()
    if not icerik.strip():
        etiket("UYARI", f"{TEST_DOSYASI} boş.")
        return
    print()
    cizgi("-")
    for no, satir in enumerate(icerik.splitlines(), 1):
        print(f"{no:4} | {satir}")
    cizgi("-")


# ----------------------------------------------------------------------------
# Test çalıştırma ve analiz
# ----------------------------------------------------------------------------
def testleri_calistir():
    """test_uretilen.py dosyasını subprocess ile çalıştırır; stdout, stderr ve returncode yakalar."""
    yol = os.path.join(KLASOR, TEST_DOSYASI)
    if not os.path.isfile(yol) or os.path.getsize(yol) == 0:
        etiket("UYARI", "Çalıştırılacak test dosyası yok. Önce 3 numaralı seçenekle test üretin.")
        return None

    ortam = dict(os.environ, PYTHONIOENCODING="utf-8")
    try:
        sonuc = subprocess.run(
            [sys.executable, "-m", "unittest", "-v", os.path.splitext(TEST_DOSYASI)[0]],
            cwd=KLASOR,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=TEST_ZAMAN_ASIMI,
            env=ortam,
        )
    except subprocess.TimeoutExpired:
        etiket("HATA", f"Testler {TEST_ZAMAN_ASIMI} saniyede tamamlanmadı (zaman aşımı).")
        return None
    except OSError as hata:
        etiket("HATA", f"Testler çalıştırılamadı: {hata}")
        return None

    durum["test_sonucu"] = {
        "stdout": sonuc.stdout,
        "stderr": sonuc.stderr,
        "returncode": sonuc.returncode,
    }
    durum["analiz"] = durum["ai_analiz"] = None

    print()
    if sonuc.stdout.strip():
        print(sonuc.stdout.rstrip())
    if sonuc.stderr.strip():
        print(sonuc.stderr.rstrip())  # unittest raporu stderr'e yazar
    print()
    if sonuc.returncode == 0:
        etiket("OK", "Tüm testler başarılı.")
    else:
        etiket("UYARI", f"Testlerde başarısızlık var (returncode={sonuc.returncode}).")
    return durum["test_sonucu"]


def sayi_eki(sayi):
    """Sayıya Türkçe iyelik ekini getirir: 8'i, 2'si, 3'ü, 6'sı, 10'u ..."""
    ekler = {0: "ı", 1: "i", 2: "si", 3: "ü", 4: "ü", 5: "i", 6: "sı", 7: "si", 8: "i", 9: "u"}
    onlar = {10: "u", 20: "si", 30: "u", 40: "ı", 50: "si", 60: "ı", 70: "i", 80: "i", 90: "ı"}
    if sayi == 0:
        ek = "ı"
    elif sayi % 10:
        ek = ekler[sayi % 10]
    elif sayi % 100:
        ek = onlar[sayi % 100]
    elif sayi % 1000:
        ek = "ü"  # yüz
    else:
        ek = "i"  # bin
    return f"{sayi}'{ek}"


def test_sonucu_analiz_et(sonuc=None):
    """Test çıktısından toplam / başarılı / başarısız / hata / atlanan sayılarını çıkarır."""
    sonuc = sonuc or durum["test_sonucu"]
    if not sonuc:
        etiket("UYARI", "Analiz edilecek test sonucu yok. Önce 5 numaralı seçenekle testleri çalıştırın.")
        return None

    cikti = sonuc["stdout"] + "\n" + sonuc["stderr"]
    toplam_es = re.search(r"Ran (\d+) tests?", cikti)
    toplam = int(toplam_es.group(1)) if toplam_es else 0

    def say(anahtar):
        es = re.search(rf"{anahtar}=(\d+)", cikti)
        return int(es.group(1)) if es else 0

    basarisiz = say("failures")
    hata = say("errors")
    atlanan = say("skipped")
    basarili = max(toplam - basarisiz - hata - atlanan, 0)
    gecti = sonuc["returncode"] == 0

    if toplam == 0:
        ozet = "Hiç test çalışmadı (test dosyası yüklenemedi olabilir)."
    elif gecti:
        ozet = f"{toplam} testin {sayi_eki(basarili)} geçti, hepsi başarılı."
    else:
        parcalar = []
        if basarisiz:
            parcalar.append(f"{sayi_eki(basarisiz)} başarısız")
        if hata:
            parcalar.append(f"{sayi_eki(hata)} hata verdi")
        ozet = f"{toplam} testin {sayi_eki(basarili)} geçti, " + ", ".join(parcalar or ["başarısızlık var"]) + "."

    analiz = {
        "toplam": toplam,
        "basarili": basarili,
        "basarisiz": basarisiz,
        "hata": hata,
        "atlanan": atlanan,
        "gecti": gecti and toplam > 0,
        "ozet": ozet,
    }
    durum["analiz"] = analiz

    print()
    cizgi("-")
    print(f"  Toplam test    : {toplam}")
    print(f"  {RENK['OK']}Başarılı{RENK['SIFIRLA']}       : {basarili}")
    print(f"  {RENK['UYARI']}Başarısız{RENK['SIFIRLA']}      : {basarisiz}")
    print(f"  {RENK['HATA']}Hata veren{RENK['SIFIRLA']}     : {hata}")
    if atlanan:
        print(f"  Atlanan        : {atlanan}")
    print(f"  returncode     : {sonuc['returncode']}")
    cizgi("-")
    etiket("OK" if analiz["gecti"] else "UYARI", ozet)
    return analiz


HATA_ANALIZ_SISTEM_MESAJI = """Sen deneyimli bir Python yazılım test uzmanısın.
Sana bir kaynak kod, bu kod için yazılmış unittest testleri ve testlerin çalıştırma çıktısı verilecek.
Başarısız olan veya hata veren HER test için Türkçe olarak şunları yaz:
- Test adı
- Ne beklendi, ne oldu
- Karar: "HATA KAYNAK KODDA" veya "HATA TESTTE" (kaynak koddaki docstring/kuralları esas al)
- Gerekçe (1-3 cümle)
- Önerilen düzeltme (gerekirse kısa kod parçası)
En sonda 2-3 cümlelik genel bir değerlendirme yaz. Markdown başlıkları kullanma, düz metin yaz."""


def hata_analizi():
    """Başarısız test çıktısını kaynak kod ve test koduyla birlikte yapay zekâya gönderir."""
    sonuc = durum["test_sonucu"]
    if not sonuc:
        etiket("UYARI", "Önce 5 numaralı seçenekle testleri çalıştırın.")
        return None
    analiz = durum["analiz"] or test_sonucu_analiz_et(sonuc)
    if analiz and analiz["gecti"]:
        etiket("OK", "Tüm testler başarılı; hata analizi gerekmiyor.")
        durum["ai_analiz"] = "Tüm testler başarılı olduğu için hata analizi yapılmadı."
        return durum["ai_analiz"]

    test_kodu = durum["test_kodu"]
    if not test_kodu:
        yol = os.path.join(KLASOR, TEST_DOSYASI)
        if os.path.isfile(yol):
            with open(yol, "r", encoding="utf-8") as f:
                test_kodu = f.read()

    istek = (
        f"KAYNAK KOD ({durum['hedef_dosya']}):\n{durum['kaynak_kod']}\n\n"
        f"TEST KODU ({TEST_DOSYASI}):\n{test_kodu}\n\n"
        f"TEST ÇIKTISI (stdout):\n{sonuc['stdout']}\n\n"
        f"TEST ÇIKTISI (stderr):\n{sonuc['stderr']}"
    )
    etiket("AI", "Gemini başarısız testleri analiz ediyor, lütfen bekleyin...")
    cevap = ai_iste(HATA_ANALIZ_SISTEM_MESAJI, istek)
    if cevap is None:
        etiket("HATA", "Hata analizi alınamadı.")
        return None

    durum["ai_analiz"] = cevap.strip()
    print()
    cizgi("-")
    print(durum["ai_analiz"])
    cizgi("-")
    etiket("AI", "Hata analizi tamamlandı.")
    return durum["ai_analiz"]


# ----------------------------------------------------------------------------
# Raporlama
# ----------------------------------------------------------------------------
def rapor_olustur():
    """Test sonuçlarını ve AI analizini rapor.txt dosyasına yeni bir bölüm olarak ekler."""
    if not durum["test_sonucu"]:
        etiket("UYARI", "Rapor için test sonucu yok. Önce testleri çalıştırın (5).")
        return False
    analiz = durum["analiz"] or test_sonucu_analiz_et()
    simdi = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S")
    sonuc = durum["test_sonucu"]

    satirlar = [
        "=" * 70,
        f"ÇALIŞTIRMA TARİHİ/SAATİ : {simdi}",
        f"HEDEF DOSYA            : {durum['hedef_dosya']}",
        f"MODEL                  : {MODEL_ADI}",
        "-" * 70,
        "TEST SONUCU",
        f"  Durum       : {'BAŞARILI' if analiz['gecti'] else 'BAŞARISIZ'}",
        f"  returncode  : {sonuc['returncode']}",
        f"  Toplam      : {analiz['toplam']}",
        f"  Başarılı    : {analiz['basarili']}",
        f"  Başarısız   : {analiz['basarisiz']}",
        f"  Hata veren  : {analiz['hata']}",
        f"  Özet        : {analiz['ozet']}",
        "-" * 70,
        "TEST ÇIKTISI",
        (sonuc["stdout"] + sonuc["stderr"]).strip(),
        "-" * 70,
        "YAPAY ZEKÂ HATA ANALİZİ",
        durum["ai_analiz"] or "(Hata analizi yapılmadı.)",
        "=" * 70,
        "",
        "",
    ]
    yol = os.path.join(KLASOR, RAPOR_DOSYASI)
    try:
        with open(yol, "a", encoding="utf-8") as f:  # önceki raporlar korunur
            f.write("\n".join(satirlar))
    except OSError as hata:
        etiket("HATA", f"Rapor yazılamadı: {hata}")
        return False
    return True


def rapor_goster():
    """rapor.txt dosyasının içeriğini gösterir."""
    yol = os.path.join(KLASOR, RAPOR_DOSYASI)
    if not os.path.isfile(yol):
        etiket("UYARI", f"{RAPOR_DOSYASI} henüz oluşturulmamış.")
        return
    with open(yol, "r", encoding="utf-8") as f:
        print()
        print(f.read().rstrip())


def rapor_menusu():
    """Menü 8: güncel sonuç varsa rapor oluşturur, ardından raporu gösterir."""
    if durum["test_sonucu"]:
        if rapor_olustur():
            etiket("OK", f"{RAPOR_DOSYASI} dosyasına yeni bölüm eklendi.")
    else:
        etiket("UYARI", "Yeni rapor için test sonucu yok; mevcut rapor gösteriliyor.")
    rapor_goster()


# ----------------------------------------------------------------------------
# Tüm akış ve menü
# ----------------------------------------------------------------------------
def tumunu_calistir():
    """Menü 9: okuma → kontrol → test üretimi → kaydetme → çalıştırma → analiz → rapor."""
    print()
    dosya = durum["hedef_dosya"]

    asama(1, f"{dosya} okunuyor...")
    if kaynak_kodu_oku() is None:
        asama(1, f"{dosya} okunamadı.", "HATA")
        return
    asama(1, f"{dosya} okundu.", "OK")

    asama(2, "Python sözdizimi kontrol ediliyor...")
    if not kod_kontrol(durum["kaynak_kod"], dosya):
        durum["sozdizimi_ok"] = False
        asama(2, "Sözdizimi hatalı, işlem durduruldu.", "HATA")
        return
    durum["sozdizimi_ok"] = True
    asama(2, "Sözdizimi geçerli.", "OK")

    asama(3, "Yapay zekâ testleri üretiyor...")
    if test_kodu_uret() is None:
        asama(3, "Test kodu üretilemedi, sonraki aşamalar durduruldu.", "HATA")
        return
    asama(3, "Test kodu üretildi.", "OK")

    if not test_dosyasini_kaydet():
        asama(4, f"{TEST_DOSYASI} kaydedilemedi, işlem durduruldu.", "HATA")
        return
    asama(4, f"{TEST_DOSYASI} kaydedildi.", "OK")

    asama(5, "Testler çalıştırılıyor...")
    if testleri_calistir() is None:
        asama(5, "Testler çalıştırılamadı, işlem durduruldu.", "HATA")
        return
    analiz = test_sonucu_analiz_et()

    if analiz["gecti"]:
        asama(6, "Tüm testler geçti, hata analizi gerekmiyor.", "OK")
        durum["ai_analiz"] = "Tüm testler başarılı olduğu için hata analizi yapılmadı."
    else:
        asama(6, "Yapay zekâ hata analizi yapıyor...")
        if hata_analizi() is None:
            asama(6, "Hata analizi alınamadı (rapor yine de yazılacak).", "UYARI")

    if rapor_olustur():
        asama(7, f"{RAPOR_DOSYASI} oluşturuldu.", "OK")
    else:
        asama(7, f"{RAPOR_DOSYASI} oluşturulamadı.", "HATA")


def test_uret_menusu():
    """Menü 3: test üretir ve dosyaya kaydeder."""
    if test_kodu_uret() is None:
        return
    if test_dosyasini_kaydet():
        etiket("OK", f"{TEST_DOSYASI} kaydedildi. 4 ile görüntüleyebilir, 5 ile çalıştırabilirsiniz.")


def menu():
    """Kullanıcı seçimlerini yönetir; hatalı seçimde program kapanmaz."""
    islemler = {
        "1": kaynak_kodu_goster,
        "2": sozdizimi_kontrolu_yap,
        "3": test_uret_menusu,
        "4": uretilen_testleri_goster,
        "5": testleri_calistir,
        "6": test_sonucu_analiz_et,
        "7": hata_analizi,
        "8": rapor_menusu,
        "9": tumunu_calistir,
    }
    while True:
        baslik_yaz()
        try:
            secim = input("Seçiminiz: ").strip()
        except EOFError:
            print()
            break
        if secim == "0":
            etiket("OK", "Programdan çıkılıyor. Güle güle!")
            break
        islem = islemler.get(secim)
        if islem is None:
            etiket("HATA", "Geçersiz seçim. Lütfen 0-9 arasında bir sayı girin.")
            continue
        try:
            islem()
        except KeyboardInterrupt:
            print()
            etiket("UYARI", "İşlem kullanıcı tarafından iptal edildi.")
        except Exception as hata:  # beklenmeyen hata programı kapatmasın
            etiket("HATA", f"Beklenmeyen hata: {hata}")
        try:
            input("\nDevam etmek için Enter'a basın...")
        except EOFError:
            break


def main():
    baslik = "YAPAY ZEKÂ DESTEKLİ OTOMATİK BİRİM TEST VE HATA ANALİZ SİSTEMİ"
    print(f"\n{RENK['KALIN']}{baslik}{RENK['SIFIRLA']}")
    try:
        if istemci_olustur() is None:
            etiket("UYARI", "Yapay zekâ bağlantısı kurulamadı. AI gerektiren işlemlerde tekrar denenecek.")
        else:
            etiket("OK", "Gemini istemcisi hazır.")
        dosya_sec()
        menu()
    except KeyboardInterrupt:
        print()
        etiket("OK", "Program kapatıldı.")


if __name__ == "__main__":
    main()
