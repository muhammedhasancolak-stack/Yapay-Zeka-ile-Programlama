# src

## 1. Proje Açıklaması
Bu proje, hesap sahibinin adını ve bakiyesini tutarak para yatırma, para çekme ve bakiye sorgulama işlemlerini gerçekleştirmeyi; geometrik işlemler (daire alanı, çevresi ve nokta arası mesafe hesaplama) yapmayı ve sayısal not listesinin ortalamasını hesaplayıp harf notunu belirlemeyi amaçlar.

## 2. Kullanılan Teknolojiler
- Java
- C++
- Python
- `<cmath>`
- `<iostream>`
- `<stdexcept>`
- `statistics`

## 3. Kurulum
Koddan belirlenemedi

## 4. Kullanım
```java
BankaHesabi hesap = new BankaHesabi("Deneme", 100);
hesap.paraYatir(50);
System.out.println(hesap.paraCek(30) + " " + hesap.getBakiye());
```

```cpp
Daire daire(2);
double a = daire.alan();
double c = daire.cevre();
double m = mesafe(0, 0, 3, 4);
```

```python
sonuc = ortalama([70, 85, 90])
print(round(sonuc, 2), harf_notu(sonuc))
```

## 5. Dosya Yapısı
- `src/BankaHesabi.java`: Hesap sahibinin adını ve bakiyesini tutarak para yatırma, para çekme ve bakiye sorgulama işlemlerini gerçekleştirir.
- `src/ileri/geometri.cpp`: Geometrik işlemler gerçekleştirmek amacıyla `Daire` sınıfını ve `mesafe` fonksiyonunu tanımlar.
- `src/temel/hesaplama.py`: Verilen sayısal not listesinin ortalamasını hesaplamak ve girilen puana karşılık gelen harf notunu belirlemek için temel matematiksel ve mantıksal fonksiyonlar sağlar.

## 6. Sınıf ve Metotlar
| Ad | Görev | Parametreler | Dönüş Değeri |
| --- | --- | --- | --- |
| BankaHesabi.BankaHesabi | Kurucu metot; hesap sahibini ve başlangıç bakiyesini ayarlar. | String sahip, double bakiye | Koddan belirlenemedi |
| BankaHesabi.paraYatir | Hesaba pozitif miktarda para yatırır. | double miktar | void |
| BankaHesabi.paraCek | Hesaptan belirtilen miktarda para çeker. | double miktar | boolean |
| BankaHesabi.getBakiye | Güncel bakiyeyi döndürür. | Yok | double |
| BankaHesabi.main | Sınıfın test edilmesi için örnek kullanım çalıştırır. | String[] args | void |
| Daire::Daire | Daire sınıfının kurucu metodu (Constructor); yarıçap değerini alır ve doğrular. | double yaricap | Yok (Constructor) |
| Daire::alan | Dairenin alanını hesaplar. | Yok | double |
| Daire::cevre | Dairenin çevresini hesaplar. | Yok | double |
| mesafe | İki nokta arasındaki öklid mesafesini hesaplar. | double x1, double y1, double x2, double y2 | double |
| main | Programın giriş noktası; Daire ve mesafe öğelerini test eder. | Yok | int |
| ortalama | Verilen not listesinin aritmetik ortalamasını hesaplar. | notlar (list) | Koddan belirlenemedi |
| harf_notu | Verilen puana göre karşılık gelen harf notunu belirler. | puan (int/float) | str |

## 7. Hata ve Sınır Durumları
- `BankaHesabi.paraYatir` metoduna 0 veya daha küçük bir miktar (`miktar <= 0`) gönderilirse, "Miktar pozitif olmalı" mesajıyla `IllegalArgumentException` fırlatılır.
- `BankaHesabi.paraCek` metodunda çekilmek istenen miktar 0'dan küçük veya eşitse ya da mevcut bakiyeden büyükse (`miktar <= 0 || miktar > bakiye`), işlem gerçekleştirilmez ve `false` döndürülür.
- `Daire` sınıfının kurucu metoduna (`Daire::Daire`) sıfır veya negatif bir yarıçap değeri (`yaricap <= 0`) geçirildiğinde, metot `std::invalid_argument("Yaricap pozitif olmali")` hatası fırlatır.
- `ortalama` fonksiyonu, `notlar` listesi boş olduğunda "Not listesi boş olamaz" mesajıyla bir `ValueError` hatası fırlatır.
- `harf_notu` fonksiyonu, `puan` 0 ile 100 arasında (0 ve 100 dahil) değilse "Puan 0-100 arasında olmalı" mesajıyla bir `ValueError` hatası fırlatır.

## 8. Geliştirme Önerileri
- **Öneri (mevcut kodda yok):** `BankaHesabi` sınıfına hesap geçmişini (yapılan işlem loglarını) tutan bir liste eklenebilir.
- **Öneri (mevcut kodda yok):** `geometri.cpp` dosyasına daire ve mesafe hesaplamalarının yanı sıra üçgen ve kare gibi diğer geometrik şekilleri hesaplayan sınıflar eklenebilir.
