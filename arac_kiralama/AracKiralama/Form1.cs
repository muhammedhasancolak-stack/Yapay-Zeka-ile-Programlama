using System.Data;
using System.Globalization;
using Microsoft.Data.SqlClient;

namespace AracKiralama
{
    public partial class Form1 : Form
    {
        // Sunucu adını kendi SQL Server kurulumunuza göre düzenleyiniz.
        private readonly string baglantiCumlesi =
            @"Server=.\SQLEXPRESS;Database=AracKiralamaDB;Trusted_Connection=True;TrustServerCertificate=True;";

        private readonly CultureInfo tr = new CultureInfo("tr-TR");

        // DataGridView'den seçilen araca ait bilgiler
        private int secilenAracId = 0;
        private string secilenAracDurum = "";
        private Arac secilenArac = null;   // Otomobil veya Kamyon nesnesi tutulur

        public Form1()
        {
            InitializeComponent();
        }

        // ---------------------------------------------------------------
        // 8.1 Uygulama açıldığında
        // ---------------------------------------------------------------
        private void Form1_Load(object sender, EventArgs e)
        {
            cmbAracTipi.Items.AddRange(new object[] { "Otomobil", "Kamyon" });
            cmbYakitTuru.Items.AddRange(new object[] { "Benzin", "Dizel", "Hibrit", "Elektrik" });
            cmbVitesTuru.Items.AddRange(new object[] { "Manuel", "Otomatik" });

            AlanlariTemizle();
            KiralamaAlanlariniTemizle();
            ListeleriYenile();
        }

        // ---------------------------------------------------------------
        // Listeleme metotları
        // ---------------------------------------------------------------
        private void AraclariListele()
        {
            string sorgu = @"SELECT AracId, AracTipi AS [Tip], Marka, Model, Renk,
                                    UretimYili AS [Yıl], GunlukUcret AS [Günlük Ücret],
                                    KapiSayisi AS [Kapı], YakitTuru AS [Yakıt], VitesTuru AS [Vites],
                                    YukKapasitesi AS [Yük (ton)], Durum
                             FROM Araclar
                             WHERE 1 = 1";

            try
            {
                using (SqlConnection baglanti = new SqlConnection(baglantiCumlesi))
                using (SqlCommand komut = new SqlCommand())
                {
                    komut.Connection = baglanti;

                    // Ekstra: marka / model arama
                    string aranan = txtAra.Text.Trim();
                    if (aranan != "")
                    {
                        sorgu += " AND (Marka LIKE @Ara OR Model LIKE @Ara)";
                        komut.Parameters.AddWithValue("@Ara", "%" + aranan + "%");
                    }

                    // Ekstra: sadece müsait araçlar filtresi
                    if (chkSadeceMusait.Checked)
                    {
                        sorgu += " AND Durum = @Durum";
                        komut.Parameters.AddWithValue("@Durum", "Müsait");
                    }

                    komut.CommandText = sorgu + " ORDER BY AracId";

                    SqlDataAdapter adaptor = new SqlDataAdapter(komut);
                    DataTable tablo = new DataTable();
                    adaptor.Fill(tablo);
                    dgvAraclar.DataSource = tablo;
                }

                dgvAraclar.Columns["Günlük Ücret"].DefaultCellStyle.Format = "N2";
            }
            catch (SqlException ex)
            {
                HataGoster("Araçlar listelenirken veritabanı hatası oluştu.", ex);
            }
        }

        // Ekstra: kiralama geçmişi JOIN sorgusu ile (Marka + Model + Müşteri + Toplam Ücret)
        private void KiralamalariListele()
        {
            string sorgu = @"SELECT k.KiralamaId AS [No],
                                    a.Marka + ' ' + a.Model AS [Araç],
                                    k.MusteriAdSoyad AS [Müşteri],
                                    k.Telefon,
                                    k.BaslangicTarihi AS [Başlangıç],
                                    k.GunSayisi AS [Gün],
                                    k.ToplamUcret AS [Toplam Ücret],
                                    k.TeslimDurumu AS [Teslim Durumu]
                             FROM Kiralamalar k
                             INNER JOIN Araclar a ON a.AracId = k.AracId
                             ORDER BY k.KiralamaId DESC";

            try
            {
                using (SqlConnection baglanti = new SqlConnection(baglantiCumlesi))
                {
                    SqlDataAdapter adaptor = new SqlDataAdapter(sorgu, baglanti);
                    DataTable tablo = new DataTable();
                    adaptor.Fill(tablo);
                    dgvKiralamalar.DataSource = tablo;
                }

                dgvKiralamalar.Columns["Toplam Ücret"].DefaultCellStyle.Format = "N2";
                dgvKiralamalar.Columns["Başlangıç"].DefaultCellStyle.Format = "dd.MM.yyyy";
            }
            catch (SqlException ex)
            {
                HataGoster("Kiralamalar listelenirken veritabanı hatası oluştu.", ex);
            }
        }

