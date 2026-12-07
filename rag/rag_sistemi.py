"""
YAPAY ZEKÂ DESTEKLİ KURUMSAL RAG BİLGİ SİSTEMİ
Konu: Kuzeyşehir MYO Staj Yönergesi (kurgusal belge)

Çalıştırma:
    python rag_sistemi.py          -> terminal modu (çıkmak için q)
    python rag_sistemi.py --gui    -> Tkinter arayüzü

API anahtarı kodda DEĞİL, GEMINI_API_KEY ortam değişkeninde tutulur.
"""

import os
import re
import sys
from datetime import datetime

# ---------------------------------------------------------------------------
# AYARLAR
# ---------------------------------------------------------------------------
KLASOR = os.path.dirname(os.path.abspath(__file__))
PDF_DOSYASI = os.path.join(KLASOR, "staj_yonergesi.pdf")
TXT_DOSYASI = os.path.join(KLASOR, "staj_yonergesi.txt")   # PDF yoksa yedek
LOG_DOSYASI = os.path.join(KLASOR, "rag_log.txt")

MODEL_ADI = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
EN_FAZLA_PARCA = 3     # bağlama eklenecek en fazla parça sayısı
MIN_PUAN = 1           # bu puanın altındaki parçalar bağlama eklenmez
KOK_UZUNLUGU = 5       # Türkçe ekler için kelimenin ilk 5 harfi karşılaştırılır

BULUNAMADI_MESAJI = "Bu bilgi kurum belgesinde bulunmamaktadır."

# Soru içinde anlam taşımayan, her yerde geçebilen kelimeler (puanlamaya katılmaz)
DURAK_KELIMELER = {
    "ve", "veya", "ile", "bir", "bu", "şu", "o", "da", "de", "mi", "mı", "mu", "mü",
    "ne", "nedir", "neler", "nasıl", "kaç", "kim", "kimden", "kime", "hangi", "nerede",
    "zaman", "için", "gibi", "kadar", "olarak", "olan", "en", "çok", "az", "var", "yok",
    "mıdır", "midir", "mudur", "müdür", "dır", "dir", "ise", "ya", "ki", "her",
    "öğrenci", "öğrenciler", "öğrencinin", "staj", "stajı", "stajın", "staja", "stajda",
}

# Gemini'ye giden sistem kuralları (Aşama 4 - Güvenlik Kuralı)
SISTEM_KURALLARI = f"""Sen bir kurum içi soru-cevap asistanısın.
Kurallar:
1. SADECE sana verilen BAĞLAM metnindeki bilgileri kullan.
2. Kendi genel bilgini, tahminini veya varsayımını ASLA ekleme.
3. Bağlamda sorunun cevabı yoksa veya yeterli değilse yalnızca şunu yaz:
   "{BULUNAMADI_MESAJI}"
4. Cevabı Türkçe, kısa ve net ver (en fazla 2-3 cümle).
5. Cevabın sonuna kullandığın parça numaralarını [Parça X] biçiminde ekle."""


# ---------------------------------------------------------------------------
# 1) VERİ HAZIRLAMA
# ---------------------------------------------------------------------------
def belgeyi_oku():
    """Kurum belgesini PDF'ten okur; PDF yoksa veya okunamazsa .txt dosyasını kullanır."""
    if os.path.exists(PDF_DOSYASI):
        try:
            from pypdf import PdfReader
            okuyucu = PdfReader(PDF_DOSYASI)
            metin = "\n".join(sayfa.extract_text() or "" for sayfa in okuyucu.pages)
            if metin.strip():
                return metin, os.path.basename(PDF_DOSYASI)
        except ImportError:
            print("Uyarı: pypdf kurulu değil, .txt dosyası kullanılacak.")
        except Exception as hata:
            print(f"Uyarı: PDF okunamadı ({hata}), .txt dosyası kullanılacak.")

    with open(TXT_DOSYASI, encoding="utf-8") as dosya:
        return dosya.read(), os.path.basename(TXT_DOSYASI)


def belgeyi_parcala(metin):
    """Belgeyi 'Madde N' başlıklarına göre anlamlı küçük parçalara ayırır.
    PDF'ten gelen satır kırılmaları ve fazla boşluklar önce temizlenir."""
    metin = re.sub(r"\s+", " ", metin)                     # tüm boşlukları tek boşluk yap
    bolumler = re.split(r"(?=Madde\s+\d+\s*-)", metin)     # her 'Madde N -' öncesinden böl
    # Başlık satırı gibi 'Madde' ile başlamayan kısımlar parça sayılmaz
    return [b.strip() for b in bolumler if b.strip().startswith("Madde")]


