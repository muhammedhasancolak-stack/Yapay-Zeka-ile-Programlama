# Teslim Notu

Kaynak kodları yapay zekâ ile analiz edip Türkçe README üreten terminal uygulaması.

## Kurulum (Windows, PowerShell)

Python 3.10 veya üzeri gerekir.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

API anahtarı `GEMINI_API_KEY` adlı ortam değişkeninden okunur (`GOOGLE_API_KEY` de olur). `Path` değişkeninin
içine değil, bu adla ayrı bir değişken olarak eklenmelidir. Tanımladıktan sonra terminali yeniden açın.
Anahtarı göstermeden kontrol etmek için:

```powershell
[bool]$env:GEMINI_API_KEY
```

## Çalıştırma

```powershell
.venv\Scripts\python main.py
```

Otomatik testler (internet ve anahtar gerekmez):

```powershell
.venv\Scripts\python -m unittest discover -s tests
```

## Föyden farklı olan nokta

Föy OpenAI API istiyor. Uygulama `openai` kütüphanesini kullanır, ancak istekleri Gemini'nin OpenAI uyumlu
adresine gönderir. Gemini anahtarı yoksa ve `OPENAI_API_KEY` tanımlıysa kod değişmeden OpenAI kullanılır.

## Modüller

| Dosya | Görev |
|---|---|
| `main.py` | Menü ve ana akış |
| `config.py` | Ayarlar, sağlayıcı ve model seçimi |
| `kaynak.py` | Dosya okuma, klasör tarama |
| `yapay_zeka.py` | Sistem mesajları, API istekleri |
| `belge.py` | Belge adları, yazma, yedekleme |
| `kalite.py` | README denetimi ve puanlama |
| `gecmis.py` | İşlem geçmişi (CSV) |
| `hatalar.py` | Hata sınıfları |

## Tamamlanmayanlar

- Gerçek API çıktıları (`output/`), T1, T2, T7, T8 ve ekran görüntüleri henüz eklenmedi; bkz. `test_sonuclari.md`.
- `ornekler/src/BankaHesabi.java` derste verilen dosya değildir; dersteki sürümle değiştirilmelidir.
- İsteğe bağlı özellikler (Mermaid, İngilizce çıktı, sürüm karşılaştırma) yapılmadı.