        // Ekstra: bugün başlayan kiralamaların toplam geliri
        private void GunlukGelirGoster()
        {
            string sorgu = @"SELECT ISNULL(SUM(ToplamUcret), 0) FROM Kiralamalar
                             WHERE BaslangicTarihi = CAST(GETDATE() AS date)";
            try
            {
                using (SqlConnection baglanti = new SqlConnection(baglantiCumlesi))
                using (SqlCommand komut = new SqlCommand(sorgu, baglanti))
                {
                    baglanti.Open();
                    decimal gelir = Convert.ToDecimal(komut.ExecuteScalar());
                    lblGunlukGelir.Text = gelir.ToString("N2", tr) + " TL";
                }
            }
            catch (SqlException ex)
            {
                HataGoster("Günlük gelir hesaplanırken veritabanı hatası oluştu.", ex);
            }
        }

        private void ListeleriYenile()
        {
            AraclariListele();
            KiralamalariListele();
            GunlukGelirGoster();
        }

        // ---------------------------------------------------------------
        // Temizleme metotları
        // ---------------------------------------------------------------
        private void AlanlariTemizle()
        {
            cmbAracTipi.SelectedIndex = 0;
            txtMarka.Clear();
            txtModel.Clear();
            txtRenk.Clear();
            txtUretimYili.Clear();
            txtGunlukUcret.Clear();
            nudKapiSayisi.Value = 4;
            cmbYakitTuru.SelectedIndex = 0;
            cmbVitesTuru.SelectedIndex = 0;
            nudYukKapasitesi.Value = 10;
            txtMarka.Focus();
        }

        private void KiralamaAlanlariniTemizle()
        {
            secilenAracId = 0;
            secilenAracDurum = "";
            secilenArac = null;
            txtSecilenAracId.Clear();
            lblSecilenAracBilgi.Text = "Listeden bir araç seçiniz.";
            lblSecilenAracBilgi.ForeColor = Color.DimGray;
            txtMusteri.Clear();
            txtTelefon.Clear();
            dtpBaslangic.Value = DateTime.Today;
            nudGunSayisi.Value = 1;
            lblToplamUcret.Text = "0,00 TL";
        }

        // Araç tipi Kamyon seçilince otomobile özgü alanlar kapanır, yük kapasitesi açılır.
        private void cmbAracTipi_SelectedIndexChanged(object sender, EventArgs e)
        {
            bool otomobilMi = cmbAracTipi.Text == "Otomobil";
            nudKapiSayisi.Enabled = otomobilMi;
            cmbYakitTuru.Enabled = otomobilMi;
            cmbVitesTuru.Enabled = otomobilMi;
            nudYukKapasitesi.Enabled = !otomobilMi;
        }

