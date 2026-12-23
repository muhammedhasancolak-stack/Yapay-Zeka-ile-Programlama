# src/BankaHesabi.java

## Amaç
BankaHesabi sınıfı, bir hesap sahibinin adını ve bakiyesini tutarak para yatırma, para çekme ve bakiye sorgulama işlemlerini gerçekleştirmeyi amaçlar.

## Sınıf, Fonksiyon ve Metotlar
| Ad | Görev | Parametreler | Dönüş Değeri |
| --- | --- | --- | --- |
| BankaHesabi.BankaHesabi | Kurucu metot; hesap sahibini ve başlangıç bakiyesini ayarlar. | String sahip, double bakiye | Koddan belirlenemedi |
| BankaHesabi.paraYatir | Hesaba pozitif miktarda para yatırır. | double miktar | void |
| BankaHesabi.paraCek | Hesaptan belirtilen miktarda para çeker. | double miktar | boolean |
| BankaHesabi.getBakiye | Güncel bakiyeyi döndürür. | Yok | double |
| BankaHesabi.main | Sınıfın test edilmesi için örnek kullanım çalıştırır. | String[] args | void |

## Bağımlılıklar
Koddan belirlenemedi

## Hata Davranışı ve Sınırlamalar
- `paraYatir` metoduna 0 veya daha küçük bir miktar (`miktar <= 0`) gönderilirse, "Miktar pozitif olmalı" mesajıyla `IllegalArgumentException` fırlatılır.
- `paraCek` metodunda çekilmek istenen miktar 0'dan küçük veya eşitse ya da mevcut bakiyeden büyükse (`miktar <= 0 || miktar > bakiye`), işlem gerçekleştirilmez ve `false` döndürülür.

## Kullanım Örneği
```java
BankaHesabi hesap = new BankaHesabi("Deneme", 100);
hesap.paraYatir(50);
System.out.println(hesap.paraCek(30) + " " + hesap.getBakiye());
```
