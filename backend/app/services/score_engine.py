from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from ..text_utils import normalize_bac_label

SECTION_DEFINITIONS = {
    "Mathématiques": {
        "common": [
            {"key": "arabic", "label": "Arabe", "coef": 1, "aliases": ["AR"]},
            {"key": "french", "label": "Français", "coef": 1, "aliases": ["F", "FR"]},
            {"key": "english", "label": "Anglais", "coef": 1, "aliases": ["ANG"]},
            {"key": "philosophy", "label": "Philosophie", "coef": 1, "aliases": ["PH"]},
            {"key": "informatics", "label": "Informatique", "coef": 1, "aliases": ["INFO", "Inf"]},
            {"key": "sport", "label": "Sport", "coef": 1, "aliases": ["SPORT"]},
        ],
        "specific": [
            {"key": "math", "label": "Maths", "coef": 4, "aliases": ["M"]},
            {"key": "physics", "label": "Physique", "coef": 4, "aliases": ["SP"]},
            {"key": "biology", "label": "SVT", "coef": 1, "aliases": ["SVT", "BIO"]},
        ],
    },
    "Sciences Expérimentales": {
        "common": [
            {"key": "arabic", "label": "Arabe", "coef": 1, "aliases": ["AR"]},
            {"key": "french", "label": "Français", "coef": 1, "aliases": ["F", "FR"]},
            {"key": "english", "label": "Anglais", "coef": 1, "aliases": ["ANG"]},
            {"key": "philosophy", "label": "Philosophie", "coef": 1, "aliases": ["PH"]},
            {"key": "informatics", "label": "Informatique", "coef": 1, "aliases": ["INFO", "Inf"]},
            {"key": "sport", "label": "Sport", "coef": 1, "aliases": ["SPORT"]},
        ],
        "specific": [
            {"key": "biology", "label": "Science Bio", "coef": 4, "aliases": ["SVT", "BIO"]},
            {"key": "physics", "label": "Physique", "coef": 4, "aliases": ["SP"]},
            {"key": "math", "label": "Maths", "coef": 2, "aliases": ["M"]},
        ],
    },
    "Sciences Techniques": {
        "common": [
            {"key": "arabic", "label": "Arabe", "coef": 1, "aliases": ["AR"]},
            {"key": "french", "label": "Français", "coef": 1, "aliases": ["F", "FR"]},
            {"key": "english", "label": "Anglais", "coef": 1, "aliases": ["ANG"]},
            {"key": "philosophy", "label": "Philo", "coef": 1, "aliases": ["PH"]},
            {"key": "informatics", "label": "Informatique", "coef": 1, "aliases": ["INFO", "Inf"]},
            {"key": "sport", "label": "Sport", "coef": 1, "aliases": ["SPORT"]},
        ],
        "specific": [
            {"key": "technology", "label": "Technologie", "coef": 4, "aliases": ["TEC", "TECH", "STI"]},
            {"key": "physics", "label": "Physique", "coef": 4, "aliases": ["SP"]},
            {"key": "math", "label": "Maths", "coef": 2, "aliases": ["M"]},
        ],
    },
    "Économie & Gestion": {
        "common": [
            {"key": "arabic", "label": "Arabe", "coef": 1, "aliases": ["AR"]},
            {"key": "french", "label": "Français", "coef": 1, "aliases": ["F", "FR"]},
            {"key": "english", "label": "Anglais", "coef": 1, "aliases": ["ANG"]},
            {"key": "philosophy", "label": "Philosophie", "coef": 1, "aliases": ["PH"]},
            {"key": "informatics", "label": "Informatique", "coef": 1, "aliases": ["INFO", "Inf"]},
            {"key": "sport", "label": "Sport", "coef": 1, "aliases": ["SPORT"]},
        ],
        "specific": [
            {"key": "economics", "label": "Économie", "coef": 4, "aliases": ["ECO"]},
            {"key": "management", "label": "Gestion", "coef": 3, "aliases": ["GEST"]},
            {"key": "math", "label": "Maths", "coef": 2, "aliases": ["M"]},
        ],
    },
    "Informatique": {
        "common": [
            {"key": "arabic", "label": "Arabe", "coef": 1, "aliases": ["AR"]},
            {"key": "french", "label": "Français", "coef": 1, "aliases": ["F", "FR"]},
            {"key": "english", "label": "Anglais", "coef": 1, "aliases": ["ANG"]},
            {"key": "philosophy", "label": "Philosophie", "coef": 1, "aliases": ["PH"]},
            {"key": "physics", "label": "Physique", "coef": 1, "aliases": ["SP"]},
            {"key": "sport", "label": "Sport", "coef": 1, "aliases": ["SPORT"]},
        ],
        "specific": [
            {"key": "math", "label": "Maths", "coef": 2, "aliases": ["M"]},
            {"key": "algorithm", "label": "Algorithmique et programmation", "coef": 3, "aliases": ["ALGO"]},
            {"key": "database", "label": "Bases de données", "coef": 3, "aliases": ["BD"]},
            {"key": "tic", "label": "TIC", "coef": 2, "aliases": ["TIC", "INFO", "Inf"]},
        ],
    },
    "Lettres": {
        "common": [
            {"key": "french", "label": "Français", "coef": 2, "aliases": ["F", "FR"]},
            {"key": "english", "label": "Anglais", "coef": 2, "aliases": ["ANG"]},
            {"key": "philosophy", "label": "Philosophie", "coef": 3, "aliases": ["PH"]},
            {"key": "informatics", "label": "Informatique", "coef": 1, "aliases": ["INFO", "Inf"]},
            {"key": "sport", "label": "Sport", "coef": 1, "aliases": ["SPORT"]},
        ],
        "specific": [
            {"key": "arabic", "label": "Arabe", "coef": 4, "aliases": ["AR"]},
            {"key": "history_geo", "label": "Histoire-Géo", "coef": 3, "aliases": ["HG"]},
        ],
    },
    "Sport": {
        "common": [
            {"key": "arabic", "label": "Arabe", "coef": 1, "aliases": ["AR"]},
            {"key": "french", "label": "Français", "coef": 1, "aliases": ["F", "FR"]},
            {"key": "english", "label": "Anglais", "coef": 1, "aliases": ["ANG"]},
            {"key": "philosophy", "label": "Philo", "coef": 1, "aliases": ["PH"]},
        ],
        "specific": [
            {"key": "math", "label": "Maths", "coef": 2, "aliases": ["M"]},
            {"key": "biology", "label": "Science Bio", "coef": 2, "aliases": ["SVT", "BIO"]},
            {"key": "physics", "label": "Physique", "coef": 2, "aliases": ["SP"]},
            {"key": "sport_practical", "label": "Sport Pratique", "coef": 4, "aliases": ["SPT", "SPORT"]},
            {"key": "sport_theory", "label": "Sport théo", "coef": 2, "aliases": ["SB"]},
        ],
        "optional": {"key": "option", "label": "Option", "coef": 1, "aliases": ["OPT"]},
    },
}

