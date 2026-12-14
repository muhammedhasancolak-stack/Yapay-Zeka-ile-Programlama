YAPAY ZEKÂ DESTEKLİ OTOMATİK BİRİM TEST VE HATA ANALİZ SİSTEMİ
==============================================================

Gereksinimler
-------------
- Python 3.10+
- google-genai paketi:   py -m pip install google-genai
- Gemini API anahtarı

Çalıştırma
----------
    py main.py

API anahtarı
------------
Program önce GEMINI_API_KEY ortam değişkenine bakar. Yoksa anahtarı terminalden
gizli olarak sorar (yapıştırılan anahtar ekranda görünmez). Kaynak koda yazılmaz.
Model varsayılan olarak gemini-3.8-flash'tır; GEMINI_MODEL ortam değişkeniyle değiştirilebilir.

Dosyalar
--------
main.py            Ana program
hedef.py           Test edilecek sipariş/indirim kodu (doğru çalışan örnek)
hedef_hatali.py    Aynı kuralların hatalı uygulandığı örnek (başarısız senaryo için)
test_uretilen.py   Yapay zekânın ürettiği testler (program oluşturur)
rapor.txt          Her çalıştırma ayrı bölüm olarak eklenir (program oluşturur)

Menü
----
1 Kaynak kodu göster (önce test edilecek dosya seçilir)
2 Sözdizimi kontrolü (ast.parse)
3 Yapay zekâ ile test üret ve kaydet
4 Üretilen testleri göster
5 Testleri çalıştır (subprocess)
6 Test sonuçlarını analiz et
7 Yapay zekâ ile hata analizi
8 Rapor oluştur / göster
9 Tüm işlemleri sırayla çalıştır
0 Çıkış
