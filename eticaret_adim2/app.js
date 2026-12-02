/* =====================================================================
   TeknoMarket - Ortak Sepet & Durum Motoru (app.js) - 2. Adım
   ---------------------------------------------------------------------
   - Sepet localStorage'da 'eticaret_sepet' anahtarı altında
     [{id, ad, fiyat, gorsel, adet, stok}] JSON dizisi olarak tutulur.
   - Kupon kodu 'eticaret_kupon' anahtarında saklanır (cart -> checkout).
   - Tüm sayfalarda #sepet-sayac rozetini günceller, Toast bildirimi gösterir.
   - 1. adımdaki sayfaların gömülü fonksiyonlarıyla (sepeteEkle(id),
     urunuSepeteEkle(), sepetSayaciniGuncelle(), adetDegistir(yon))
     uyumlu çalışır; bu sayfalar </body> öncesine eklenen
     <script src="app.js"></script> ile otomatik olarak bu motora bağlanır.
   ===================================================================== */

const SEPET_ANAHTARI = 'eticaret_sepet';
const KUPON_ANAHTARI = 'eticaret_kupon';
const ESKI_SEPET_ANAHTARI = 'sepet'; // 1. adımdaki sayfaların kullandığı anahtar

const KUPONLAR = {
    OGRENCI20: { tip: 'yuzde', deger: 20, aciklama: '%20 öğrenci indirimi' },
    HOSGELDIN100: { tip: 'sabit', deger: 100, aciklama: '100 TL hoş geldin indirimi' }
};

const UCRETSIZ_KARGO_SINIRI = 1500;
const KARGO_UCRETI = 75;
const KDV_ORANI = 0.20;

/* ---------------------------------------------------------------------
   Yardımcılar
   --------------------------------------------------------------------- */
const paraFormatla = (tutar) =>
    new Intl.NumberFormat('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
        .format(Number(tutar) || 0) + ' TL';

const htmlKacis = (metin) => String(metin ?? '').replace(/[&<>"']/g, (k) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
}[k]));

const yuvarla = (sayi) => Math.round(sayi * 100) / 100;

/* ---------------------------------------------------------------------
   localStorage Yönetimi
   --------------------------------------------------------------------- */
function sepetiGetir() {
    try {
        const veri = JSON.parse(localStorage.getItem(SEPET_ANAHTARI));
        return Array.isArray(veri) ? veri : [];
    } catch (hata) {
        return [];
    }
}

function sepetiKaydet(sepet) {
    try {
        localStorage.setItem(SEPET_ANAHTARI, JSON.stringify(sepet));
    } catch (hata) {
        console.error('Sepet kaydedilemedi:', hata);
    }
    rozetGuncelle();
    document.dispatchEvent(new CustomEvent('sepetGuncellendi', { detail: sepet }));
}

/* ---------------------------------------------------------------------
   Ürün verisi (products.json) - id ile ürün bulmak için önbellekli
   --------------------------------------------------------------------- */
let urunOnbellegi = null;

async function urunleriYukle() {
    if (urunOnbellegi) return urunOnbellegi;
    const yanit = await fetch('products.json');
    if (!yanit.ok) throw new Error('products.json okunamadı');
    urunOnbellegi = await yanit.json();
    return urunOnbellegi;
}

async function urunuBul(id) {
    const urunler = await urunleriYukle();
    return urunler.find((u) => String(u.id) === String(id)) || null;
}

/* ---------------------------------------------------------------------
   Sepet Fonksiyonları
   --------------------------------------------------------------------- */

/**
 * Ürünü sepete ekler. Ürün sepette varsa adedini artırır, stok sınırını aşmaz.
 * @param {object|number|string} urun  Ürün nesnesi ({id, ad, fiyat, gorsel, stok}) veya ürün id'si
 * @param {number} adet                Eklenecek adet (varsayılan 1)
 * @returns {Promise<boolean>}         Ekleme başarılıysa true
 */
