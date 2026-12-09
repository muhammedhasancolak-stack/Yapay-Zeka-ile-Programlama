using System.Globalization;

namespace AracKiralama
{
    // Tüm araçlarda ortak olan bilgileri tutan ana (base) sınıf.
    public class Arac
    {
        // Ortak alanlar: alt sınıflar bunları tekrar tanımlamaz, kalıtımla kullanır.
        protected string marka;
        protected string model;
        protected string renk;
        protected int uretimYili;
        protected decimal gunlukUcret;

        // Ana sınıf constructor'ı ortak alanları parametre olarak alır.
        public Arac(string marka, string model, string renk, int uretimYili, decimal gunlukUcret)
        {
            // this: sınıfın alanı ile aynı isimli parametreyi ayırt etmek için kullanılır.
            this.marka = marka;
            this.model = model;
            this.renk = renk;
            this.uretimYili = uretimYili;
            this.gunlukUcret = gunlukUcret;
        }

        // Alanlara dışarıdan sadece okuma amaçlı erişim.
        public string Marka => marka;
        public string Model => model;
        public string Renk => renk;
        public int UretimYili => uretimYili;
        public decimal GunlukUcret => gunlukUcret;

        // Araç bilgilerini metin olarak döndürür. Alt sınıflar genişletebilir (override).
        public virtual string AracBilgiGetir()
        {
            CultureInfo tr = new CultureInfo("tr-TR");
            return $"{marka} {model} ({uretimYili}, {renk}) - Günlük: {gunlukUcret.ToString("N2", tr)} TL";
        }

        // Temel kiralama hesabı: günlük ücret x gün.
        // Ekstra: 7 gün ve üzeri kiralamalarda %10 indirim uygulanır.
        public virtual decimal KiralamaUcretiHesapla(int gun)
        {
            if (gun < 1)
                throw new ArgumentException("Gün sayısı en az 1 olmalıdır.");

            decimal toplam = gunlukUcret * gun;

            if (gun >= 7)
                toplam = toplam * 0.90m;

            return toplam;
        }
    }
}