# ---------------------------------------------------------------------------
# 2) RETRIEVAL (İlgili bilgiyi bulma)
# ---------------------------------------------------------------------------
def kelimelere_ayir(metin):
    """Metni küçük harfe çevirir, noktalama işaretlerini temizler ve kelimelere böler."""
    # Python'un lower() fonksiyonu Türkçe I/İ harflerini yanlış çevirir, önce elle düzeltiyoruz
    metin = metin.replace("I", "ı").replace("İ", "i").lower()
    metin = re.sub(r"[^\w\s]", " ", metin)                 # noktalama -> boşluk
    return metin.split()


def kok_al(kelime):
    """Basit kök: kelimenin ilk KOK_UZUNLUGU harfi (defteri/defterini -> 'defte')."""
    return kelime[:KOK_UZUNLUGU]


def benzerlik_hesapla(soru, parca):
    """Soru ile belge parçası arasındaki ortak kelime (kök) sayısını puan olarak döndürür."""
    soru_kokleri = {kok_al(k) for k in kelimelere_ayir(soru) if k not in DURAK_KELIMELER}
    parca_kokleri = {kok_al(k) for k in kelimelere_ayir(parca) if k not in DURAK_KELIMELER}
    return len(soru_kokleri & parca_kokleri)


def ilgili_parcalari_getir(soru, parcalar):
    """Tüm parçaları puanlar, büyükten küçüğe sıralar ve en ilgili en fazla 3 parçayı seçer.
    Dönüş: [(parca_no, puan, parca_metni), ...]"""
    puanlar = []
    for no, parca in enumerate(parcalar, start=1):
        puan = benzerlik_hesapla(soru, parca)
        if puan >= MIN_PUAN:                               # puanı 0 olanlar elenir
            puanlar.append((no, puan, parca))
    puanlar.sort(key=lambda x: x[1], reverse=True)
    return puanlar[:EN_FAZLA_PARCA]


# ---------------------------------------------------------------------------
# 3) GENERATION (Bulunan bilgiye dayanarak cevap üretme)
# ---------------------------------------------------------------------------
def geminiye_sor(soru, ilgili_parcalar):
    """Seçilen bağlamı ve soruyu Gemini API'ye gönderir, model cevabını döndürür."""
    # İlgili parça yoksa API'ye hiç gitmeden sabit cevap verilir (bilgi uydurma riski yok)
    if not ilgili_parcalar:
        return BULUNAMADI_MESAJI

    api_anahtari = os.environ.get("GEMINI_API_KEY")
    if not api_anahtari:
        raise RuntimeError("GEMINI_API_KEY ortam değişkeni tanımlı değil. README'ye bakın.")

    from google import genai
    from google.genai import types

    # Seçilen parçalar tek bir bağlam metnine dönüştürülür
    baglam = "\n".join(f"[Parça {no}] {metin}" for no, _, metin in ilgili_parcalar)
    istem = f"BAĞLAM:\n{baglam}\n\nSORU: {soru}"

    istemci = genai.Client(api_key=api_anahtari)
    cevap = istemci.models.generate_content(
        model=MODEL_ADI,
        contents=istem,
        config=types.GenerateContentConfig(
            system_instruction=SISTEM_KURALLARI,
            temperature=0,                                 # daha tutarlı cevaplar için
        ),
    )
    return (cevap.text or "").strip() or BULUNAMADI_MESAJI


# ---------------------------------------------------------------------------
# 4) KAYIT
# ---------------------------------------------------------------------------
def sorguyu_kaydet(soru, cevap, ilgili_parcalar):
    """Soru, cevap, kullanılan parçalar ve tarih/saat bilgisini rag_log.txt'ye ekler."""
    zaman = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    kaynaklar = ", ".join(f"Parça {no} (puan {p})" for no, p, _ in ilgili_parcalar) or "yok"
    try:
        with open(LOG_DOSYASI, "a", encoding="utf-8") as log:
            log.write(f"[{zaman}]\nSoru: {soru}\nKaynaklar: {kaynaklar}\nCevap: {cevap}\n")
            log.write("-" * 60 + "\n")
    except OSError as hata:
        print(f"Uyarı: Log dosyasına yazılamadı: {hata}")


# ---------------------------------------------------------------------------
# ORTAK SORGU AKIŞI (terminal ve arayüz ikisi de bunu kullanır)
# ---------------------------------------------------------------------------
def soruyu_isle(soru, parcalar):
    """Tek bir soru için Retrieval + Generation + kayıt yapar.
    Dönüş: (cevap, ilgili_parcalar, hata_mesaji)"""
    ilgili = ilgili_parcalari_getir(soru, parcalar)
    hata_mesaji = None
    try:
        cevap = geminiye_sor(soru, ilgili)
    except RuntimeError as hata:                           # API anahtarı eksik
        cevap, hata_mesaji = "", str(hata)
    except Exception as hata:                              # bağlantı / API / beklenmeyen hatalar
        try:
            from google.genai import errors
            if isinstance(hata, errors.APIError):
                hata_mesaji = f"Gemini API hatası ({hata.code}): {hata.message}"
        except ImportError:
            pass
        if hata_mesaji is None:
            hata_mesaji = f"Beklenmeyen hata: {type(hata).__name__}: {hata}"
        cevap = ""
    sorguyu_kaydet(soru, cevap or f"HATA: {hata_mesaji}", ilgili)
    return cevap, ilgili, hata_mesaji