async function sepeteEkle(urun, adet = 1) {
    adet = Math.max(1, parseInt(adet, 10) || 1);

    // 1. adımdaki index.html butonları sepeteEkle(id) şeklinde çağırır -> ürünü bul
    if (typeof urun !== 'object' || urun === null) {
        try {
            urun = await urunuBul(urun);
        } catch (hata) {
            toastGoster('Ürün bilgisi alınamadı. Yerel sunucu kullandığınızdan emin olun.', 'hata');
            return false;
        }
        if (!urun) {
            toastGoster('Ürün bulunamadı!', 'hata');
            return false;
        }
    }

    const stok = Number(urun.stok) || 0;
    if (stok <= 0) {
        toastGoster('Bu ürün stokta kalmadı!', 'hata');
        return false;
    }

    const sepet = sepetiGetir();
    const mevcut = sepet.find((k) => String(k.id) === String(urun.id));
    const sepettekiAdet = mevcut ? mevcut.adet : 0;

    if (sepettekiAdet >= stok) {
        toastGoster(`Stok sınırına ulaştınız! (En fazla ${stok} adet)`, 'uyari');
        return false;
    }

    const eklenecek = Math.min(adet, stok - sepettekiAdet);

    if (mevcut) {
        mevcut.adet += eklenecek;
        mevcut.stok = stok;
        mevcut.fiyat = Number(urun.fiyat);
    } else {
        sepet.push({
            id: urun.id,
            ad: urun.ad,
            fiyat: Number(urun.fiyat),
            gorsel: urun.gorsel,
            adet: eklenecek,
            stok: stok
        });
    }
    sepetiKaydet(sepet);

    if (eklenecek < adet) {
        toastGoster(`Stok sınırı nedeniyle yalnızca ${eklenecek} adet eklendi.`, 'uyari');
    } else {
        toastGoster('Ürün sepete eklendi!');
    }
    return true;
}

/** Sepetteki ürünün adedini delta kadar değiştirir (1'in altına inmez, stoğu aşmaz). */
function sepetAdetDegistir(id, delta) {
    const sepet = sepetiGetir();
    const kalem = sepet.find((k) => String(k.id) === String(id));
    if (!kalem) return;

    const yeniAdet = kalem.adet + Number(delta);
    if (yeniAdet < 1) return;
    if (yeniAdet > kalem.stok) {
        toastGoster(`Stokta yalnızca ${kalem.stok} adet var.`, 'uyari');
        return;
    }
    kalem.adet = yeniAdet;
    sepetiKaydet(sepet);
}

/** Ürünü sepetten tamamen siler. */
function urunuSil(id) {
    const sepet = sepetiGetir().filter((k) => String(k.id) !== String(id));
    sepetiKaydet(sepet);
    toastGoster('Ürün sepetten çıkarıldı.', 'uyari');
}

/** Sepeti ve uygulanan kuponu temizler. */
function sepetiTemizle() {
    sepetiKaydet([]);
    kuponuKaldir();
}

/* ---------------------------------------------------------------------
   Kupon & Sipariş Özeti Hesaplama
   --------------------------------------------------------------------- */
function kuponuGetir() {
    try {
        const kod = localStorage.getItem(KUPON_ANAHTARI);
        return kod && KUPONLAR[kod] ? kod : null;
    } catch (hata) {
        return null;
    }
}

/** Kupon kodunu doğrular ve kaydeder. Geçerliyse true döner. */
function kuponUygula(kod) {
    const temizKod = String(kod || '').trim().toUpperCase();
    if (!KUPONLAR[temizKod]) return false;
    try {
        localStorage.setItem(KUPON_ANAHTARI, temizKod);
    } catch (hata) { /* yoksay */ }
    document.dispatchEvent(new CustomEvent('sepetGuncellendi', { detail: sepetiGetir() }));
    return true;
}

function kuponuKaldir() {
    try {
        localStorage.removeItem(KUPON_ANAHTARI);
    } catch (hata) { /* yoksay */ }
    document.dispatchEvent(new CustomEvent('sepetGuncellendi', { detail: sepetiGetir() }));
}

/**
 * Sipariş özetini hesaplar:
 * Ara Toplam -> İndirim -> İndirimli Tutar -> Kargo (1500 TL ve üzeri ücretsiz, altı 75 TL)
 * -> KDV (%20, indirimli tutar üzerinden) -> Genel Toplam
 */
