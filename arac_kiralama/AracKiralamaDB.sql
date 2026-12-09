-- =============================================
-- Araç Kiralama - Veritabanı Oluşturma Scripti
-- SQL Server (Express) için hazırlanmıştır.
-- =============================================

IF DB_ID(N'AracKiralamaDB') IS NULL
    CREATE DATABASE AracKiralamaDB;
GO

USE AracKiralamaDB;
GO

-- Önce çocuk tablo (FK olan) silinir, sonra ana tablo.
IF OBJECT_ID(N'dbo.Kiralamalar', N'U') IS NOT NULL DROP TABLE dbo.Kiralamalar;
IF OBJECT_ID(N'dbo.Araclar', N'U') IS NOT NULL DROP TABLE dbo.Araclar;
GO

-- Araçlar tablosu (Otomobil ve Kamyon aynı tabloda, AracTipi ile ayrılır)
CREATE TABLE dbo.Araclar
(
    AracId        INT IDENTITY(1,1) PRIMARY KEY,
    AracTipi      NVARCHAR(20)  NOT NULL DEFAULT N'Otomobil',  -- Otomobil / Kamyon
    Marka         NVARCHAR(50)  NOT NULL,
    Model         NVARCHAR(50)  NOT NULL,
    Renk          NVARCHAR(30)  NULL,
    UretimYili    INT           NOT NULL,
    GunlukUcret   DECIMAL(10,2) NOT NULL CHECK (GunlukUcret > 0),
    KapiSayisi    INT           NULL,       -- sadece Otomobil
    YakitTuru     NVARCHAR(30)  NULL,       -- sadece Otomobil
    VitesTuru     NVARCHAR(30)  NULL,       -- sadece Otomobil
    YukKapasitesi DECIMAL(10,2) NULL,       -- sadece Kamyon (ton)
    Durum         NVARCHAR(20)  NOT NULL DEFAULT N'Müsait'
                  CHECK (Durum IN (N'Müsait', N'Kirada'))
);
GO

-- Kiralamalar tablosu
CREATE TABLE dbo.Kiralamalar
(
    KiralamaId      INT IDENTITY(1,1) PRIMARY KEY,
    AracId          INT           NOT NULL,
    MusteriAdSoyad  NVARCHAR(100) NOT NULL,
    Telefon         NVARCHAR(20)  NULL,
    BaslangicTarihi DATE          NOT NULL,
    GunSayisi       INT           NOT NULL CHECK (GunSayisi >= 1),
    ToplamUcret     DECIMAL(10,2) NOT NULL,
    TeslimDurumu    NVARCHAR(20)  NOT NULL DEFAULT N'Kirada'
                    CHECK (TeslimDurumu IN (N'Kirada', N'Teslim Edildi')),

    -- Araclar (1) ---- (N) Kiralamalar
    CONSTRAINT FK_Kiralamalar_Araclar
        FOREIGN KEY (AracId) REFERENCES dbo.Araclar(AracId)
);
GO
