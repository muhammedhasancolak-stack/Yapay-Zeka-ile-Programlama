import statistics


def ortalama(notlar):
    if not notlar:
        raise ValueError("Not listesi boş olamaz")
    return statistics.mean(notlar)


def harf_notu(puan):
    if not 0 <= puan <= 100:
        raise ValueError("Puan 0-100 arasında olmalı")
    for sinir, harf in ((85, "A"), (70, "B"), (50, "C")):
        if puan >= sinir:
            return harf
    return "F"


if __name__ == "__main__":
    sonuc = ortalama([70, 85, 90])
    print(round(sonuc, 2), harf_notu(sonuc))