# ---------------------------------------------------------------------------
# 5) TERMİNAL MODU
# ---------------------------------------------------------------------------
def rag_sistemi_calistir():
    """Tüm RAG sürecini terminalde yönetir; kullanıcı 'q' girene kadar soru alır."""
    print("=" * 64)
    print("  YAPAY ZEKÂ DESTEKLİ KURUMSAL RAG BİLGİ SİSTEMİ")
    print("  Kuzeyşehir MYO Staj Yönergesi")
    print("=" * 64)

    try:
        metin, kaynak = belgeyi_oku()
    except Exception as hata:
        print(f"HATA: Kurum belgesi okunamadı: {hata}")
        return
    parcalar = belgeyi_parcala(metin)
    print(f"Belge: {kaynak} | Toplam parça sayısı: {len(parcalar)} | Model: {MODEL_ADI}")
    print("Çıkmak için 'q' yazın.\n")

    while True:
        try:
            soru = input("Sorunuz: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if soru.lower() == "q":
            break
        if not soru:
            continue

        cevap, ilgili, hata_mesaji = soruyu_isle(soru, parcalar)

        print(f"\nSoru: {soru}")
        print(f"Toplam parça: {len(parcalar)}")
        print("En ilgili parçalar:")
        if ilgili:
            for no, puan, parca in ilgili:
                print(f"  [Parça {no}] (benzerlik puanı: {puan}) {parca}")
        else:
            print("  İlgili parça bulunamadı.")
        if hata_mesaji:
            print(f"\nHATA: {hata_mesaji}")
        else:
            print(f"\nCevap: {cevap}")
        print("-" * 64)

    print("Sistem kapatıldı.")


# ---------------------------------------------------------------------------
# 6) TKINTER ARAYÜZÜ (ek puan)
# ---------------------------------------------------------------------------
def arayuzu_calistir():
    """Aynı RAG akışını basit bir Tkinter penceresinde çalıştırır."""
    import tkinter as tk
    from tkinter import scrolledtext

    metin, kaynak = belgeyi_oku()
    parcalar = belgeyi_parcala(metin)

    pencere = tk.Tk()
    pencere.title("Kurumsal RAG Bilgi Sistemi")
    pencere.geometry("820x600")

    tk.Label(pencere, text="YAPAY ZEKÂ DESTEKLİ KURUMSAL RAG BİLGİ SİSTEMİ",
             font=("Segoe UI", 13, "bold")).pack(pady=(10, 0))
    tk.Label(pencere, text=f"Belge: {kaynak}  |  Toplam parça: {len(parcalar)}  |  Model: {MODEL_ADI}",
             fg="gray").pack()

    ust = tk.Frame(pencere)
    ust.pack(fill="x", padx=10, pady=10)
    giris = tk.Entry(ust, font=("Segoe UI", 11))
    giris.pack(side="left", fill="x", expand=True)

    cikti = scrolledtext.ScrolledText(pencere, wrap="word", font=("Segoe UI", 10))
    cikti.pack(fill="both", expand=True, padx=10, pady=(0, 10))
    cikti.tag_config("baslik", font=("Segoe UI", 10, "bold"))
    cikti.tag_config("hata", foreground="red")

    def sor(_olay=None):
        soru = giris.get().strip()
        if not soru:
            return
        cikti.delete("1.0", "end")
        cikti.insert("end", "Gemini'ye soruluyor...\n")
        pencere.update()

        cevap, ilgili, hata_mesaji = soruyu_isle(soru, parcalar)

        cikti.delete("1.0", "end")
        cikti.insert("end", "Soru: ", "baslik")
        cikti.insert("end", f"{soru}\n\n")
        cikti.insert("end", "Cevap: ", "baslik")
        if hata_mesaji:
            cikti.insert("end", f"HATA: {hata_mesaji}\n\n", "hata")
        else:
            cikti.insert("end", f"{cevap}\n\n")
        cikti.insert("end", "Kullanılan kaynak parçalar:\n", "baslik")
        if ilgili:
            for no, puan, parca in ilgili:
                cikti.insert("end", f"[Parça {no}] (benzerlik puanı: {puan})\n{parca}\n\n")
        else:
            cikti.insert("end", "İlgili parça bulunamadı.\n")

    giris.bind("<Return>", sor)
    tk.Button(ust, text="Sor", width=10, command=sor).pack(side="left", padx=(8, 0))
    giris.focus()
    pencere.mainloop()


if __name__ == "__main__":
    if "--gui" in sys.argv:
        arayuzu_calistir()
    else:
        rag_sistemi_calistir()
