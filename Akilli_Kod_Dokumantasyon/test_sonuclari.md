# Test Sonuçları

T1–T7, 23.12.2026 tarihinde `gemini-3.5-flash-lite` modeliyle gerçek API üzerinde çalıştırıldı. Ayrıca sahte sunucu
kullanan 22 otomatik test (`tests/test_uygulama.py`) başarılı.

| Test | Girdi / koşul | Gerçek sonuç | Durum | Kanıt |
|---|---|---|---|---|
| T1 | Menü 1: `ornekler/src/BankaHesabi.java` | README oluştu, 100/100; metot adları kodla aynı | Başarılı | `kanitlar/T1_java.txt`, `kanitlar/T1_README.md` |
| T2 | Menü 2: `ornekler/src` | 3 başarılı analiz, birleşik README (100/100) ve üç ek belge | Başarılı | `kanitlar/T2_klasor_analizi.png`, `kanitlar/T2_klasor.txt`, `output/docs/` |
| T3 | Menü 2: `ornekler/uygunsuz` (TXT ve boş `.py`) | İki dosya da atlandı, nedenleri yazıldı | Başarılı | `kanitlar/T3_uygunsuz_dosyalar.txt` |
| T4 | Menü 1: `olmayan/dosya.py` | "Yol bulunamadı" mesajı, menüye dönüldü | Başarılı | `kanitlar/T4_olmayan_yol.txt` |
| T5 | `tests/eksik_readme.md`, `output/README.md` olarak kopyalandı; menü 3 | 70/100; Kurulum, Dosya Yapısı ve tablo eksikleri bildirildi. Belge bir kez yeniden üretildi: 100/100 | Başarılı | `kanitlar/T5_kalite_kontrol.png`, `kanitlar/T5_eksik_basliklar.txt` |
| T6 | Menü 1, ağ bağlantısı kesik (program çalışmayan bir vekil sunucuya yönlendirildi) | Ağ hatası kaydedildi; README'nin SHA-256 özeti işlem öncesi ve sonrası aynı | Başarılı | `kanitlar/T6_ag_hatasi.png`, `kanitlar/T6_ag_hatasi.txt` |
| T7 | Menü 2: `ornekler/ayni_isim` (iki `islem.py`) | `ayni_isim_a_islem_py.md` ve `ayni_isim_b_islem_py.md` oluştu, çakışma yok | Başarılı | `kanitlar/T7_ayni_isim.txt`, `kanitlar/T7_belgeler/` |
| T8 | Üç kod öğesinin README ile elle karşılaştırılması | Aşağıdaki tablo | Öğrenci kontrolü bekliyor | Aşağıdaki tablo |

## T8: Elle doğrulama

| Öğe | Koddaki davranış | README'de yazan | Tutarlı mı? |
|---|---|---|---|
| `BankaHesabi.paraYatir(double miktar)` | `void`; miktar <= 0 ise `IllegalArgumentException`, değilse bakiyeye ekler | `double miktar`, `void`; para ekler, miktar <= 0 ise `IllegalArgumentException` | Evet |
| `BankaHesabi.paraCek(double miktar)` | `boolean`; miktar <= 0 veya bakiyeden büyükse `false`, değilse düşer ve `true` | `double miktar`, `boolean`; para çeker, miktar <= 0 veya bakiyeden büyükse `false` | Evet |
| `BankaHesabi.getBakiye()` | `double`; bakiyeyi döndürür | Parametre yok, `double`; mevcut bakiyeyi döndürür | Evet |

Bulunan hata: İlk T2 çalıştırmasında model, `Daire` kurucusunun hata mesajını README'ye "Yaricap pozitiv olmali" diye
aktardı ve belge elle düzeltildi. Program sonra yeniden çalıştırıldı; `output/` içindeki son README'de mesaj koddaki
gibi "Yaricap pozitif olmali" olarak geçiyor.