        // ---------------------------------------------------------------
        // 8.2 Araç ekleme
        // ---------------------------------------------------------------
        private void btnAracEkle_Click(object sender, EventArgs e)
        {
            // --- Giriş kontrolleri ---
            if (string.IsNullOrWhiteSpace(txtMarka.Text) || string.IsNullOrWhiteSpace(txtModel.Text))
            {
                Uyari("Marka ve model alanları boş bırakılamaz.");
                return;
            }

            if (!int.TryParse(txtUretimYili.Text.Trim(), out int uretimYili)
                || uretimYili < 1950 || uretimYili > DateTime.Now.Year + 1)
            {
                Uyari($"Üretim yılı 1950 ile {DateTime.Now.Year + 1} arasında bir sayı olmalıdır.");
                txtUretimYili.Focus();
                return;
            }

            string ucretMetni = txtGunlukUcret.Text.Trim().Replace("TL", "").Trim();
            if (!decimal.TryParse(ucretMetni, NumberStyles.Number, tr, out decimal gunlukUcret))
            {
                Uyari("Günlük ücret geçerli bir sayı olmalıdır. (Örn: 1250 veya 1250,50)");
                txtGunlukUcret.Focus();
                return;
            }

            if (gunlukUcret <= 0)
            {
                Uyari("Günlük ücret 0 veya negatif olamaz.");
                txtGunlukUcret.Focus();
                return;
            }

            // --- Formdaki değerlerle nesne oluşturulur ---
            string marka = txtMarka.Text.Trim();
            string model = txtModel.Text.Trim();
            string renk = txtRenk.Text.Trim();

            Arac yeniArac;
            if (cmbAracTipi.Text == "Otomobil")
            {
                yeniArac = new Otomobil(marka, model, renk, uretimYili, gunlukUcret,
                                        (int)nudKapiSayisi.Value, cmbYakitTuru.Text, cmbVitesTuru.Text);
            }
            else
            {
                yeniArac = new Kamyon(marka, model, renk, uretimYili, gunlukUcret, nudYukKapasitesi.Value);
            }

            // --- Nesnenin özellikleri veritabanına kaydedilir ---
            if (AracKaydet(yeniArac))
            {
                MessageBox.Show("Araç başarıyla eklendi:\n\n" + yeniArac.AracBilgiGetir(),
                                "Bilgi", MessageBoxButtons.OK, MessageBoxIcon.Information);
                AlanlariTemizle();
                AraclariListele();
            }
        }

        // Nesnenin özelliklerini parametreli INSERT ile Araclar tablosuna yazar.
        private bool AracKaydet(Arac arac)
        {
            string sorgu = @"INSERT INTO Araclar
                                (AracTipi, Marka, Model, Renk, UretimYili, GunlukUcret,
                                 KapiSayisi, YakitTuru, VitesTuru, YukKapasitesi, Durum)
                             VALUES
                                (@AracTipi, @Marka, @Model, @Renk, @UretimYili, @GunlukUcret,
                                 @KapiSayisi, @YakitTuru, @VitesTuru, @YukKapasitesi, @Durum)";
            try
            {
                using (SqlConnection baglanti = new SqlConnection(baglantiCumlesi))
                using (SqlCommand komut = new SqlCommand(sorgu, baglanti))
                {
                    komut.Parameters.AddWithValue("@Marka", arac.Marka);
                    komut.Parameters.AddWithValue("@Model", arac.Model);
                    komut.Parameters.AddWithValue("@Renk", arac.Renk);
                    komut.Parameters.AddWithValue("@UretimYili", arac.UretimYili);
                    komut.Parameters.AddWithValue("@GunlukUcret", arac.GunlukUcret);
                    komut.Parameters.AddWithValue("@Durum", "Müsait");   // yeni araç varsayılan olarak müsait

                    if (arac is Otomobil otomobil)
                    {
                        komut.Parameters.AddWithValue("@AracTipi", "Otomobil");
                        komut.Parameters.AddWithValue("@KapiSayisi", otomobil.KapiSayisi);
                        komut.Parameters.AddWithValue("@YakitTuru", otomobil.YakitTuru);
                        komut.Parameters.AddWithValue("@VitesTuru", otomobil.VitesTuru);
                        komut.Parameters.AddWithValue("@YukKapasitesi", DBNull.Value);
                    }
                    else if (arac is Kamyon kamyon)
                    {
                        komut.Parameters.AddWithValue("@AracTipi", "Kamyon");
                        komut.Parameters.AddWithValue("@KapiSayisi", DBNull.Value);
                        komut.Parameters.AddWithValue("@YakitTuru", DBNull.Value);
                        komut.Parameters.AddWithValue("@VitesTuru", DBNull.Value);
                        komut.Parameters.AddWithValue("@YukKapasitesi", kamyon.YukKapasitesi);
                    }

                    baglanti.Open();
                    komut.ExecuteNonQuery();
                }
                return true;
            }
            catch (SqlException ex)
            {
                HataGoster("Araç kaydedilirken veritabanı hatası oluştu.", ex);
                return false;
            }
        }

