# BankaHesabi

## 1. Proje Açıklaması
Bu proje, bir banka hesabına ait sahip bilgisini ve bakiyesini tutarak para yatırma, para çekme ve bakiye sorgulama işlemlerini gerçekleştiren `BankaHesabi` sınıfını ve bu sınıfın kullanımını gösteren bir `main` metodunu tanımlar.

## 2. Kullanılan Teknolojiler
- Java
- Bağımlılıklar: Koddan belirlenemedi

## 3. Kurulum
Gerekli koşullar; bilinmeyenleri açıkça belirt.

## 4. Kullanım
```java
BankaHesabi hesap = new BankaHesabi("Deneme", 100);
hesap.paraYatir(50);
System.out.println(hesap.paraCek(30) + " " + hesap.getBakiye());
```

## 5. Dosya Yapısı
- `BankaHesabi.java`: Bir banka hesabına ait sahip bilgisini ve bakiyesini tutarak para yatırma, para çekme ve bakiye sorgulama işlemlerini gerçekleştiren `BankaHesabi` sınıfını ve `main` metodunu barındırır.

## 6. Sınıf ve Metotlar

| Ad | Görev | Parametreler | Dönüş Değeri |
| :--- | :--- | :--- | :--- |
| BankaHesabi.BankaHesabi | BankaHesabi sınıfının kurucu metodu olup sahip ve başlangıç bakiyesi ataması yapar. | String sahip, double bakiye | Koddan belirlenemedi |
| BankaHesabi.paraYatir | Hesaba belirtilen miktarda para yatırır. | double miktar | void |
| BankaHesabi.paraCek | Hesaptan belirtilen miktarda para çekmeye çalışır, bakiye yeterliyse işlemi gerçekleştirir. | double miktar | boolean |
| BankaHesabi.getBakiye | Mevcut bakiyeyi döndürür. | Yok | double |
| BankaHesabi.main | Sınıfın test edilmesi için örnek bir kullanım akışı çalıştırır. | String[] args | void |

## 7. Hata ve Sınır Durumları
- `paraYatir` metoduna 0 veya daha küçük bir miktar (`miktar <= 0`) gönderildiğinde `IllegalArgumentException` fırlatılır ve hata mesajı olarak `"Miktar pozitif olmalı"` verilir.
- `paraCek` metodunda çekilmek istenen miktar 0'dan küçük veya eşitse ya da mevcut bakiyeden büyükse (`miktar <= 0 || miktar > bakiye`), işlem gerçekleştirilmez ve metot `false` döndürür.

## 8. Geliştirme Önerileri
- **Öneri (mevcut kodda yok):** `paraCek` metodunda geçersiz veya yetersiz tutarda para çekilmek istendiğinde `false` döndürmek yerine bir hata fırlatılması sağlanabilir.
- **Öneri (mevcut kodda yok):** Hesap sahibinin adının güncellenebilmesi için setter metotları eklenebilir.
