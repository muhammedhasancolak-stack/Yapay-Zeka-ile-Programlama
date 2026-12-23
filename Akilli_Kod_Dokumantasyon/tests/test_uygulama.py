"""Otomatik testler. Gerçek API'ye gitmez: SDK, yerel bir sahte sunucuya bağlanır.

Çalıştırma: python -m unittest discover -s tests -v
"""
import contextlib
import io
import json
import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest import mock

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))

import config  # noqa: E402
import main  # noqa: E402
from anahtar import anahtar_iste, temizle  # noqa: E402
from belge import belge_adlari, kapsam_disi_ekle  # noqa: E402
from hatalar import DosyaAtlandi  # noqa: E402
from kalite import kalite_kontrol_et  # noqa: E402
from kaynak import dosyalari_tara, kaynak_dosya_oku  # noqa: E402
from yapay_zeka import dis_citi_kaldir  # noqa: E402

ANAHTAR = "sk-sahte-anahtar-0123456789abcdef"
TABLO = "| Ad | Görev |\n|---|---|\n| `topla(a, b)` | Toplar |"
ORNEK = "```python\ntopla(1, 2)\n```"


def readme(haric=(), ad="Proje"):
    govde = {"Kullanım": ORNEK, "Sınıf ve Metotlar": TABLO}
    return f"# {ad}\n\n" + "\n\n".join(
        f"## {i}. {b}\n\n{govde.get(b, 'Metin.')}"
        for i, b in enumerate(config.ZORUNLU_BASLIKLAR, 1)
        if b not in haric
    )


class SahteApi(BaseHTTPRequestHandler):
    yanitla = None  # istek gövdesi -> metin veya HTTP hata kodu
    istekler = []

    def do_POST(self):
        veri = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        govde = {
            "model": self.path.split("/models/")[1].split(":")[0],
            "anahtar": self.headers["x-goog-api-key"],
            "sistem": veri["systemInstruction"]["parts"][0]["text"],
            "kullanici": veri["contents"][0]["parts"][0]["text"],
        }
        type(self).istekler.append(govde)
        sonuc = type(self).yanitla(govde)
        if isinstance(sonuc, int):
            mesaj = "API key not valid" if sonuc == 400 else "Hata"
            kod, yanit = sonuc, {"error": {"code": sonuc, "message": f"{mesaj}: {ANAHTAR}", "status": "DENEME"}}
        else:
            kod = 200
            yanit = {"candidates": [{"finishReason": "STOP", "content": {
                "role": "model", "parts": [{"text": sonuc}]}}]}
        icerik = json.dumps(yanit).encode()
        self.send_response(kod)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(icerik)))
        self.end_headers()
        self.wfile.write(icerik)

    def do_GET(self):  # anahtar doğrulaması: yalnızca ANAHTAR geçerlidir
        gecerli = self.headers["x-goog-api-key"] == ANAHTAR
        yanit = {"name": "models/x"} if gecerli else {"error": {"code": 400, "message": "API key not valid"}}
        icerik = json.dumps(yanit).encode()
        self.send_response(200 if gecerli else 400)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(icerik)))
        self.end_headers()
        self.wfile.write(icerik)

    def log_message(self, *_):
        pass


def readme_istegi_mi(govde):
    return "## 8." in govde["sistem"]


