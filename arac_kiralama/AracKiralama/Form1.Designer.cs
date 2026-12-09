namespace AracKiralama
{
    partial class Form1
    {
        /// <summary>
        ///  Required designer variable.
        /// </summary>
        private System.ComponentModel.IContainer components = null;

        /// <summary>
        ///  Clean up any resources being used.
        /// </summary>
        /// <param name="disposing">true if managed resources should be disposed; otherwise, false.</param>
        protected override void Dispose(bool disposing)
        {
            if (disposing && (components != null))
            {
                components.Dispose();
            }
            base.Dispose(disposing);
        }

        #region Windows Form Designer generated code

        /// <summary>
        ///  Required method for Designer support - do not modify
        ///  the contents of this method with the code editor.
        /// </summary>
        private void InitializeComponent()
        {
            grpArac = new GroupBox();
            lblAracTipi = new Label();
            cmbAracTipi = new ComboBox();
            lblMarka = new Label();
            txtMarka = new TextBox();
            lblModel = new Label();
            txtModel = new TextBox();
            lblRenk = new Label();
            txtRenk = new TextBox();
            lblUretimYili = new Label();
            txtUretimYili = new TextBox();
            lblGunlukUcret = new Label();
            txtGunlukUcret = new TextBox();
            lblKapiSayisi = new Label();
            nudKapiSayisi = new NumericUpDown();
            lblYakitTuru = new Label();
            cmbYakitTuru = new ComboBox();
            lblVitesTuru = new Label();
            cmbVitesTuru = new ComboBox();
            lblYukKapasitesi = new Label();
            nudYukKapasitesi = new NumericUpDown();
            btnAracEkle = new Button();
            btnAracSil = new Button();
            grpKiralama = new GroupBox();
            lblSecilenArac = new Label();
            txtSecilenAracId = new TextBox();
            lblSecilenAracBilgi = new Label();
            lblMusteri = new Label();
            txtMusteri = new TextBox();
            lblTelefon = new Label();
            txtTelefon = new TextBox();
            lblBaslangic = new Label();
            dtpBaslangic = new DateTimePicker();
            lblGunSayisi = new Label();
            nudGunSayisi = new NumericUpDown();
            lblToplamBaslik = new Label();
            lblToplamUcret = new Label();
            btnHesapla = new Button();
            btnKirala = new Button();
            btnTeslimAl = new Button();
            grpArama = new GroupBox();
            lblAra = new Label();
            txtAra = new TextBox();
            btnAra = new Button();
            btnTumunuGoster = new Button();
            chkSadeceMusait = new CheckBox();
            lblGunlukGelirBaslik = new Label();
            lblGunlukGelir = new Label();
            tabListeler = new TabControl();
            tabAraclar = new TabPage();
            dgvAraclar = new DataGridView();
            tabKiralamalar = new TabPage();
            dgvKiralamalar = new DataGridView();
            grpArac.SuspendLayout();
            ((System.ComponentModel.ISupportInitialize)nudKapiSayisi).BeginInit();
            ((System.ComponentModel.ISupportInitialize)nudYukKapasitesi).BeginInit();
            grpKiralama.SuspendLayout();
            ((System.ComponentModel.ISupportInitialize)nudGunSayisi).BeginInit();
            grpArama.SuspendLayout();
            tabListeler.SuspendLayout();
            tabAraclar.SuspendLayout();
            ((System.ComponentModel.ISupportInitialize)dgvAraclar).BeginInit();
            tabKiralamalar.SuspendLayout();
            ((System.ComponentModel.ISupportInitialize)dgvKiralamalar).BeginInit();
            SuspendLayout();
            //
            // grpArac
            //
            grpArac.Controls.Add(lblAracTipi);
            grpArac.Controls.Add(cmbAracTipi);
            grpArac.Controls.Add(lblMarka);
            grpArac.Controls.Add(txtMarka);
            grpArac.Controls.Add(lblModel);
            grpArac.Controls.Add(txtModel);
            grpArac.Controls.Add(lblRenk);
            grpArac.Controls.Add(txtRenk);
            grpArac.Controls.Add(lblUretimYili);
            grpArac.Controls.Add(txtUretimYili);
            grpArac.Controls.Add(lblGunlukUcret);
            grpArac.Controls.Add(txtGunlukUcret);
            grpArac.Controls.Add(lblKapiSayisi);
            grpArac.Controls.Add(nudKapiSayisi);
            grpArac.Controls.Add(lblYakitTuru);
            grpArac.Controls.Add(cmbYakitTuru);
            grpArac.Controls.Add(lblVitesTuru);
            grpArac.Controls.Add(cmbVitesTuru);
            grpArac.Controls.Add(lblYukKapasitesi);
            grpArac.Controls.Add(nudYukKapasitesi);
            grpArac.Controls.Add(btnAracEkle);
            grpArac.Controls.Add(btnAracSil);
            grpArac.Location = new Point(12, 12);
            grpArac.Name = "grpArac";
            grpArac.Size = new Size(380, 356);
            grpArac.TabIndex = 0;
            grpArac.TabStop = false;
            grpArac.Text = "ARAÇ BİLGİLERİ";
            //
            // lblAracTipi
            //
            lblAracTipi.AutoSize = true;
            lblAracTipi.Location = new Point(15, 29);
            lblAracTipi.Name = "lblAracTipi";
            lblAracTipi.Text = "Araç Tipi";
            //
            // cmbAracTipi
            //
            cmbAracTipi.DropDownStyle = ComboBoxStyle.DropDownList;
            cmbAracTipi.Location = new Point(130, 26);
            cmbAracTipi.Name = "cmbAracTipi";
            cmbAracTipi.Size = new Size(230, 23);
            cmbAracTipi.TabIndex = 0;
            cmbAracTipi.SelectedIndexChanged += cmbAracTipi_SelectedIndexChanged;
            //
            // lblMarka
            //
            lblMarka.AutoSize = true;
            lblMarka.Location = new Point(15, 58);
            lblMarka.Name = "lblMarka";
            lblMarka.Text = "Marka";
            //
            // txtMarka
            //
            txtMarka.Location = new Point(130, 55);
            txtMarka.Name = "txtMarka";
            txtMarka.Size = new Size(230, 23);
            txtMarka.TabIndex = 1;
            //
            // lblModel
            //
            lblModel.AutoSize = true;
            lblModel.Location = new Point(15, 87);
            lblModel.Name = "lblModel";
            lblModel.Text = "Model";
            //
            // txtModel
            //
            txtModel.Location = new Point(130, 84);
            txtModel.Name = "txtModel";
            txtModel.Size = new Size(230, 23);
            txtModel.TabIndex = 2;
            //
            // lblRenk
            //
            lblRenk.AutoSize = true;
            lblRenk.Location = new Point(15, 116);
            lblRenk.Name = "lblRenk";
            lblRenk.Text = "Renk";
            //
            // txtRenk
            //
            txtRenk.Location = new Point(130, 113);
            txtRenk.Name = "txtRenk";
            txtRenk.Size = new Size(230, 23);
            txtRenk.TabIndex = 3;
            //
            // lblUretimYili
            //
            lblUretimYili.AutoSize = true;
            lblUretimYili.Location = new Point(15, 145);
            lblUretimYili.Name = "lblUretimYili";
            lblUretimYili.Text = "Üretim Yılı";
            //
            // txtUretimYili
            //
            txtUretimYili.Location = new Point(130, 142);
            txtUretimYili.MaxLength = 4;
            txtUretimYili.Name = "txtUretimYili";
            txtUretimYili.Size = new Size(230, 23);
            txtUretimYili.TabIndex = 4;
            //
            // lblGunlukUcret
            //
            lblGunlukUcret.AutoSize = true;
            lblGunlukUcret.Location = new Point(15, 174);
            lblGunlukUcret.Name = "lblGunlukUcret";
            lblGunlukUcret.Text = "Günlük Ücret (TL)";
            //
            // txtGunlukUcret
            //
            txtGunlukUcret.Location = new Point(130, 171);
            txtGunlukUcret.Name = "txtGunlukUcret";
            txtGunlukUcret.Size = new Size(230, 23);
            txtGunlukUcret.TabIndex = 5;
            //
            // lblKapiSayisi
            //
            lblKapiSayisi.AutoSize = true;
            lblKapiSayisi.Location = new Point(15, 203);
            lblKapiSayisi.Name = "lblKapiSayisi";
            lblKapiSayisi.Text = "Kapı Sayısı";
            //
            // nudKapiSayisi
            //
            nudKapiSayisi.Location = new Point(130, 200);
            nudKapiSayisi.Maximum = new decimal(new int[] { 5, 0, 0, 0 });
            nudKapiSayisi.Minimum = new decimal(new int[] { 2, 0, 0, 0 });
            nudKapiSayisi.Name = "nudKapiSayisi";
            nudKapiSayisi.Size = new Size(230, 23);
            nudKapiSayisi.TabIndex = 6;
            nudKapiSayisi.Value = new decimal(new int[] { 4, 0, 0, 0 });
            //
            // lblYakitTuru
            //
            lblYakitTuru.AutoSize = true;
            lblYakitTuru.Location = new Point(15, 232);
            lblYakitTuru.Name = "lblYakitTuru";
            lblYakitTuru.Text = "Yakıt Türü";
            //
            // cmbYakitTuru
            //
            cmbYakitTuru.DropDownStyle = ComboBoxStyle.DropDownList;
            cmbYakitTuru.Location = new Point(130, 229);
            cmbYakitTuru.Name = "cmbYakitTuru";
            cmbYakitTuru.Size = new Size(230, 23);
            cmbYakitTuru.TabIndex = 7;
            //
            // lblVitesTuru
            //
            lblVitesTuru.AutoSize = true;
            lblVitesTuru.Location = new Point(15, 261);
            lblVitesTuru.Name = "lblVitesTuru";
            lblVitesTuru.Text = "Vites Türü";
            //
            // cmbVitesTuru
            //
            cmbVitesTuru.DropDownStyle = ComboBoxStyle.DropDownList;
            cmbVitesTuru.Location = new Point(130, 258);
            cmbVitesTuru.Name = "cmbVitesTuru";
            cmbVitesTuru.Size = new Size(230, 23);
            cmbVitesTuru.TabIndex = 8;
            //
            // lblYukKapasitesi
            //
            lblYukKapasitesi.AutoSize = true;
            lblYukKapasitesi.Location = new Point(15, 290);
            lblYukKapasitesi.Name = "lblYukKapasitesi";
            lblYukKapasitesi.Text = "Yük Kap. (ton)";
            //
            // nudYukKapasitesi
            //
            nudYukKapasitesi.DecimalPlaces = 1;
            nudYukKapasitesi.Enabled = false;
            nudYukKapasitesi.Increment = new decimal(new int[] { 5, 0, 0, 65536 });
            nudYukKapasitesi.Location = new Point(130, 287);
            nudYukKapasitesi.Maximum = new decimal(new int[] { 60, 0, 0, 0 });
            nudYukKapasitesi.Minimum = new decimal(new int[] { 1, 0, 0, 0 });
            nudYukKapasitesi.Name = "nudYukKapasitesi";
            nudYukKapasitesi.Size = new Size(230, 23);
            nudYukKapasitesi.TabIndex = 9;
            nudYukKapasitesi.Value = new decimal(new int[] { 10, 0, 0, 0 });
            //
            // btnAracEkle
            //
            btnAracEkle.Location = new Point(15, 318);
            btnAracEkle.Name = "btnAracEkle";
            btnAracEkle.Size = new Size(170, 30);
            btnAracEkle.TabIndex = 10;
            btnAracEkle.Text = "ARAÇ EKLE";
            btnAracEkle.UseVisualStyleBackColor = true;
            btnAracEkle.Click += btnAracEkle_Click;
            //
            // btnAracSil
            //
            btnAracSil.Location = new Point(190, 318);
            btnAracSil.Name = "btnAracSil";
            btnAracSil.Size = new Size(170, 30);
            btnAracSil.TabIndex = 11;
            btnAracSil.Text = "SEÇİLİ ARACI SİL";
            btnAracSil.UseVisualStyleBackColor = true;
            btnAracSil.Click += btnAracSil_Click;
            //
            // grpKiralama
            //
            grpKiralama.Controls.Add(lblSecilenArac);
            grpKiralama.Controls.Add(txtSecilenAracId);
            grpKiralama.Controls.Add(lblSecilenAracBilgi);
            grpKiralama.Controls.Add(lblMusteri);
            grpKiralama.Controls.Add(txtMusteri);
            grpKiralama.Controls.Add(lblTelefon);
            grpKiralama.Controls.Add(txtTelefon);
            grpKiralama.Controls.Add(lblBaslangic);
            grpKiralama.Controls.Add(dtpBaslangic);
            grpKiralama.Controls.Add(lblGunSayisi);
            grpKiralama.Controls.Add(nudGunSayisi);
            grpKiralama.Controls.Add(lblToplamBaslik);
            grpKiralama.Controls.Add(lblToplamUcret);
            grpKiralama.Controls.Add(btnHesapla);
            grpKiralama.Controls.Add(btnKirala);
            grpKiralama.Controls.Add(btnTeslimAl);
            grpKiralama.Location = new Point(404, 12);
            grpKiralama.Name = "grpKiralama";
            grpKiralama.Size = new Size(400, 356);
            grpKiralama.TabIndex = 1;
            grpKiralama.TabStop = false;
            grpKiralama.Text = "KİRALAMA";
            //
            // lblSecilenArac
            //
            lblSecilenArac.AutoSize = true;
            lblSecilenArac.Location = new Point(15, 29);
            lblSecilenArac.Name = "lblSecilenArac";
            lblSecilenArac.Text = "Seçilen Araç ID";
            //
            // txtSecilenAracId
            //
            txtSecilenAracId.Location = new Point(130, 26);
            txtSecilenAracId.Name = "txtSecilenAracId";
            txtSecilenAracId.ReadOnly = true;
            txtSecilenAracId.Size = new Size(250, 23);
            txtSecilenAracId.TabStop = false;
            //
            // lblSecilenAracBilgi
            //
            lblSecilenAracBilgi.Font = new Font("Segoe UI", 8.5F);
            lblSecilenAracBilgi.ForeColor = Color.DimGray;
            lblSecilenAracBilgi.Location = new Point(15, 52);
            lblSecilenAracBilgi.Name = "lblSecilenAracBilgi";
            lblSecilenAracBilgi.Size = new Size(365, 48);
            lblSecilenAracBilgi.Text = "Listeden bir araç seçiniz.";
            //
            // lblMusteri
            //
            lblMusteri.AutoSize = true;
            lblMusteri.Location = new Point(15, 105);
            lblMusteri.Name = "lblMusteri";
            lblMusteri.Text = "Müşteri Ad Soyad";
            //
            // txtMusteri
            //
            txtMusteri.Location = new Point(130, 102);
            txtMusteri.Name = "txtMusteri";
            txtMusteri.Size = new Size(250, 23);
            txtMusteri.TabIndex = 0;
            //
            // lblTelefon
            //
            lblTelefon.AutoSize = true;
            lblTelefon.Location = new Point(15, 134);
            lblTelefon.Name = "lblTelefon";
            lblTelefon.Text = "Telefon";
            //
            // txtTelefon
            //
            txtTelefon.Location = new Point(130, 131);
            txtTelefon.MaxLength = 20;
            txtTelefon.Name = "txtTelefon";
            txtTelefon.Size = new Size(250, 23);
            txtTelefon.TabIndex = 1;
            //
            // lblBaslangic
            //
            lblBaslangic.AutoSize = true;
            lblBaslangic.Location = new Point(15, 163);
            lblBaslangic.Name = "lblBaslangic";
            lblBaslangic.Text = "Başlangıç Tarihi";
            //
            // dtpBaslangic
            //
            dtpBaslangic.Format = DateTimePickerFormat.Short;
            dtpBaslangic.Location = new Point(130, 160);
            dtpBaslangic.Name = "dtpBaslangic";
            dtpBaslangic.Size = new Size(250, 23);
            dtpBaslangic.TabIndex = 2;
            //
            // lblGunSayisi
            //
            lblGunSayisi.AutoSize = true;
            lblGunSayisi.Location = new Point(15, 192);
            lblGunSayisi.Name = "lblGunSayisi";
            lblGunSayisi.Text = "Gün Sayısı";
            //
            // nudGunSayisi
            //
            nudGunSayisi.Location = new Point(130, 189);
            nudGunSayisi.Maximum = new decimal(new int[] { 365, 0, 0, 0 });
            nudGunSayisi.Name = "nudGunSayisi";
            nudGunSayisi.Size = new Size(250, 23);
            nudGunSayisi.TabIndex = 3;
            nudGunSayisi.Value = new decimal(new int[] { 1, 0, 0, 0 });
            //
            // lblToplamBaslik
            //
            lblToplamBaslik.AutoSize = true;
            lblToplamBaslik.Location = new Point(15, 232);
            lblToplamBaslik.Name = "lblToplamBaslik";
            lblToplamBaslik.Text = "Toplam Ücret";
            //
            // lblToplamUcret
            //
            lblToplamUcret.AutoSize = true;
            lblToplamUcret.Font = new Font("Segoe UI", 14F, FontStyle.Bold);
            lblToplamUcret.ForeColor = Color.DarkGreen;
            lblToplamUcret.Location = new Point(126, 224);
            lblToplamUcret.Name = "lblToplamUcret";
            lblToplamUcret.Text = "0,00 TL";
            //
            // btnHesapla
            //
            btnHesapla.Location = new Point(15, 268);
            btnHesapla.Name = "btnHesapla";
            btnHesapla.Size = new Size(180, 30);
            btnHesapla.TabIndex = 4;
            btnHesapla.Text = "ÜCRETİ HESAPLA";
            btnHesapla.UseVisualStyleBackColor = true;
            btnHesapla.Click += btnHesapla_Click;
            //
            // btnKirala
            //
            btnKirala.Location = new Point(200, 268);
            btnKirala.Name = "btnKirala";
            btnKirala.Size = new Size(180, 30);
            btnKirala.TabIndex = 5;
            btnKirala.Text = "KİRALA";
            btnKirala.UseVisualStyleBackColor = true;
            btnKirala.Click += btnKirala_Click;
            //
            // btnTeslimAl
            //
            btnTeslimAl.Location = new Point(15, 306);
            btnTeslimAl.Name = "btnTeslimAl";
            btnTeslimAl.Size = new Size(365, 30);
            btnTeslimAl.TabIndex = 6;
            btnTeslimAl.Text = "TESLİM AL";
            btnTeslimAl.UseVisualStyleBackColor = true;
            btnTeslimAl.Click += btnTeslimAl_Click;
            //
            // grpArama
            //
            grpArama.Controls.Add(lblAra);
            grpArama.Controls.Add(txtAra);
            grpArama.Controls.Add(btnAra);
            grpArama.Controls.Add(btnTumunuGoster);
            grpArama.Controls.Add(chkSadeceMusait);
            grpArama.Controls.Add(lblGunlukGelirBaslik);
            grpArama.Controls.Add(lblGunlukGelir);
            grpArama.Location = new Point(816, 12);
            grpArama.Name = "grpArama";
            grpArama.Size = new Size(340, 356);
            grpArama.TabIndex = 2;
            grpArama.TabStop = false;
            grpArama.Text = "ARAMA / FİLTRE / GELİR";
            //
            // lblAra
            //
            lblAra.AutoSize = true;
            lblAra.Location = new Point(15, 29);
            lblAra.Name = "lblAra";
            lblAra.Text = "Marka / Model";
            //
            // txtAra
            //
            txtAra.Location = new Point(110, 26);
            txtAra.Name = "txtAra";
            txtAra.Size = new Size(215, 23);
            txtAra.TabIndex = 0;
            //
            // btnAra
            //
            btnAra.Location = new Point(110, 58);
            btnAra.Name = "btnAra";
            btnAra.Size = new Size(105, 30);
            btnAra.TabIndex = 1;
            btnAra.Text = "ARA";
            btnAra.UseVisualStyleBackColor = true;
            btnAra.Click += btnAra_Click;
            //
            // btnTumunuGoster
            //
            btnTumunuGoster.Location = new Point(220, 58);
            btnTumunuGoster.Name = "btnTumunuGoster";
            btnTumunuGoster.Size = new Size(105, 30);
            btnTumunuGoster.TabIndex = 2;
            btnTumunuGoster.Text = "TÜMÜ";
            btnTumunuGoster.UseVisualStyleBackColor = true;
            btnTumunuGoster.Click += btnTumunuGoster_Click;
            //
            // chkSadeceMusait
            //
            chkSadeceMusait.AutoSize = true;
            chkSadeceMusait.Location = new Point(110, 98);
            chkSadeceMusait.Name = "chkSadeceMusait";
            chkSadeceMusait.TabIndex = 3;
            chkSadeceMusait.Text = "Sadece müsait araçları göster";
            chkSadeceMusait.UseVisualStyleBackColor = true;
            chkSadeceMusait.CheckedChanged += chkSadeceMusait_CheckedChanged;
            //
            // lblGunlukGelirBaslik
            //
            lblGunlukGelirBaslik.AutoSize = true;
            lblGunlukGelirBaslik.Location = new Point(15, 150);
            lblGunlukGelirBaslik.Name = "lblGunlukGelirBaslik";
            lblGunlukGelirBaslik.Text = "Bugünkü toplam kiralama geliri:";
            //
            // lblGunlukGelir
            //
            lblGunlukGelir.AutoSize = true;
            lblGunlukGelir.Font = new Font("Segoe UI", 16F, FontStyle.Bold);
            lblGunlukGelir.ForeColor = Color.SteelBlue;
            lblGunlukGelir.Location = new Point(12, 172);
            lblGunlukGelir.Name = "lblGunlukGelir";
            lblGunlukGelir.Text = "0,00 TL";
            //
            // tabListeler
            //
            tabListeler.Anchor = AnchorStyles.Top | AnchorStyles.Bottom | AnchorStyles.Left | AnchorStyles.Right;
            tabListeler.Controls.Add(tabAraclar);
            tabListeler.Controls.Add(tabKiralamalar);
            tabListeler.Location = new Point(12, 376);
            tabListeler.Name = "tabListeler";
            tabListeler.SelectedIndex = 0;
            tabListeler.Size = new Size(1144, 210);
            tabListeler.TabIndex = 3;
            //
            // tabAraclar
            //
            tabAraclar.Controls.Add(dgvAraclar);
            tabAraclar.Location = new Point(4, 24);
            tabAraclar.Name = "tabAraclar";
            tabAraclar.Padding = new Padding(3);
            tabAraclar.Size = new Size(1136, 182);
            tabAraclar.TabIndex = 0;
            tabAraclar.Text = "Araçlar";
            tabAraclar.UseVisualStyleBackColor = true;
            //
            // dgvAraclar
            //
            dgvAraclar.AllowUserToAddRows = false;
            dgvAraclar.AllowUserToDeleteRows = false;
            dgvAraclar.AutoSizeColumnsMode = DataGridViewAutoSizeColumnsMode.Fill;
            dgvAraclar.Dock = DockStyle.Fill;
            dgvAraclar.MultiSelect = false;
            dgvAraclar.Name = "dgvAraclar";
            dgvAraclar.ReadOnly = true;
            dgvAraclar.RowHeadersVisible = false;
            dgvAraclar.SelectionMode = DataGridViewSelectionMode.FullRowSelect;
            dgvAraclar.TabIndex = 0;
            dgvAraclar.CellClick += dgvAraclar_CellClick;
            //
            // tabKiralamalar
            //
            tabKiralamalar.Controls.Add(dgvKiralamalar);
            tabKiralamalar.Location = new Point(4, 24);
            tabKiralamalar.Name = "tabKiralamalar";
            tabKiralamalar.Padding = new Padding(3);
            tabKiralamalar.Size = new Size(1136, 182);
            tabKiralamalar.TabIndex = 1;
            tabKiralamalar.Text = "Kiralama Geçmişi";
            tabKiralamalar.UseVisualStyleBackColor = true;
            //
            // dgvKiralamalar
            //
            dgvKiralamalar.AllowUserToAddRows = false;
            dgvKiralamalar.AllowUserToDeleteRows = false;
            dgvKiralamalar.AutoSizeColumnsMode = DataGridViewAutoSizeColumnsMode.Fill;
            dgvKiralamalar.Dock = DockStyle.Fill;
            dgvKiralamalar.MultiSelect = false;
            dgvKiralamalar.Name = "dgvKiralamalar";
            dgvKiralamalar.ReadOnly = true;
            dgvKiralamalar.RowHeadersVisible = false;
            dgvKiralamalar.SelectionMode = DataGridViewSelectionMode.FullRowSelect;
            dgvKiralamalar.TabIndex = 0;
            //
            // Form1
            //
            AutoScaleDimensions = new SizeF(7F, 15F);
            AutoScaleMode = AutoScaleMode.Font;
            ClientSize = new Size(1168, 596);
            Controls.Add(grpArac);
            Controls.Add(grpKiralama);
            Controls.Add(grpArama);
            Controls.Add(tabListeler);
            MinimumSize = new Size(1000, 560);
            Name = "Form1";
            StartPosition = FormStartPosition.CenterScreen;
            Text = "Araç Kiralama Yönetim Sistemi";
            Load += Form1_Load;
            grpArac.ResumeLayout(false);
            grpArac.PerformLayout();
            ((System.ComponentModel.ISupportInitialize)nudKapiSayisi).EndInit();
            ((System.ComponentModel.ISupportInitialize)nudYukKapasitesi).EndInit();
            grpKiralama.ResumeLayout(false);
            grpKiralama.PerformLayout();
            ((System.ComponentModel.ISupportInitialize)nudGunSayisi).EndInit();
            grpArama.ResumeLayout(false);
            grpArama.PerformLayout();
            tabListeler.ResumeLayout(false);
            tabAraclar.ResumeLayout(false);
            ((System.ComponentModel.ISupportInitialize)dgvAraclar).EndInit();
            tabKiralamalar.ResumeLayout(false);
            ((System.ComponentModel.ISupportInitialize)dgvKiralamalar).EndInit();
            ResumeLayout(false);
        }

        #endregion

        private GroupBox grpArac;
        private Label lblAracTipi;
        private ComboBox cmbAracTipi;
        private Label lblMarka;
        private TextBox txtMarka;
        private Label lblModel;
        private TextBox txtModel;
        private Label lblRenk;
        private TextBox txtRenk;
        private Label lblUretimYili;
        private TextBox txtUretimYili;
        private Label lblGunlukUcret;
        private TextBox txtGunlukUcret;
        private Label lblKapiSayisi;
        private NumericUpDown nudKapiSayisi;
        private Label lblYakitTuru;
        private ComboBox cmbYakitTuru;
        private Label lblVitesTuru;
        private ComboBox cmbVitesTuru;
        private Label lblYukKapasitesi;
        private NumericUpDown nudYukKapasitesi;
        private Button btnAracEkle;
        private Button btnAracSil;
        private GroupBox grpKiralama;
        private Label lblSecilenArac;
        private TextBox txtSecilenAracId;
        private Label lblSecilenAracBilgi;
        private Label lblMusteri;
        private TextBox txtMusteri;
        private Label lblTelefon;
        private TextBox txtTelefon;
        private Label lblBaslangic;
        private DateTimePicker dtpBaslangic;
        private Label lblGunSayisi;
        private NumericUpDown nudGunSayisi;
        private Label lblToplamBaslik;
        private Label lblToplamUcret;
        private Button btnHesapla;
        private Button btnKirala;
        private Button btnTeslimAl;
        private GroupBox grpArama;
        private Label lblAra;
        private TextBox txtAra;
        private Button btnAra;
        private Button btnTumunuGoster;
        private CheckBox chkSadeceMusait;
        private Label lblGunlukGelirBaslik;
        private Label lblGunlukGelir;
        private TabControl tabListeler;
        private TabPage tabAraclar;
        private DataGridView dgvAraclar;
        private TabPage tabKiralamalar;
        private DataGridView dgvKiralamalar;
    }
}