INTEREST_KEYWORDS = {
    "informatique": ["informatique", "logiciel", "développement", "ia", "data", "réseau", "cyber", "algo"],
    "ingénierie": ["ingénierie", "technique", "électrique", "mécanique", "génie", "industrie"],
    "santé": ["santé", "médecine", "paramédical", "infirmier", "biologie", "nutrition"],
    "gestion": ["gestion", "économie", "finance", "commerce", "comptabilité", "entreprise"],
    "langues": ["langues", "anglais", "français", "traduction", "communication"],
    "droit": ["droit", "juridique", "politique"],
    "arts": ["art", "design", "musique", "cinéma", "théâtre", "photo"],
    "sport": ["sport", "performance", "entraînement", "activité physique"],
    "social": ["psychologie", "sociologie", "social", "éducation", "enseignement"],
    "tourisme": ["tourisme", "hôtellerie", "animation", "voyage"],
    "agro": ["agriculture", "environnement", "eau", "agro", "alimentaire"],
}


def get_section_config(section: str) -> dict[str, Any]:
    return SECTION_DEFINITIONS.get(normalize_bac_label(section), SECTION_DEFINITIONS['Mathématiques'])


def merge_subjects(config: dict[str, Any]) -> list[dict[str, Any]]:
    merged: dict[str, dict[str, Any]] = {}
    for group in (config.get('common', []), config.get('specific', [])):
        for subject in group:
            merged[subject['key']] = dict(subject)
    if config.get('optional'):
        merged[config['optional']['key']] = dict(config['optional'])
    return list(merged.values())


def list_section_configs() -> list[dict[str, Any]]:
    payload = []
    for label, config in SECTION_DEFINITIONS.items():
        payload.append({
            'label': label,
            'common': config.get('common', []),
            'specific': config.get('specific', []),
            'optional': config.get('optional'),
            'all_subjects': merge_subjects(config),
        })
    return payload