class UygulamaTesti(unittest.TestCase):
    def setUp(self):
        gecici = tempfile.TemporaryDirectory()
        self.addCleanup(gecici.cleanup)
        self.klasor = Path(gecici.name).resolve()
        self.cikti = self.klasor / "output"
        self.log = self.klasor / "logs"

        sunucu = HTTPServer(("127.0.0.1", 0), SahteApi)
        threading.Thread(target=sunucu.serve_forever, daemon=True).start()
        self.addCleanup(sunucu.server_close)
        self.addCleanup(sunucu.shutdown)
        SahteApi.istekler = []
        self.api(lambda g: readme() if readme_istegi_mi(g) else "# Analiz")

        for yama in (
            mock.patch.object(config, "CIKTI_KLASORU", self.cikti),
            mock.patch.object(config, "LOG_KLASORU", self.log),
            mock.patch.object(config, "DENEME_SAYISI", 1),
            mock.patch.object(main, "son_calisma", None),
            mock.patch.dict(os.environ, {
                # Bilgisayarda tanımlı gerçek anahtarlar testlerde kullanılmasın.
                "GEMINI_API_KEY": ANAHTAR,
                "GOOGLE_API_KEY": "",
                "GEMINI_MODEL": "",
                "GOOGLE_GEMINI_BASE_URL": f"http://127.0.0.1:{sunucu.server_port}",
                "NO_PROXY": "127.0.0.1",
            }),
        ):
            yama.start()
            self.addCleanup(yama.stop)

    def api(self, islev):
        SahteApi.yanitla = staticmethod(islev)

    def dosya(self, ad, icerik="def topla(a, b):\n    return a + b\n"):
        yol = self.klasor / ad
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_text(icerik, encoding="utf-8")
        return yol

    def calistir(self, *girdiler):
        """Menüyü verilen girdilerle çalıştırır, ekran çıktısını döndürür."""
        cikti = io.StringIO()
        with mock.patch("builtins.input", side_effect=[*girdiler, "0"]):
            with contextlib.redirect_stdout(cikti):
                main.main()
        return cikti.getvalue()

    # --- Menü ---
    def test_gecersiz_secim_menuye_doner(self):
        cikti = self.calistir("9")
        self.assertIn("Geçersiz seçim", cikti)
        self.assertEqual(cikti.count("0 - Çıkış"), 2)

    def test_olmayan_yol(self):
        cikti = self.calistir("1", "yok.py")
        self.assertIn("[HATA] Yol bulunamadı: yok.py", cikti)
        self.assertEqual(cikti.count("0 - Çıkış"), 2)

    # --- Anahtar ---
    def test_yapistirilan_anahtar_temizlenir(self):
        for metin in (f'  "{ANAHTAR}" ', ANAHTAR * 2, f"\x1b[200~{ANAHTAR}\x1b[201~", f"\x16{ANAHTAR}"):
            self.assertEqual(temizle(metin), ANAHTAR)

    def test_yanlis_anahtar_acilista_reddedilir(self):
        cikti = io.StringIO()
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": ""}), mock.patch("sys.stdin") as girdi, \
                mock.patch("getpass.getpass", side_effect=["", "yanlis-anahtar", ANAHTAR * 2]), \
                contextlib.redirect_stdout(cikti):
            girdi.isatty.return_value = True
            self.assertTrue(anahtar_iste())
            self.assertEqual(os.environ["GEMINI_API_KEY"], ANAHTAR)
        self.assertEqual(cikti.getvalue().count("Kimlik doğrulama"), 1)
        self.assertNotIn(ANAHTAR, cikti.getvalue())

    # --- Kaynak okuma ---
    def test_uygunsuz_dosyalar_atlanir(self):
        durumlar = {
            "a.txt": ("x", "Desteklenmeyen"),
            "bos.py": (" \n", "boş"),
            "buyuk.py": ("x" * 20_001, "sınırı"),
            "gizli.py": ('API_KEY = "abcdefgh12345"', "Gizli"),
        }
        for ad, (icerik, neden) in durumlar.items():
            with self.subTest(ad), self.assertRaisesRegex(DosyaAtlandi, neden):
                kaynak_dosya_oku(self.dosya(ad, icerik))
        self.assertEqual(kaynak_dosya_oku(self.dosya("sinir.py", "x" * 20_000)).karakter_sayisi, 20_000)

    def test_ikili_dosya_atlanir(self):
        yol = self.klasor / "ikili.py"
        yol.write_bytes(b"\xff\xfe\x00")
        with self.assertRaisesRegex(DosyaAtlandi, "UTF-8"):
            kaynak_dosya_oku(yol)

    def test_haric_klasorler_taranmaz(self):
        for ad in ("a.py", "alt/b.py", ".git/c.py", ".venv/d.py", "node_modules/e.py", "output/f.py"):
            self.dosya(ad)
        adlar = [ad.split("/", 1)[1] for _, ad in dosyalari_tara(self.klasor)]
        self.assertEqual(adlar, ["a.py", "alt/b.py"])

    # --- Belge ---
    def test_belge_adlari_cakismaz(self):
        self.assertEqual(belge_adlari(["src/A.java"]), {"src/A.java": "src_A_java.md"})
        adlar = belge_adlari(["s/a_b/c.py", "s/a/b_c.py", "s/x/C.py", "s/x/c.py"])
        self.assertEqual(len({ad.lower() for ad in adlar.values()}), 4)

    def test_dis_cit(self):
        ic = f"# Başlık\n\n{ORNEK}\n\nson"
        self.assertEqual(dis_citi_kaldir(f"```markdown\n{ic}\n```"), ic)
        self.assertEqual(dis_citi_kaldir(ic), ic)
        iki_blok = "```\na\n```\nmetin\n```python\nb\n```"
        self.assertEqual(dis_citi_kaldir(iki_blok), iki_blok)

    def test_kapsam_disi_bir_kez_eklenir(self):
        bir = kapsam_disi_ekle(readme(), [("a.txt", "Atlandı")])
        iki = kapsam_disi_ekle(bir, [("a.txt", "Atlandı")])
        self.assertEqual(iki.count("Kapsam Dışı"), 1)
        self.assertLess(iki.index("Kapsam Dışı"), iki.index("## 6."))
        self.assertEqual(kalite_kontrol_et(iki).puan, 100)

    # --- Kalite ---
    def test_kalite_puanlari(self):
        self.assertEqual(kalite_kontrol_et(readme()).puan, 100)
        self.assertEqual(kalite_kontrol_et("  ").puan, 0)
        eksik = kalite_kontrol_et(readme(haric=["Kurulum", "Dosya Yapısı"]))
        self.assertEqual((eksik.puan, eksik.eksik_basliklar), (80, ["Kurulum", "Dosya Yapısı"]))
        self.assertEqual(kalite_kontrol_et(readme().replace("|---|---|", "|---|")).puan, 90)
        self.assertEqual(kalite_kontrol_et(readme().replace("topla(1, 2)\n", "")).puan, 90)

    def test_kod_blogundaki_baslik_ve_tablo_sayilmaz(self):
        sonuc = kalite_kontrol_et(f"```\n{readme().replace(ORNEK, '')}\n```")
        self.assertEqual(sonuc.puan, 10)

    def test_uydurma_ad_uyarisi(self):
        self.assertEqual(kalite_kontrol_et(readme(), "def topla(a, b): ...").uyarilar, [])
        self.assertIn("topla", kalite_kontrol_et(readme(), "def carp(): ...").uyarilar[0])

    # --- Uçtan uca akış ---
    def test_klasor_modu(self):
        for ad in ("src/a/islem.py", "src/b/islem.py", "src/A.java", "src/g.cpp", "src/not.txt"):
            self.dosya(ad)
        cikti = self.calistir("2", str(self.klasor / "src"), "e", "4")
        self.assertIn("Sonuç: 4 başarılı, 1 atlanan, 0 başarısız", cikti)
        self.assertIn("Son 5 kayıt", cikti)
        self.assertEqual(len(list((self.cikti / "docs").iterdir())), 4)
        self.assertIn("src/not.txt", (self.cikti / "README.md").read_text(encoding="utf-8"))

    def test_onay_verilmezse_istek_gitmez(self):
        self.calistir("1", str(self.dosya("a.py")), "h")
        self.assertEqual(SahteApi.istekler, [])

    def test_en_fazla_bir_yeniden_uretim(self):
        self.api(lambda g: readme(haric=["Kurulum"]) if readme_istegi_mi(g) else "# Analiz")
        cikti = self.calistir("1", str(self.dosya("a.py")), "e")
        self.assertEqual(len(SahteApi.istekler), 3)  # analiz + README + bir düzeltme
        self.assertIn("Eksik başlık: Kurulum", SahteApi.istekler[2]["kullanici"])
        self.assertIn("Kalite: 90/100", cikti)
        rapor = (self.cikti / "kalite_raporu.txt").read_text(encoding="utf-8")
        self.assertIn("Yeniden üretim: yapıldı", rapor)

    def test_dogrulama_bozulan_belgeyi_duzeltir(self):
        yol = str(self.dosya("a.py"))
        belge = self.cikti / "README.md"
        self.calistir("1", yol, "e")
        belge.write_text(readme(haric=["Kurulum"]), encoding="utf-8")
        cikti = self.calistir("3", "e")
        self.assertIn("Kalite: 90 -> 100/100", cikti)
        self.assertIn("Kurulum", belge.read_text(encoding="utf-8"))

    def test_api_hatalari_mevcut_belgeyi_korur(self):
        self.cikti.mkdir()
        belge = self.cikti / "README.md"
        belge.write_text("eski", encoding="utf-8")
        yol = str(self.dosya("a.py"))
        beklenen = {401: "Kimlik doğrulama", 429: "Kota", 500: "HTTP 500", 404: "Model bulunamadı", 503: "yoğun", "": "boş yanıt"}
        for yanit, mesaj in beklenen.items():
            with self.subTest(yanit):
                self.api(lambda _: yanit)
                cikti = self.calistir("1", yol, "e")
                self.assertIn(mesaj, cikti)
                self.assertIn("0 başarılı, 0 atlanan, 1 başarısız", cikti)
                self.assertNotIn(ANAHTAR, cikti)
        with mock.patch.dict(os.environ, {"GOOGLE_GEMINI_BASE_URL": "http://127.0.0.1:9"}):
            self.assertIn("Ağ hatası", self.calistir("1", yol, "e"))
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": ""}):
            self.assertIn("tanımlı değil", self.calistir("1", yol, "e"))
        self.assertEqual(belge.read_text(encoding="utf-8"), "eski")
        self.assertNotIn(ANAHTAR, (self.log / "islem_gecmisi.csv").read_text(encoding="utf-8"))

    def test_model_degisir_ve_gecersiz_anahtar_anlasilir(self):
        yol = str(self.dosya("a.py"))
        self.assertIn("Model: gemini-3.5-flash-lite", self.calistir("1", yol, "e"))
        self.assertEqual(SahteApi.istekler[0]["anahtar"], ANAHTAR)
        with mock.patch.dict(os.environ, {"GEMINI_MODEL": "gemini-deneme"}):
            self.calistir("1", yol, "e")
        self.assertEqual(SahteApi.istekler[-1]["model"], "gemini-deneme")
        self.api(lambda _: 400)
        self.assertIn("Kimlik doğrulama", self.calistir("1", yol, "e"))

    def test_yogun_model_yeniden_denenir(self):
        yanitlar = iter([503, "# Analiz", readme()])
        self.api(lambda _: next(yanitlar))
        with mock.patch.object(config, "DENEME_SAYISI", 2):
            self.assertIn("Kalite: 100/100", self.calistir("1", str(self.dosya("a.py")), "e"))

    def test_bir_dosya_basarisizsa_digerleri_surer(self):
        for ad in ("src/a.py", "src/b.py"):
            self.dosya(ad)
        self.api(lambda g: readme() if readme_istegi_mi(g)
                 else 500 if "src/a.py" in g["kullanici"] else "# Analiz")
        cikti = self.calistir("2", str(self.klasor / "src"), "e")
        self.assertIn("Sonuç: 1 başarılı, 0 atlanan, 1 başarısız", cikti)
        self.assertIn("`src/a.py`: Başarısız", (self.cikti / "README.md").read_text(encoding="utf-8"))

    def test_eski_readme_yedeklenir(self):
        yol = str(self.dosya("a.py"))
        self.calistir("1", yol, "e")
        self.calistir("1", yol, "e")
        self.assertEqual(len(list((self.cikti / "yedekler").iterdir())), 1)


if __name__ == "__main__":
    unittest.main()