function sepetOzetiHesapla(sepet = sepetiGetir(), kuponKodu = kuponuGetir()) {
    const araToplam = yuvarla(sepet.reduce((t, k) => t + k.fiyat * k.adet, 0));
    const kupon = kuponKodu ? KUPONLAR[kuponKodu] : null;

    let indirim = 0;
    if (kupon && araToplam > 0) {
        indirim = kupon.tip === 'yuzde'
            ? araToplam * (kupon.deger / 100)
            : Math.min(kupon.deger, araToplam);
    }
    indirim = yuvarla(indirim);

    const indirimliTutar = yuvarla(araToplam - indirim);
    const kargo = sepet.length === 0 || indirimliTutar >= UCRETSIZ_KARGO_SINIRI ? 0 : KARGO_UCRETI;
    const kdv = yuvarla(indirimliTutar * KDV_ORANI);
    const genelToplam = yuvarla(indirimliTutar + kargo + kdv);
    const toplamAdet = sepet.reduce((t, k) => t + k.adet, 0);

    return {
        araToplam, indirim, indirimliTutar, kargo, kdv, genelToplam, toplamAdet,
        kuponKodu: kupon ? kuponKodu : null,
        kuponAciklama: kupon ? kupon.aciklama : '',
        ucretsizKargoIcinKalan: Math.max(0, yuvarla(UCRETSIZ_KARGO_SINIRI - indirimliTutar))
    };
}

/* ---------------------------------------------------------------------
   Global Rozet & Toast Bildirimi
   --------------------------------------------------------------------- */
function rozetGuncelle() {
    const toplamAdet = sepetiGetir().reduce((t, k) => t + k.adet, 0);
    document.querySelectorAll('#sepet-sayac').forEach((rozet) => {
        rozet.textContent = toplamAdet;
        rozet.classList.remove('rozet-zipla');
        void rozet.offsetWidth; // animasyonu yeniden başlat
        rozet.classList.add('rozet-zipla');
    });
}

function toastStilleriniEkle() {
    if (document.getElementById('app-js-stilleri')) return;
    const stil = document.createElement('style');
    stil.id = 'app-js-stilleri';
    stil.textContent = `
        #toast-kapsayici {
            position: fixed; top: 90px; right: 20px; z-index: 5000;
            display: flex; flex-direction: column; gap: 10px; pointer-events: none;
        }
        .toast {
            min-width: 240px; max-width: 340px;
            background: var(--card-bg, #13132b); color: var(--text-color, #e2e8f0);
            border: 1px solid var(--accent-neon, #00f5d4);
            border-left: 5px solid var(--accent-neon, #00f5d4);
            box-shadow: 0 0 18px rgba(0, 245, 212, 0.35);
            padding: 0.9rem 1.1rem; border-radius: 8px; font-weight: 600;
            display: flex; align-items: center; gap: 10px;
            opacity: 0; transform: translateX(120%);
            transition: opacity 0.35s ease, transform 0.35s ease;
        }
        .toast.goster { opacity: 1; transform: translateX(0); }
        .toast.uyari { border-color: #ffb703; box-shadow: 0 0 18px rgba(255, 183, 3, 0.3); }
        .toast.hata { border-color: var(--accent-pink, #f72585); box-shadow: 0 0 18px rgba(247, 37, 133, 0.35); }
        .toast-ikon { font-size: 1.2rem; }
        a.cart-icon, a.cart-icon:hover { text-decoration: none; color: white !important; }
        .rozet-zipla { animation: rozetZipla 0.4s ease; display: inline-block; }
        @keyframes rozetZipla { 0% { transform: scale(1); } 50% { transform: scale(1.45); } 100% { transform: scale(1); } }
    `;
    document.head.appendChild(stil);
}

/** Sağ üstte 3 saniye görünüp kaybolan bildirim. tip: 'basari' | 'uyari' | 'hata' */
function toastGoster(mesaj, tip = 'basari') {
    toastStilleriniEkle();
    let kapsayici = document.getElementById('toast-kapsayici');
    if (!kapsayici) {
        kapsayici = document.createElement('div');
        kapsayici.id = 'toast-kapsayici';
        kapsayici.setAttribute('aria-live', 'polite');
        document.body.appendChild(kapsayici);
    }
    const ikonlar = { basari: '✔', uyari: '⚠', hata: '✖' };
    const toast = document.createElement('div');
    toast.className = `toast ${tip}`;
    toast.setAttribute('role', 'status');
    toast.innerHTML = `<span class="toast-ikon">${ikonlar[tip] || '✔'}</span><span>${htmlKacis(mesaj)}</span>`;
    kapsayici.appendChild(toast);

    requestAnimationFrame(() => toast.classList.add('goster'));
    setTimeout(() => {
        toast.classList.remove('goster');
        setTimeout(() => toast.remove(), 400);
    }, 3000);
}

/* ---------------------------------------------------------------------
   Navbar: sepet ikonunu cart.html'e yönlendir
   --------------------------------------------------------------------- */
