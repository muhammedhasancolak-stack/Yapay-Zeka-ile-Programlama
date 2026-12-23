"""Uygulama ayarları. Gizli değerler yalnızca ortam değişkenlerinden okunur."""
import os
from pathlib import Path

from dotenv import load_dotenv

PROJE_KLASORU = Path(__file__).resolve().parent
load_dotenv(PROJE_KLASORU / ".env")  # var olan ortam değişkenlerini ezmez

CIKTI_KLASORU = PROJE_KLASORU / "output"
LOG_KLASORU = PROJE_KLASORU / "logs"

# Model hata verirse yalnızca bu satırı değiştirin. Diğer seçenekler:
# "gemini-3.1-flash-lite", "gemini-3.6-flash", "gemini-3.8-flash"
GEMINI_MODELI = "gemini-3.5-flash-lite"
ISTEK_ZAMAN_ASIMI = 90  # saniye
DENEME_SAYISI = 3  # model yoğunsa (HTTP 500/503) toplam deneme
KARAKTER_SINIRI = 20_000

DILLER = {
    ".py": "Python",
    ".java": "Java",
    ".cpp": "C++",
}

HARIC_KLASORLER = {".git", ".venv", "venv", "node_modules", "__pycache__"}

ZORUNLU_BASLIKLAR = [
    "Proje Açıklaması",
    "Kullanılan Teknolojiler",
    "Kurulum",
    "Kullanım",
    "Dosya Yapısı",
    "Sınıf ve Metotlar",
    "Hata ve Sınır Durumları",
    "Geliştirme Önerileri",
]


def _ortam(ad: str) -> str:
    return os.getenv(ad, "").strip()


def api_anahtari() -> str:
    """Gemini anahtarını döndürür; tanımlı değilse boş metin."""
    return _ortam("GEMINI_API_KEY") or _ortam("GOOGLE_API_KEY")


def model_adi() -> str:
    """GEMINI_MODEL ortam değişkeni varsa onu, yoksa GEMINI_MODELI değerini kullanır."""
    return _ortam("GEMINI_MODEL") or GEMINI_MODELI