        // ---------------------------------------------------------------
        // 8.3 Araç seçme
        // ---------------------------------------------------------------
        private void dgvAraclar_CellClick(object sender, DataGridViewCellEventArgs e)
        {
            if (e.RowIndex < 0) return;   // başlık satırına tıklandıysa

            secilenAracId = Convert.ToInt32(dgvAraclar.Rows[e.RowIndex].Cells["AracId"].Value);
            SecilenAracBilgileriniGetir();
        }

        // Seçilen AracId üzerinden aracı veritabanından okuyup uygun nesneyi oluşturur.
        private void SecilenAracBilgileriniGetir()
        {
            string sorgu = "SELECT * FROM Araclar WHERE AracId = @AracId";
            try
            {
                using (SqlConnection baglanti = new SqlConnection(baglantiCumlesi))
                using (SqlCommand komut = new SqlCommand(sorgu, baglanti))
                {
                    komut.Parameters.AddWithValue("@AracId", secilenAracId);
                    baglanti.Open();

                    using (SqlDataReader okuyucu = komut.ExecuteReader())
                    {
                        if (!okuyucu.Read())
                        {
                            Uyari("Seçilen araç bulunamadı.");
                            KiralamaAlanlariniTemizle();
                            return;
                        }

                        string marka = okuyucu["Marka"].ToString();
                        string model = okuyucu["Model"].ToString();
                        string renk = okuyucu["Renk"].ToString();
                        int uretimYili = Convert.ToInt32(okuyucu["UretimYili"]);
                        decimal gunlukUcret = Convert.ToDecimal(okuyucu["GunlukUcret"]);

                        if (okuyucu["AracTipi"].ToString() == "Kamyon")
                        {
                            decimal yuk = okuyucu["YukKapasitesi"] == DBNull.Value ? 0 : Convert.ToDecimal(okuyucu["YukKapasitesi"]);
                            secilenArac = new Kamyon(marka, model, renk, uretimYili, gunlukUcret, yuk);
                        }
                        else
                        {
                            int kapi = okuyucu["KapiSayisi"] == DBNull.Value ? 0 : Convert.ToInt32(okuyucu["KapiSayisi"]);
                            secilenArac = new Otomobil(marka, model, renk, uretimYili, gunlukUcret, kapi,
                                                       okuyucu["YakitTuru"].ToString(), okuyucu["VitesTuru"].ToString());
                        }

                        secilenAracDurum = okuyucu["Durum"].ToString();
                    }
                }

                txtSecilenAracId.Text = secilenAracId.ToString();
                lblSecilenAracBilgi.Text = secilenArac.AracBilgiGetir() + "\nDurum: " + secilenAracDurum;
                lblSecilenAracBilgi.ForeColor = secilenAracDurum == "Kirada" ? Color.Firebrick : Color.DarkGreen;
                lblToplamUcret.Text = "0,00 TL";
            }
            catch (SqlException ex)
            {
                HataGoster("Araç bilgileri okunurken veritabanı hatası oluştu.", ex);
            }
        }

        // ---------------------------------------------------------------
        // 8.4 Ücret hesaplama (hesap sınıftaki metotla yapılır)
        // ---------------------------------------------------------------
        private void btnHesapla_Click(object sender, EventArgs e)
        {
            if (secilenArac == null)
            {
                Uyari("Önce listeden bir araç seçiniz.");
                return;
            }

            int gun = (int)nudGunSayisi.Value;
            if (gun < 1)
            {
                Uyari("Gün sayısı en az 1 olmalıdır.");
                lblToplamUcret.Text = "0,00 TL";
                return;
            }

            decimal toplam = secilenArac.KiralamaUcretiHesapla(gun);
            lblToplamUcret.Text = toplam.ToString("N2", tr) + " TL";
        }