def clamp_grade(value: Any) -> float:
    try:
        grade = float(value)
    except (TypeError, ValueError):
        return 0.0
    return max(0.0, min(20.0, grade))


def compute_average(section: str, grades: dict[str, Any]) -> tuple[float, list[dict[str, Any]]]:
    config = get_section_config(section)
    weighted_total = 0.0
    coef_total = 0.0
    subjects = []
    for subject in merge_subjects(config):
        key = subject['key']
        coef = float(subject.get('coef', 1))
        value = clamp_grade(grades.get(key))
        if key == 'option':
            bonus = max(value - 10.0, 0.0)
            weighted_total += bonus
            subjects.append({**subject, 'grade': value, 'bonus': bonus})
            continue
        weighted_total += value * coef
        coef_total += coef
        subjects.append({**subject, 'grade': value})
    average = round(weighted_total / coef_total, 2) if coef_total else 0.0
    return average, subjects


def token_values(section: str, grades: dict[str, Any], average: float) -> dict[str, float]:
    config = get_section_config(section)
    values: dict[str, float] = {'FG': round(average * 10, 2)}
    for subject in merge_subjects(config):
        grade = clamp_grade(grades.get(subject['key']))
        for alias in subject.get('aliases', []):
            values[alias.upper()] = grade
            values[alias] = grade
    values.setdefault('FR', values.get('F', clamp_grade(grades.get('french'))))
    values.setdefault('AR', clamp_grade(grades.get('arabic')))
    values.setdefault('ANG', clamp_grade(grades.get('english')))
    values.setdefault('PH', clamp_grade(grades.get('philosophy')))
    values.setdefault('HG', clamp_grade(grades.get('history_geo')))
    values.setdefault('M', clamp_grade(grades.get('math')))
    values.setdefault('SP', clamp_grade(grades.get('physics')))
    values.setdefault('SVT', clamp_grade(grades.get('biology')))
    values.setdefault('BIO', clamp_grade(grades.get('biology')))
    values.setdefault('INFO', max(clamp_grade(grades.get('informatics')), clamp_grade(grades.get('tic'))))
    values.setdefault('Inf', values['INFO'])
    values.setdefault('ALGO', clamp_grade(grades.get('algorithm')))
    values.setdefault('BD', clamp_grade(grades.get('database')))
    values.setdefault('TIC', clamp_grade(grades.get('tic')))
    values.setdefault('ECO', clamp_grade(grades.get('economics')))
    values.setdefault('GEST', clamp_grade(grades.get('management')))
    values.setdefault('TEC', clamp_grade(grades.get('technology')))
    values.setdefault('STI', max(values.get('TEC', 0.0), values.get('INFO', 0.0)))
    sport_practical = clamp_grade(grades.get('sport_practical'))
    sport_theory = clamp_grade(grades.get('sport_theory'))
    values.setdefault('SPT', sport_practical or clamp_grade(grades.get('sport')))
    values.setdefault('Spt', values['SPT'])
    values.setdefault('SB', sport_theory or round((sport_practical + sport_theory) / 2, 2))
    values.setdefault('SPORT', clamp_grade(grades.get('sport')) or sport_practical)
    return values


def split_formula_variants(formula: str | None) -> list[str]:
    if not formula:
        return []
    return [chunk.strip() for chunk in formula.replace('،', ',').split(',') if chunk.strip()]


def evaluate_formula(formula: str | None, values: dict[str, float]) -> float | None:
    variants = split_formula_variants(formula)
    if not variants:
        return values.get('FG')
    results: list[float] = []
    for variant in variants:
        expression = variant
        for token in sorted(values.keys(), key=len, reverse=True):
            expression = re.sub(rf'\b{re.escape(token)}\b', str(values[token]), expression)
        if re.search(r'[^0-9\.\+\-\*/\(\) ]', expression):
            continue
        try:
            results.append(round(float(eval(expression, {'__builtins__': {}}, {})), 2))
        except Exception:
            continue
    return max(results) if results else values.get('FG')


def score_result_label(delta: float) -> str:
    if delta >= 0:
        return 'Admissible probable'
    if delta >= -10:
        return 'Proche du seuil'
    return 'Sélectif'


def infer_interest_bucket(text: str) -> str | None:
    lowered = (text or '').lower()
    for bucket, keywords in INTEREST_KEYWORDS.items():
        if any(keyword in lowered for keyword in keywords):
            return bucket
    return None