function sepetIkonunuBagla() {
    document.querySelectorAll('.cart-icon').forEach((ikon) => {
        if (ikon.tagName === 'A') return; // zaten bağlantı
        ikon.setAttribute('role', 'link');
        ikon.setAttribute('tabindex', '0');
        ikon.title = 'Sepetim';
        ikon.addEventListener('click', () => { window.location.href = 'cart.html'; });
        ikon.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === ' ') window.location.href = 'cart.html';
        });
    });
}

/* ---------------------------------------------------------------------
   1. Adım sayfalarıyla uyumluluk katmanı
   ---------------------------------------------------------------------
   1. adımda üretilen sayfalarda sepet işlemleri sayfanın içine gömülü
   fonksiyonlarla eski 'sepet' anahtarına yazılıyordu. app.js bu sayfalara
   eklendiğinde aynı isimli fonksiyonları ortak motora yönlendiriyoruz;
   böylece 'Sepete Ekle' butonları doğrudan sepeteEkle()'yi tetikler.
   --------------------------------------------------------------------- */

// product.html'deki adet seçici adetDegistir('azalt' | 'artir') kullanır;
// ödevin istediği adetDegistir(id, delta) ile çakışmaması için yönlendirici.
// (Bilinçli olarak 'function adetDegistir' bildirimi kullanılmadı: hoisting
//  sayfanın kendi fonksiyonunu yakalamadan önce ezerdi.)
const sayfaAdetDegistir = typeof window.adetDegistir === 'function' ? window.adetDegistir : null;

window.adetDegistir = function (idVeyaYon, delta) {
    if (delta === undefined && sayfaAdetDegistir) {
        return sayfaAdetDegistir(idVeyaYon); // ürün detay sayfasındaki adet seçici
    }
    return sepetAdetDegistir(idVeyaYon, delta);
};

// 1. adımın sepet sayacı fonksiyonu artık yeni anahtarı okusun
window.sepetSayaciniGuncelle = rozetGuncelle;

// product.html: 'Sepete Ekle' -> seçilen adet ile ortak motor
if (typeof window.urunuSepeteEkle === 'function') {
    window.urunuSepeteEkle = function () {
        // guncelUrun, product.html'de global 'let' olarak tanımlı
        const urun = typeof guncelUrun !== 'undefined' ? guncelUrun : null;
        if (!urun) return;
        const adetKutusu = document.getElementById('adet-input');
        const adet = adetKutusu ? parseInt(adetKutusu.value, 10) || 1 : 1;
        sepeteEkle(urun, adet);
    };
}

// Eski 'sepet' anahtarındaki ({id, adet}) kayıtları yeni yapıya bir kez taşı
async function eskiSepetiTasi() {
    let eski;
    try {
        eski = JSON.parse(localStorage.getItem(ESKI_SEPET_ANAHTARI));
    } catch (hata) {
        eski = null;
    }
    if (!Array.isArray(eski) || eski.length === 0) return;

    try {
        const urunler = await urunleriYukle();
        const sepet = sepetiGetir();
        eski.forEach(({ id, adet }) => {
            const urun = urunler.find((u) => String(u.id) === String(id));
            if (!urun || urun.stok <= 0) return;
            const mevcut = sepet.find((k) => String(k.id) === String(id));
            if (mevcut) {
                mevcut.adet = Math.min(urun.stok, mevcut.adet + adet);
            } else {
                sepet.push({
                    id: urun.id, ad: urun.ad, fiyat: Number(urun.fiyat), gorsel: urun.gorsel,
                    adet: Math.min(urun.stok, adet), stok: urun.stok
                });
            }
        });
        localStorage.removeItem(ESKI_SEPET_ANAHTARI);
        sepetiKaydet(sepet);
    } catch (hata) {
        console.warn('Eski sepet taşınamadı:', hata);
    }
}

/* ---------------------------------------------------------------------
   Başlatma
   --------------------------------------------------------------------- */
function appBaslat() {
    toastStilleriniEkle();
    sepetIkonunuBagla();
    rozetGuncelle();
    eskiSepetiTasi();
}

// Başka sekmede sepet değişirse rozeti senkronize et
window.addEventListener('storage', (e) => {
    if (e.key === SEPET_ANAHTARI || e.key === KUPON_ANAHTARI) {
        rozetGuncelle();
        document.dispatchEvent(new CustomEvent('sepetGuncellendi', { detail: sepetiGetir() }));
    }
});

if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', appBaslat);
} else {
    appBaslat();
}
