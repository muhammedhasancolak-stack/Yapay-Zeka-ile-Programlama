# src/ileri/geometri.cpp

## Amaç
Bu kaynak dosya, geometrik işlemler gerçekleştirmek amacıyla `Daire` sınıfını ve `mesafe` fonksiyonunu tanımlar. Ayrıca `main` fonksiyonu içerisinde bu yapıların kullanımına dair bir örnek sunar.

## Sınıf, Fonksiyon ve Metotlar

| Ad | Görev | Parametreler | Dönüş Değeri |
| :--- | :--- | :--- | :--- |
| Daire::Daire | Daire sınıfının kurucu metodu (Constructor); yarıçap değerini alır ve doğrular. | double yaricap | Yok (Constructor) |
| Daire::alan | Dairenin alanını hesaplar. | Yok | double |
| Daire::cevre | Dairenin çevresini hesaplar. | Yok | double |
| mesafe | İki nokta arasındaki öklid mesafesini hesaplar. | double x1, double y1, double x2, double y2 | double |
| main | Programın giriş noktası; Daire ve mesafe öğelerini test eder. | Yok | int |

## Bağımlılıklar
- `<cmath>`
- `<iostream>`
- `<stdexcept>`

## Hata Davranışı ve Sınırlamalar
`Daire` sınıfının kurucu metoduna (`Daire::Daire`) sıfır veya negatif bir yarıçap değeri (`yaricap <= 0`) geçirildiğinde, metot `std::invalid_argument("Yaricap pozitif olmali")` hatası fırlatır.

## Kullanım Örneği
```cpp
Daire daire(2);
double a = daire.alan();
double c = daire.cevre();
double m = mesafe(0, 0, 3, 4);
```
