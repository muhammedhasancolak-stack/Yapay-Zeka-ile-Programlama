"""Uygulama ayarları. Gizli değerler yalnızca ortam değişkenlerinden okunur."""
import os
from pathlib import Path

from dotenv import load_dotenv

PROJE_KLASORU = Path(__file__).resolve().parent
load_dotenv(PROJE_KLASORU / ".env")  # var olan ortam değişkenlerini ezmez

CIKTI_KLASORU = PROJE_KLASORU / "output"
LOG_KLASORU = PROJE_KLASORU / "logs"

VARSAYILAN_MODEL = "gpt-4o-mini"
ISTEK_ZAMAN_ASIMI = 90  # saniye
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


def model_adi() -> str:
    return os.getenv("OPENAI_MODEL", "").strip() or VARSAYILAN_MODEL


def api_anahtari() -> str:
    return os.getenv("OPENAI_API_KEY", "").strip()
