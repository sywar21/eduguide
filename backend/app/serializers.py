from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .models import Filiere
from .text_utils import normalize_bac_label, normalize_space, is_generic_title

GENERIC_TITLE_VALUES = {
    "formation universitaire",
    "formation issue du guide officiel 2025",
}

INTEREST_KEYWORDS = {
    "langues": ["langue", "anglais", "français", "ital", "espagn", "allem", "tradu", "communication"],
    "communication": ["communication", "média", "journal", "presse", "tradu", "langue"],
    "enseignement": ["enseignement", "éducation", "تربية", "تعليم"],
    "recherche": ["recherche", "science", "laboratoire", "analyse"],
    "psychologie": ["psych", "sociolog", "philos", "social", "human"],
    "gestion": ["gestion", "économie", "finance", "commerce", "compta", "entreprise"],
    "entrepreneuriat": ["management", "business", "entreprise", "innovation"],
    "droit": ["droit", "jurid", "politique", "loi", "قانون"],
    "technologie": ["informat", "numérique", "logiciel", "système", "data", "réseau"],
    "ingenierie": ["ingénier", "mécan", "civil", "électr", "électron", "industri", "énergie"],
    "design": ["design", "art", "multim", "photo", "cinéma", "mode", "architecture"],
    "creation": ["création", "arts", "musique", "théâtre", "cinéma"],
    "sante": ["santé", "méd", "soin", "infirm", "pharma", "bioméd", "nutrition"],
    "biologie": ["biolog", "svt", "environnement", "agro", "aliment", "eau"],
    "environnement": ["environnement", "eau", "agri", "aliment", "écologie", "biotechn"],
    "sport": ["sport", "activité", "physique", "entraîne", "animation"],
    "tourisme": ["touris", "hôteller", "loisir", "animation", "voyage"],
}

DOMAIN_INTERESTS = {
    "الآداب": ["langues", "communication", "enseignement", "culture"],
    "اللغات": ["langues", "communication", "enseignement", "culture"],
    "العلوم الإنسانية": ["psychologie", "social", "recherche", "enseignement"],
    "الإجتماعية": ["psychologie", "social", "recherche", "enseignement"],
    "القانون": ["droit", "gestion", "communication"],
    "الاقتصاد": ["gestion", "finance", "entrepreneuriat"],
    "التصرف": ["gestion", "finance", "entrepreneuriat"],
    "التكنولوجيا": ["technologie", "ingenierie", "innovation"],
    "الفنون": ["design", "creation", "communication"],
    "الثقافة": ["design", "creation", "communication"],
    "السياحة": ["tourisme", "communication", "sport"],
    "الرياضة": ["sport", "sante", "animation"],
    "الصحة": ["sante", "biologie", "recherche"],
    "التمريض": ["sante", "biologie", "aide"],
    "الفلاحية": ["environnement", "biologie", "recherche"],
    "الغذائية": ["biologie", "environnement", "recherche"],
}

BROAD_DOMAIN_LABELS = {
    "الآداب": "Langues et lettres",
    "اللغات": "Langues et lettres",
    "العلوم الإنسانية": "Sciences humaines et sociales",
    "الإجتماعية": "Sciences humaines et sociales",
    "القانون": "Droit et sciences politiques",
    "الاقتصاد": "Économie et gestion",
    "التصرف": "Économie et gestion",
    "التكنولوجيا": "Sciences et technologies",
    "الهندس": "Sciences et ingénierie",
    "الفنون": "Arts, design et multimédia",
    "الثقافة": "Arts, design et multimédia",
    "السياحة": "Tourisme, animation et sport",
    "الرياضة": "Tourisme, animation et sport",
    "الصحة": "Santé et paramédical",
    "التمريض": "Santé et paramédical",
    "الفلاحية": "Agronomie, environnement et alimentation",
    "الغذائية": "Agronomie, environnement et alimentation",
}

PRETTY_BAC_ORDER = {
    "Lettres": 1,
    "Lettres (+)": 2,
    "Mathématiques": 3,
    "Sciences Expérimentales": 4,
    "Économie & Gestion": 5,
    "Sciences Techniques": 6,
    "Informatique": 7,
    "Sport": 8,
}


@dataclass(slots=True)
class ProgramData:
    id: int
    code: str
    degree_name: str
    title: str
    specialization: str | None
    institution: str
    university: str
    city: str
    category: str
    duration_years: int
    study_language: str
    description: str
    formula: str | None
    bac_types: list[str]
    bac_scores: dict[str, float | None]
    capacity_by_bac: dict[str, int | None]
    interest_tags: list[str]
    profile_weights: dict[str, float]
    score_min: float
    score_moyen: float | None
    score_max: float | None
    total_capacity: int | None
    score_rows: list[dict[str, Any]]
    website: str | None
    data_quality: str


def _to_float(value: Any) -> float | None:
    return float(value) if value is not None else None


def _normalize_space(value: str | None) -> str:
    return normalize_space(value)


def infer_interest_tags(filiere: Filiere) -> list[str]:
    combined = " ".join(
        filter(
            None,
            [
                filiere.domaine,
                filiere.domaine_ar,
                filiere.display_title,
                filiere.short_description,
                filiere.formule_calcul,
            ],
        )
    ).lower()
    tags: list[str] = []
    for domain_key, mapped_tags in DOMAIN_INTERESTS.items():
        if domain_key.lower() in combined:
            tags.extend(mapped_tags)
    for tag, keywords in INTEREST_KEYWORDS.items():
        if any(keyword in combined for keyword in keywords):
            tags.append(tag)
    if not tags:
        tags = ["orientation", "projet", "avenir"]
    deduped: list[str] = []
    for tag in tags:
        if tag not in deduped:
            deduped.append(tag)
    return deduped[:6]