        // ---------------------------------------------------------------
        // 8.5 Kiralama işlemi
        // ---------------------------------------------------------------
        private void btnKirala_Click(object sender, EventArgs e)
        {
            if (secilenArac == null || secilenAracId == 0)
            {
                Uyari("Kiralama için önce listeden bir araç seçiniz.");
                return;
            }

            if (secilenAracDurum != "Müsait")
            {
                Uyari("Bu araç şu anda kirada. Kirada olan bir araç tekrar kiralanamaz.");
                return;
            }

            if (string.IsNullOrWhiteSpace(txtMusteri.Text))
            {
                Uyari("Müşteri ad soyad alanı boş bırakılamaz.");
                txtMusteri.Focus();
                return;
            }

            int gun = (int)nudGunSayisi.Value;
            if (gun < 1)
            {
                Uyari("Gün sayısı en az 1 olmalıdır.");
                return;
            }

            // Toplam ücret Otomobil/Kamyon nesnesindeki metotla hesaplanır.
            decimal toplamUcret = secilenArac.KiralamaUcretiHesapla(gun);
            lblToplamUcret.Text = toplamUcret.ToString("N2", tr) + " TL";

            string insertSorgu = @"INSERT INTO Kiralamalar
                                      (AracId, MusteriAdSoyad, Telefon, BaslangicTarihi, GunSayisi, ToplamUcret, TeslimDurumu)
                                   VALUES
                                      (@AracId, @Musteri, @Telefon, @Baslangic, @Gun, @Toplam, @TeslimDurumu)";

            try
            {
                using (SqlConnection baglanti = new SqlConnection(baglantiCumlesi))
                {
                    baglanti.Open();
                    // INSERT ve UPDATE aynı transaction içinde: biri başarısız olursa ikisi de geri alınır.
                    using (SqlTransaction islem = baglanti.BeginTransaction())
                    {
                        try
                        {
                            using (SqlCommand komut = new SqlCommand(insertSorgu, baglanti, islem))
                            {
                                komut.Parameters.AddWithValue("@AracId", secilenAracId);
                                komut.Parameters.AddWithValue("@Musteri", txtMusteri.Text.Trim());
                                komut.Parameters.AddWithValue("@Telefon", txtTelefon.Text.Trim());
                                komut.Parameters.AddWithValue("@Baslangic", dtpBaslangic.Value.Date);
                                komut.Parameters.AddWithValue("@Gun", gun);
                                komut.Parameters.AddWithValue("@Toplam", toplamUcret);
                                komut.Parameters.AddWithValue("@TeslimDurumu", "Kirada");
                                komut.ExecuteNonQuery();
                            }

                            AracDurumGuncelle(secilenAracId, "Kirada", baglanti, islem);
                            islem.Commit();
                        }
                        catch
                        {
                            islem.Rollback();
                            throw;
                        }
                    }
                }

                MessageBox.Show($"Kiralama kaydedildi.\n\n{secilenArac.AracBilgiGetir()}\n" +
                                $"Müşteri: {txtMusteri.Text.Trim()}\nGün: {gun}\n" +
                                $"Toplam: {toplamUcret.ToString("N2", tr)} TL",
                                "Bilgi", MessageBoxButtons.OK, MessageBoxIcon.Information);

                KiralamaAlanlariniTemizle();
                ListeleriYenile();
            }
            catch (SqlException ex)
            {
                HataGoster("Kiralama kaydedilirken veritabanı hatası oluştu.", ex);
            }
        }

        // ---------------------------------------------------------------
        // 8.6 Teslim alma işlemi
        // ---------------------------------------------------------------
        private void btnTeslimAl_Click(object sender, EventArgs e)
        {
            if (secilenAracId == 0)
            {
                Uyari("Teslim almak için listeden kirada olan bir araç seçiniz.");
                return;
            }

            if (secilenAracDurum != "Kirada")
            {
                Uyari("Seçilen araç zaten müsait, teslim alınacak bir kiralama yok.");
                return;
            }

            string updateSorgu = @"UPDATE Kiralamalar SET TeslimDurumu = @YeniDurum
                                   WHERE AracId = @AracId AND TeslimDurumu = @EskiDurum";
            try
            {
                using (SqlConnection baglanti = new SqlConnection(baglantiCumlesi))
                {
                    baglanti.Open();
                    using (SqlTransaction islem = baglanti.BeginTransaction())
                    {
                        try
                        {
                            using (SqlCommand komut = new SqlCommand(updateSorgu, baglanti, islem))
                            {
                                komut.Parameters.AddWithValue("@YeniDurum", "Teslim Edildi");
                                komut.Parameters.AddWithValue("@AracId", secilenAracId);
                                komut.Parameters.AddWithValue("@EskiDurum", "Kirada");
                                komut.ExecuteNonQuery();
                            }

                            AracDurumGuncelle(secilenAracId, "Müsait", baglanti, islem);
                            islem.Commit();
                        }
                        catch
                        {
                            islem.Rollback();
                            throw;
                        }
                    }
                }

                MessageBox.Show("Araç teslim alındı. Durumu tekrar 'Müsait' yapıldı.",
                                "Bilgi", MessageBoxButtons.OK, MessageBoxIcon.Information);

                KiralamaAlanlariniTemizle();
                ListeleriYenile();
            }
            catch (SqlException ex)
            {
                HataGoster("Teslim alma işlemi sırasında veritabanı hatası oluştu.", ex);
            }
        }

