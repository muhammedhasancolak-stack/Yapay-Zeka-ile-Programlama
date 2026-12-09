namespace AracKiralama
{
    // Otomobil, Arac sınıfından kalıtım alır ve sadece otomobile özgü alanları ekler.
    public class Otomobil : Arac
    {
        private int kapiSayisi;
        private string yakitTuru;   // Benzin / Dizel / Hibrit / Elektrik
        private string vitesTuru;   // Manuel / Otomatik

        // Ortak alanlar base(...) ile Arac constructor'ına gönderilir,
        // otomobile özgü alanlar burada this ile atanır.
        public Otomobil(string marka, string model, string renk, int uretimYili, decimal gunlukUcret,
                        int kapiSayisi, string yakitTuru, string vitesTuru)
            : base(marka, model, renk, uretimYili, gunlukUcret)
        {
            this.kapiSayisi = kapiSayisi;
            this.yakitTuru = yakitTuru;
            this.vitesTuru = vitesTuru;
        }

        public int KapiSayisi => kapiSayisi;
        public string YakitTuru => yakitTuru;
        public string VitesTuru => vitesTuru;

        public override string AracBilgiGetir()
        {
            return base.AracBilgiGetir() + $" | {kapiSayisi} kapı, {yakitTuru}, {vitesTuru}";
        }

        // Kiralama ücreti: günlük ücret x gün (7+ gün %10 indirimi base metotta).
        // Ekstra: yakıt türü Elektrik olan otomobillere ayrıca %5 indirim uygulanır.
        public override decimal KiralamaUcretiHesapla(int gun)
        {
            decimal toplam = base.KiralamaUcretiHesapla(gun);

            if (yakitTuru == "Elektrik")
                toplam = toplam * 0.95m;

            return toplam;
        }
    }
}