def infer_profile_weights(filiere: Filiere) -> dict[str, float]:
    weights = {
        "math": 0.2,
        "science": 0.2,
        "computer_science": 0.15,
        "economics": 0.15,
        "languages": 0.2,
        "writing": 0.2,
        "philosophy": 0.1,
        "social_sciences": 0.15,
        "arts": 0.1,
        "biology": 0.1,
        "sport": 0.05,
    }

    formula = (filiere.formule_calcul or "").upper()
    text = f"{filiere.domaine} {filiere.display_title} {filiere.short_description}".lower()

    if "FG+M" in formula or "M+" in formula:
        weights["math"] += 0.5
        weights["science"] += 0.2
    if "SVT" in formula or "BIO" in text or "biolog" in text:
        weights["biology"] += 0.55
        weights["science"] += 0.35
    if "INFO" in formula or "ALGO" in formula or "informat" in text or "numéri" in text:
        weights["computer_science"] += 0.55
        weights["math"] += 0.2
    if "GEST" in formula or "ECO" in formula or "économie" in text or "finance" in text:
        weights["economics"] += 0.55
        weights["math"] += 0.15
    if any(token in formula for token in ["ANG", "ESP", "IT", "ALL", "F", "AR"]):
        weights["languages"] += 0.5
        weights["writing"] += 0.35
    if "PH" in formula or "philo" in text:
        weights["philosophy"] += 0.4
    if "HG" in formula or "social" in text or "human" in text:
        weights["social_sciences"] += 0.45
        weights["writing"] += 0.2
    if "SPT" in formula or "SB" in formula or "sport" in text:
        weights["sport"] += 0.7
    if any(keyword in text for keyword in ["design", "art", "multim", "musique", "théâtre", "cinéma"]):
        weights["arts"] += 0.6
        weights["writing"] += 0.15
    if any(keyword in text for keyword in ["santé", "méd", "paraméd", "infirm"]):
        weights["biology"] += 0.35
        weights["science"] += 0.35
    if any(keyword in text for keyword in ["droit", "jurid", "politique"]):
        weights["writing"] += 0.3
        weights["social_sciences"] += 0.3
        weights["languages"] += 0.15

    max_weight = max(weights.values()) or 1.0
    return {key: round(min(value / max_weight, 1.0), 3) for key, value in weights.items()}


def display_category(filiere: Filiere) -> str:
    combined = f"{filiere.domaine} {filiere.domaine_ar}"
    for key, label in BROAD_DOMAIN_LABELS.items():
        if key in combined:
            return label
    return _normalize_space(filiere.domaine) or "Parcours universitaire"


def data_quality_label(filiere: Filiere) -> str:
    title = _normalize_space(filiere.display_title)
    if is_generic_title(title) or title.startswith("Filière "):
        return "limited"
    return "standard"



def serialize_filiere(filiere: Filiere, detailed: bool = False) -> dict[str, Any]:
    rows = []
    for score in filiere.scores:
        row = score.to_dict()
        row["label"] = normalize_bac_label(row["label"])
        rows.append(row)
    deduped = {row["label"]: row for row in rows}
    ordered_scores = sorted(deduped.values(), key=lambda item: PRETTY_BAC_ORDER.get(item["label"], 999))
    bac_types = [row["label"] for row in ordered_scores]
    bac_scores = {row["label"]: row["score"] for row in ordered_scores}
    capacities = {row["label"]: row["capacity"] for row in ordered_scores}
    interest_tags = infer_interest_tags(filiere)
    profile_weights = infer_profile_weights(filiere)
    title = filiere.display_title

    payload = {
        "id": filiere.id,
        "code": filiere.code_orientation,
        "degree_name": title,
        "title": filiere.type_formation or title,
        "specialization": filiere.titre_ar or filiere.titre,
        "institution": filiere.institution_name,
        "university": filiere.university_name,
        "city": filiere.governorate_name,
        "category": display_category(filiere),
        "raw_category": filiere.domaine,
        "duration_years": filiere.duree or 3,
        "study_language": filiere.langue or "Arabe / Français",
        "description": filiere.short_description,
        "formula": filiere.formule_calcul,
        "bac_types": bac_types,
        "admission_scores_2024": bac_scores,
        "capacity_by_bac": capacities,
        "interest_tags": interest_tags,
        "profile_weights": profile_weights,
        "score_min": _to_float(filiere.score_min),
        "score_moyen": _to_float(filiere.score_moyen),
        "score_max": _to_float(filiere.score_max),
        "total_capacity": filiere.capacite,
        "data_quality": data_quality_label(filiere),
        "score_rows": ordered_scores,
    }
    if detailed:
        payload.update(
            {
                "description_longue": _normalize_space(filiere.description_longue) or filiere.short_description,
                "debouches": filiere.debouches if isinstance(filiere.debouches, list) else [],
                "subjects": filiere.matieres if isinstance(filiere.matieres, list) else [],
                "website": filiere.institution.site_web if filiere.institution else None,
                "university_website": filiere.universite.site_web if filiere.universite else None,
                "institution_type": filiere.institution.type if filiere.institution else None,
                "status": filiere.statut,
            }
        )
    return payload
