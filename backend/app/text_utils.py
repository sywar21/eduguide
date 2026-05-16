from __future__ import annotations

import re
from typing import Iterable

GENERIC_TITLES = {
    "formation universitaire",
    "filière universitaire",
    "formation issue du guide officiel 2025",
    "formation issue du guide officiel 2025.",
    "formation issue du guide officiel",
}

CITY_MAP = {
    "تونس": "Tunis",
    "أريانة": "Ariana",
    "اريانة": "Ariana",
    "بن عروس": "Ben Arous",
    "منوبة": "Manouba",
    "نابل": "Nabeul",
    "زغوان": "Zaghouan",
    "بنزرت": "Bizerte",
    "باجة": "Béja",
    "جندوبة": "Jendouba",
    "الكاف": "Le Kef",
    "سليانة": "Siliana",
    "القيروان": "Kairouan",
    "القصرين": "Kasserine",
    "سيدي بوزيد": "Sidi Bouzid",
    "سوسة": "Sousse",
    "المنستير": "Monastir",
    "المهدية": "Mahdia",
    "صفاقس": "Sfax",
    "قفصة": "Gafsa",
    "توزر": "Tozeur",
    "قبلي": "Kébili",
    "قابس": "Gabès",
    "مدنين": "Médenine",
    "تطاوين": "Tataouine",
    "طبرقة": "Tabarka",
    "برج السدرية": "Borj Cedria",
    "حمام سوسة": "Hammam Sousse",
    "شط مريم": "Chott Mariem",
    "المكنين": "Moknine",
    "بئر الباي": "Bir El Bey",
    "سبيطلة": "Sbeitla",
    "سيدي الظريف": "Sidi Dhrif",
}

UNIVERSITY_MAP = {
    "جامعة تونس المنار": "Université Tunis El Manar",
    "جامعة تونس": "Université de Tunis",
    "جامعة منوبة": "Université de la Manouba",
    "جامعة قرطاج": "Université de Carthage",
    "جامعة سوسة": "Université de Sousse",
    "جامعة المنستير": "Université de Monastir",
    "جامعة صفاقس": "Université de Sfax",
    "جامعة قابس": "Université de Gabès",
    "جامعة قفصة": "Université de Gafsa",
    "جامعة القيروان": "Université de Kairouan",
    "جامعة جندوبة": "Université de Jendouba",
    "جامعة تونس الافتراضية": "Université Virtuelle de Tunis",
    "الجامعة الافتراضية بتونس": "Université Virtuelle de Tunis",
    "جامعة الزيتونة": "Université Ez-Zitouna",
}

BAC_LABEL_MAP = {
    "Lettres": "Lettres",
    "Lettres (+)": "Lettres (+)",
    "Mathématiques": "Mathématiques",
    "Sciences Expérimentales": "Sciences Expérimentales",
    "Économie & Gestion": "Économie & Gestion",
    "Sciences Techniques": "Sciences Techniques",
    "Informatique": "Informatique",
    "Sport": "Sport",
    "آداب": "Lettres",
    "رياضيات": "Mathématiques",
    "علوم تجريبية": "Sciences Expérimentales",
    "إقتصاد وتصرف": "Économie & Gestion",
    "اقتصاد وتصرف": "Économie & Gestion",
    "العلوم التقنية": "Sciences Techniques",
    "علوم الإعلامية": "Informatique",
    "رياضة": "Sport",
}


def normalize_space(value: str | None) -> str:
    return " ".join((value or "").split()).strip()


def is_generic_title(value: str | None) -> bool:
    return normalize_space(value).lower() in GENERIC_TITLES


def reverse_text(value: str | None) -> str:
    text = normalize_space(value)
    return text[::-1] if text else ""


def candidate_texts(*values: str | None) -> Iterable[str]:
    seen: set[str] = set()
    for value in values:
        text = normalize_space(value)
        if text and text not in seen:
            seen.add(text)
            yield text
        rev = reverse_text(value)
        if rev and rev not in seen:
            seen.add(rev)
            yield rev


def clean_recovered_fragment(value: str | None) -> str:
    return normalize_space(value).strip("-–:·• ")


def recover_title_from_fragments(*values: str | None) -> str | None:
    skip_tokens = ("جامعة", "كلية", "المعهد", "المدرسة", "Institut", "Faculté", "Université")
    title_keywords = (
        "الإجازة", "البكالوريوس", "المرحلة التحضيرية", "علوم", "هندسة", "تصميم", "إعلامية", "اقتصاد", "قانون",
        "فنون", "موسيقى", "تمريض", "طب", "رياضيات", "فيزياء", "بيولوجيا", "أصول", "سياحة", "تربية",
        "العربية", "الإنقليزية", "الفرنسية", "الإسبانية", "الإيطالية", "الألمانية", "الروسية", "الصينية",
        "الترجمة", "الآثار", "الجغرافيا", "التاريخ", "علم", "الفلسفة"
    )
    best: str | None = None
    for source in candidate_texts(*values):
        parts = [clean_recovered_fragment(part) for part in source.split(';')]
        for part in reversed(parts):
            if not part or len(part) < 3:
                continue
            if any(skip in part for skip in skip_tokens):
                continue
            if any(keyword in part for keyword in title_keywords):
                return part
            if best is None:
                best = part
    return best


def clean_institution_label(value: str | None) -> str:
    text = normalize_space(value)
    if not text:
        return "Institution non précisée"
    for candidate in candidate_texts(value):
        for token in ("كلية", "المعهد", "المدرسة", "معهد"):
            idx = candidate.find(token)
            if idx != -1:
                candidate = candidate[idx:]
                break
        candidate = normalize_space(candidate)
        if any(token in candidate for token in ("كلية", "المعهد", "المدرسة", "معهد", "Faculté", "Institut")):
            return candidate
    return text


def infer_university_name(*values: str | None, fallback: str | None = None) -> str:
    for candidate in candidate_texts(*values, fallback):
        for arabic, french in UNIVERSITY_MAP.items():
            if arabic in candidate:
                return french
    text = normalize_space(fallback)
    return text or "Université non précisée"


def infer_city_name(*values: str | None, fallback: str | None = None) -> str:
    for candidate in candidate_texts(*values, fallback):
        for arabic, french in CITY_MAP.items():
            if arabic in candidate:
                return french
    text = normalize_space(fallback)
    return text or "Non précisé"


def normalize_bac_label(label: str | None) -> str:
    text = normalize_space(label)
    return BAC_LABEL_MAP.get(text, text)
