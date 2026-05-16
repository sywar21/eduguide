from __future__ import annotations

from typing import Any

from ..text_utils import CITY_MAP, normalize_space
from .score_engine import infer_interest_bucket, normalize_bac_label

INTEREST_TO_CATEGORY = {
    'informatique': ['Sciences et technologies', 'Sciences et ingénierie'],
    'ingénierie': ['Sciences et ingénierie', 'Sciences et technologies'],
    'santé': ['Santé et paramédical'],
    'gestion': ['Économie et gestion'],
    'langues': ['Langues et lettres', 'Sciences humaines et sociales'],
    'droit': ['Droit et sciences politiques'],
    'arts': ['Arts, design et multimédia'],
    'sport': ['Tourisme, animation et sport'],
    'social': ['Sciences humaines et sociales'],
    'tourisme': ['Tourisme, animation et sport'],
    'agro': ['Agronomie, environnement et alimentation'],
}


def _extract_city(text: str) -> str | None:
    lowered = normalize_space(text).lower()
    for _, french in CITY_MAP.items():
        if french.lower() in lowered:
            return french
    for arabic, french in CITY_MAP.items():
        if arabic in text:
            return french
    return None


def _match_requested_city(programs: list[dict[str, Any]], city: str | None) -> list[dict[str, Any]]:
    if not city:
        return programs
    matched = [program for program in programs if normalize_space(program.get('city')).lower() == city.lower()]
    return matched or programs


def _is_greeting(message: str) -> bool:
    lowered = normalize_space(message).lower()
    return lowered in {'salut', 'bonjour', 'bonsoir', 'hello', 'hi', 'salam', 'slm'}


def _is_help_request(message: str) -> bool:
    lowered = normalize_space(message).lower()
    triggers = ['comment', 'aide', 'aider', 'utiliser', 'شنوة', 'كيفاش', 'help']
    return any(trigger in lowered for trigger in triggers)


def build_chatbot_response(*, message: str, bac_section: str, score: float, interest: str | None, programs: list[dict[str, Any]]) -> str:
    normalized_section = normalize_bac_label(bac_section)
    clean_message = normalize_space(message)

    if _is_greeting(clean_message):
        return (
            "Bonjour 👋 Je suis EduBot. Donnez-moi votre section du bac, votre score et le domaine qui vous intéresse "
            "(informatique, gestion, santé, langues, droit, design...) et je vous proposerai des pistes adaptées."
        )

    if _is_help_request(clean_message) and not interest and score <= 0:
        return (
            "Pour bien vous répondre, indiquez simplement 3 choses : votre section du bac, votre score estimé et le domaine que vous aimez. "
            "Exemple : bac Maths, score 158, je veux informatique à Tunis."
        )

    bucket = infer_interest_bucket(interest or clean_message or '')
    requested_city = _extract_city(clean_message)

    candidates = [program for program in programs if normalized_section in program.get('bac_types', [])]
    candidates = _match_requested_city(candidates, requested_city)

    if bucket:
        categories = set(INTEREST_TO_CATEGORY.get(bucket, []))
        narrowed = [
            program
            for program in candidates
            if program.get('category') in categories or bucket in program.get('interest_tags', [])
        ]
        if narrowed:
            candidates = narrowed

    candidates.sort(
        key=lambda p: (
            score >= (p.get('score_min') or p.get('score_moyen') or 0),
            -(abs(score - (p.get('score_min') or p.get('score_moyen') or 0))),
            -((p.get('score_min') or p.get('score_moyen') or 0)),
        ),
        reverse=True,
    )
    top = candidates[:5]

    if not top:
        city_part = f" à {requested_city}" if requested_city else ""
        return (
            f"Avec une section {normalized_section}, un score autour de {score:.2f}{city_part}, je ne trouve pas encore de filières très proches. "
            "Essayez d’élargir la ville ou le domaine, puis comparez les seuils des filières disponibles."
        )

    intro = f"Pour une section {normalized_section} et un score estimé à {score:.2f}"
    if interest:
        intro += f", avec un intérêt pour « {interest} »"
    if requested_city:
        intro += f", et une préférence pour {requested_city}"
    intro += ', voici des pistes pertinentes :'

    lines = [intro]
    for program in top:
        required = program.get('score_min') or program.get('score_moyen') or 0
        delta = score - required
        if delta >= 0:
            verdict = 'au-dessus du seuil observé'
        elif delta >= -10:
            verdict = 'proche du seuil observé'
        else:
            verdict = 'en dessous du seuil observé'
        university = program.get('university') or 'Université non précisée'
        lines.append(
            f"- {program.get('degree_name')} — {program.get('institution')} ({program.get('city')}) / {university} : seuil ≈ {required}, vous êtes {verdict}."
        )

    lines.append(
        "Conseil : gardez 2 ou 3 choix sécurisés, 2 choix ambitieux et comparez aussi la ville, l’université et le domaine avant la décision finale."
    )
    return '\n'.join(lines)
