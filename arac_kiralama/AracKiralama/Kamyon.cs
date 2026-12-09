using System.Globalization;

namespace AracKiralama
{
    // Ekstra: Arac sınıfından kalıtım alan ikinci alt sınıf.
    public class Kamyon : Arac
    {
        private decimal yukKapasitesi; // ton cinsinden

        public Kamyon(string marka, string model, string renk, int uretimYili, decimal gunlukUcret,
                      decimal yukKapasitesi)
            : base(marka, model, renk, uretimYili, gunlukUcret)
        {
            this.yukKapasitesi = yukKapasitesi;
        }

        public decimal YukKapasitesi => yukKapasitesi;

        public override string AracBilgiGetir()
        {
            CultureInfo tr = new CultureInfo("tr-TR");
            return base.AracBilgiGetir() + $" | Yük kapasitesi: {yukKapasitesi.ToString("N1", tr)} ton";
        }
    }
}
