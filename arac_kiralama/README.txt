ARAÇ KİRALAMA YÖNETİM SİSTEMİ - C# WinForms
Muhammet Hasan Ali ÇOLAK - 363425016

Kullanılan SQL Server : SQL Server 2022 Express  (sunucu adı: .\SQLEXPRESS)
Veritabanı adı        : AracKiralamaDB
Kimlik doğrulama      : Windows Authentication (Trusted_Connection)

Bağlantı cümlesi (Form1.cs içindeki baglantiCumlesi alanı):
Server=.\SQLEXPRESS;Database=AracKiralamaDB;Trusted_Connection=True;TrustServerCertificate=True;

Çalıştırmak için:
1. AracKiralamaDB.sql dosyasını SQL Server Management Studio'da açıp çalıştırın
   (veya: sqlcmd -S .\SQLEXPRESS -E -i AracKiralamaDB.sql).
2. AracKiralama.sln dosyasını Visual Studio ile açın.
3. Sunucu adınız farklıysa Form1.cs içindeki baglantiCumlesi'ni düzenleyin.
4. F5 ile çalıştırın (.NET 8, NuGet paketi: Microsoft.Data.SqlClient).
