"""Uygulama ayarları. Gizli değerler yalnızca ortam değişkenlerinden okunur."""
import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

PROJE_KLASORU = Path(__file__).resolve().parent
load_dotenv(PROJE_KLASORU / ".env")  # var olan ortam değişkenlerini ezmez

CIKTI_KLASORU = PROJE_KLASORU / "output"
LOG_KLASORU = PROJE_KLASORU / "logs"

# Gemini'nin OpenAI uyumlu adresi sayesinde iki sağlayıcı da openai kütüphanesiyle çalışır.
GEMINI_ADRESI = "https://generativelanguage.googleapis.com/v1beta/openai/"
GEMINI_MODELI = "gemini-flash-latest"
OPENAI_MODELI = "gpt-4o-mini"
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


@dataclass(frozen=True)
class Saglayici:
    ad: str
    anahtar: str = field(repr=False)  # hata ayıklama çıktısında görünmesin
    model: str
    adres: str | None  # None: OpenAI kütüphanesinin varsayılan adresi


def _ortam(ad: str) -> str:
    return os.getenv(ad, "").strip()


def saglayici() -> Saglayici | None:
    """Tanımlı anahtara göre sağlayıcıyı seçer; ikisi de varsa Gemini kullanılır."""
    if anahtar := _ortam("GEMINI_API_KEY") or _ortam("GOOGLE_API_KEY"):
        return Saglayici("Gemini", anahtar, _ortam("GEMINI_MODEL") or GEMINI_MODELI, GEMINI_ADRESI)
    if anahtar := _ortam("OPENAI_API_KEY"):
        return Saglayici("OpenAI", anahtar, _ortam("OPENAI_MODEL") or OPENAI_MODELI, None)
    return None
