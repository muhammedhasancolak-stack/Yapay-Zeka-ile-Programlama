# Yapay Zekâ Destekli Akıllı Kod Dokümantasyon Sistemi

Python, Java ve C++ kaynak kodlarını okuyup **Gemini API** ile analiz eden, Türkçe README üreten ve ürettiği
belgeyi denetleyen terminal uygulaması.

> **Not:** Ödev föyünde OpenAI API isteniyor. Bu projede onun yerine **Google Gemini API** kullanıldı.

## Dosyalar

| Dosya | Açıklama |
|---|---|
| `main.py` | Menü ve ana akış |
| `anahtar.py` | API anahtarını gizli olarak sorar ve doğrular |
| `config.py` | Ayarlar ve model seçimi |
| `kaynak.py` | Dosya okuma, klasör tarama |
| `yapay_zeka.py` | Sistem mesajları ve Gemini istekleri |
| `belge.py` | Belgeleri yazma ve yedekleme |
| `kalite.py` | README denetimi ve puanlama |
| `gecmis.py` | İşlem geçmişi (CSV) |
| `hatalar.py` | Hata sınıfları |
| `Baslat.bat` | Programı çift tıklamayla açar (kurulumdan sonra) |
| `ornekler/` | Test için örnek kaynak dosyalar |
| `output/` | Üretilen README, dosya belgeleri ve kalite raporu |
| `logs/` | İşlem geçmişi |
| `tests/` | Otomatik testler |
| `kanitlar/` | Test çıktıları, ekran görüntüleri ve video |
| `test_sonuclari.md`, `teslim_notu.md` | Test sonuçları ve teslim notu |

## Kullanılan kütüphaneler ve model

- Python 3.15.2
- `google-genai` 3.12.0 (Gemini API)
- `python-dotenv` 1.2.4 (isteğe bağlı `.env` dosyası)
- Gemini modeli: `gemini-3.5-flash-lite` (`config.py` içindeki `GEMINI_MODELI` satırından veya `GEMINI_MODEL` ortam değişkeniyle değiştirilebilir)

## Kurulum

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

API anahtarı kodun içinde **değildir**. Program açılırken sorar; yapıştırılan anahtar ekranda görünmez ve dosyaya
yazılmaz. `GEMINI_API_KEY` ortam değişkeni tanımlıysa boş bırakıp Enter'a basmak yeterlidir.

## Çalıştırma

`Baslat.bat` dosyasına çift tıklayın veya:

```powershell
.venv\Scripts\python main.py
```

Denemek için menüden `2` seçip klasör yolu olarak `ornekler/src` yazın.

Otomatik testler (internet ve anahtar gerekmez):

```powershell
.venv\Scripts\python -m unittest discover -s tests
```

## Nasıl çalışır?

1. Seçilen dosya veya klasör okunur; boş, desteklenmeyen ya da 20.000 karakteri aşan dosyalar nedeniyle birlikte atlanır.
2. Gönderilecek dosyalar listelenir ve paylaşım onayı istenir.
3. Her dosya Gemini'ye ayrı ayrı analiz ettirilir.
4. Analizler sekiz başlıklı tek bir README'de birleştirilir; var olan README önce yedeklenir.
5. README 100 üzerinden puanlanır. Eksik varsa bir kez yeniden ürettirilir.
6. Her işlem `logs/islem_gecmisi.csv` dosyasına kaydedilir.

## Ekran görüntüleri

Anahtar girişi (yanlış anahtar reddedilir, anahtar ekranda görünmez):

![Anahtar girişi](kanitlar/ekran_anahtar_girisi.png)

Klasör analizi:

![Klasör analizi](kanitlar/ekran_klasor_analizi.png)

## Video

[Programın çalışma kaydı](kanitlar/calisma_kaydi.mp4)
