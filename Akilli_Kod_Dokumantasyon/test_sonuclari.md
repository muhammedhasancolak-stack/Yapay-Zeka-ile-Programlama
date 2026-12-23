# Test Sonuçları

"Bekliyor" yazan testler gerçek API anahtarıyla henüz çalıştırılmadı. Bu akışlar yalnızca sahte sunucuyla
(`tests/test_uygulama.py`, 19 test başarılı) denendi; bu, gerçek model çıktısının yerine geçmez.

| Test | Girdi / koşul | Gerçek sonuç | Durum | Kanıt |
|---|---|---|---|---|
| T1 | Menü 1: `ornekler/src/BankaHesabi.java` | | Bekliyor | |
| T2 | Menü 2: `ornekler/src` | | Bekliyor | |
| T3 | Menü 2: `ornekler/uygunsuz` (TXT ve boş `.py`) | İki dosya da atlandı, nedenleri yazıldı | Başarılı | `kanitlar/T3_uygunsuz_dosyalar.txt` |
| T4 | Menü 1: `olmayan/dosya.py` | "Yol bulunamadı" mesajı, menüye dönüldü | Başarılı | `kanitlar/T4_olmayan_yol.txt` |
| T5 | `tests/eksik_readme.md`, `output/README.md` olarak kopyalandı; menü 3 | 70/100; Kurulum, Dosya Yapısı ve tablo eksikleri bildirildi | Başarılı | `kanitlar/T5_eksik_basliklar.txt` |
| T6 | Menü 1, geçersiz Gemini anahtarı | Kimlik doğrulama hatası kaydedildi, var olan README değişmedi (`cmp` ile karşılaştırıldı) | Başarılı | `kanitlar/T6_api_hatasi.txt` |
| T7 | Menü 2: `ornekler/ayni_isim` (iki `islem.py`) | | Bekliyor | |
| T8 | Üç kod öğesinin README ile elle karşılaştırılması | | Bekliyor | |

## T8: Elle doğrulama

"Koddaki davranış" sütunu kaynak koddan yazıldı. Son iki sütun üretilen README okunarak doldurulacak.

| Öğe | Koddaki davranış | README'de yazan | Tutarlı mı? |
|---|---|---|---|
| `BankaHesabi.paraYatir(double miktar)` | `void`; miktar <= 0 ise `IllegalArgumentException`, değilse bakiyeye ekler | | |
| `BankaHesabi.paraCek(double miktar)` | `boolean`; miktar <= 0 veya bakiyeden büyükse `false`, değilse düşer ve `true` | | |
| `BankaHesabi.getBakiye()` | `double`; bakiyeyi döndürür | | |
