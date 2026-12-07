# Yapay Zekâ Destekli Kurumsal RAG Bilgi Sistemi

Kurgusal **Kuzeyşehir MYO Staj Yönergesi** üzerinde çalışan RAG tabanlı soru-cevap sistemi.
Soru önce belgede aranır (Retrieval), en ilgili en fazla 3 madde seçilir ve yalnızca bu maddeler
Gemini'ye bağlam olarak gönderilir (Generation).

## Dosyalar

| Dosya | Açıklama |
|---|---|
| `rag_sistemi.py` | Python kaynak kodu |
| `staj_yonergesi.pdf` | Kurum belgesi (program bunu okur) |
| `staj_yonergesi.txt` | Belgenin metin hali (PDF okunamazsa yedek) |
| `rag_log.txt` | Sorgu geçmişi (program çalışınca oluşur) |
| `requirements.txt` | Gerekli kütüphaneler |

## Kullanılan kütüphaneler ve model

- Python 3.15.2
- `google-genai` 2.34.0 (Gemini API)
- `pypdf` 7.3.0 (PDF okuma)
- `tkinter` (Python ile birlikte gelir, arayüz için)
- Gemini modeli: `gemini-3.5-flash-lite` (`GEMINI_MODEL` ortam değişkeniyle değiştirilebilir)

## Kurulum

```powershell
pip install -r requirements.txt
```

API anahtarı kodun içinde **değildir**; ortam değişkeni olarak tanımlanır:

```powershell
$env:GEMINI_API_KEY = "buraya_kendi_anahtarınız"
```

## Çalıştırma

Terminal modu (çıkmak için `q`):

```powershell
python rag_sistemi.py
```

Tkinter arayüzü:

```powershell
python rag_sistemi.py --gui
```

## Nasıl çalışır?

1. Belge PDF'ten okunur ve `Madde N` başlıklarına göre 16 parçaya ayrılır.
2. Soru ve parçalar küçük harfe çevrilir, noktalama temizlenir, kelimelere bölünür.
3. Türkçe ekler için her kelimenin ilk 5 harfi kök kabul edilir; anlamsız kelimeler (ne, kaç, mi...) çıkarılır.
4. Benzerlik puanı = soru ile parçanın ortak kök sayısı. Puanı 0 olan parçalar elenir, en yüksek 3 parça seçilir.
5. Hiç ilgili parça yoksa API'ye gitmeden "Bu bilgi kurum belgesinde bulunmamaktadır." cevabı verilir.
6. Aksi halde soru + seçilen parçalar + sistem kuralları Gemini'ye `temperature=0` ile gönderilir.
7. Cevap, kullanılan parça numaraları ve puanları ekranda gösterilir, `rag_log.txt`'ye kaydedilir.
