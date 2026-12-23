# src/temel/hesaplama.py

## Amaç
Bu dosya, verilen sayısal not listesinin ortalamasını hesaplamak ve girilen puana karşılık gelen harf notunu belirlemek için temel matematiksel ve mantıksal fonksiyonlar sağlar.

## Sınıf, Fonksiyon ve Metotlar

| Ad | Görev | Parametreler | Dönüş Değeri |
| :--- | :--- | :--- | :--- |
| ortalama | Verilen not listesinin aritmetik ortalamasını hesaplar. | notlar (list) | Koddan belirlenemedi |
| harf_notu | Verilen puana göre karşılık gelen harf notunu belirler. | puan (int/float) | str |

## Bağımlılıklar
- `statistics`

## Hata Davranışı ve Sınırlamalar
- `ortalama` fonksiyonu, `notlar` listesi boş olduğunda "Not listesi boş olamaz" mesajıyla bir `ValueError` hatası fırlatır.
- `harf_notu` fonksiyonu, `puan` 0 ile 100 arasında (0 ve 100 dahil) değilse "Puan 0-100 arasında olmalı" mesajıyla bir `ValueError` hatası fırlatır.

## Kullanım Örneği
```python
sonuc = ortalama([70, 85, 90])
print(round(sonuc, 2), harf_notu(sonuc))
```