        // Aracın Durum alanını (Müsait / Kirada) günceller.
        // Kiralama ve teslimde aynı transaction içinde çalışması için bağlantı ve işlem dışarıdan verilir.
        private void AracDurumGuncelle(int id, string durum, SqlConnection baglanti, SqlTransaction islem)
        {
            string sorgu = "UPDATE Araclar SET Durum = @Durum WHERE AracId = @AracId";
            using (SqlCommand komut = new SqlCommand(sorgu, baglanti, islem))
            {
                komut.Parameters.AddWithValue("@Durum", durum);
                komut.Parameters.AddWithValue("@AracId", id);
                komut.ExecuteNonQuery();
            }
        }

        // ---------------------------------------------------------------
        // Ekstra: Silme (kiralama geçmişi olan araç silinemez)
        // ---------------------------------------------------------------
        private void btnAracSil_Click(object sender, EventArgs e)
        {
            if (secilenAracId == 0)
            {
                Uyari("Silmek için listeden bir araç seçiniz.");
                return;
            }

            try
            {
                using (SqlConnection baglanti = new SqlConnection(baglantiCumlesi))
                {
                    baglanti.Open();

                    using (SqlCommand kontrol = new SqlCommand(
                        "SELECT COUNT(*) FROM Kiralamalar WHERE AracId = @AracId", baglanti))
                    {
                        kontrol.Parameters.AddWithValue("@AracId", secilenAracId);
                        int kiralamaSayisi = Convert.ToInt32(kontrol.ExecuteScalar());

                        if (kiralamaSayisi > 0)
                        {
                            Uyari($"Bu aracın {kiralamaSayisi} adet kiralama geçmişi var, silinemez.");
                            return;
                        }
                    }

                    DialogResult cevap = MessageBox.Show(
                        $"{secilenArac.AracBilgiGetir()}\n\nBu aracı silmek istediğinize emin misiniz?",
                        "Silme Onayı", MessageBoxButtons.YesNo, MessageBoxIcon.Question);
                    if (cevap != DialogResult.Yes) return;

                    using (SqlCommand sil = new SqlCommand("DELETE FROM Araclar WHERE AracId = @AracId", baglanti))
                    {
                        sil.Parameters.AddWithValue("@AracId", secilenAracId);
                        sil.ExecuteNonQuery();
                    }
                }

                MessageBox.Show("Araç silindi.", "Bilgi", MessageBoxButtons.OK, MessageBoxIcon.Information);
                KiralamaAlanlariniTemizle();
                AraclariListele();
            }
            catch (SqlException ex)
            {
                HataGoster("Araç silinirken veritabanı hatası oluştu.", ex);
            }
        }

        // ---------------------------------------------------------------
        // Ekstra: Arama ve Müsait filtresi
        // ---------------------------------------------------------------
        private void btnAra_Click(object sender, EventArgs e)
        {
            AraclariListele();
        }

        private void btnTumunuGoster_Click(object sender, EventArgs e)
        {
            txtAra.Clear();
            chkSadeceMusait.Checked = false;   // CheckedChanged zaten listeyi yeniler
            AraclariListele();
        }

        private void chkSadeceMusait_CheckedChanged(object sender, EventArgs e)
        {
            AraclariListele();
        }

        // ---------------------------------------------------------------
        // Yardımcı mesaj metotları
        // ---------------------------------------------------------------
        private void Uyari(string mesaj)
        {
            MessageBox.Show(mesaj, "Uyarı", MessageBoxButtons.OK, MessageBoxIcon.Warning);
        }

        private void HataGoster(string mesaj, Exception ex)
        {
            MessageBox.Show(mesaj + "\n\nDetay: " + ex.Message, "Hata",
                            MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
    }
}
