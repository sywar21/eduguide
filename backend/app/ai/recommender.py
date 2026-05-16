from __future__ import annotations

from dataclasses import dataclass
from typing import Any

SUBJECT_FIELDS = {
    "math": "math_grade",
    "science": "science_grade",
    "computer_science": "computer_science_grade",
    "economics": "economics_grade",
    "languages": "languages_grade",
    "writing": "writing_grade",
    "philosophy": "philosophy_grade",
    "social_sciences": "social_sciences_grade",
    "arts": "arts_grade",
    "biology": "biology_grade",
    "sport": "sport_grade",
}

PREFERRED_SUBJECT_MAP = {
    "Mathématiques": "math",
    "Sciences": "science",
    "Informatique": "computer_science",
    "Économie": "economics",
    "Langues": "languages",
    "Expression écrite": "writing",
    "Philosophie": "philosophy",
    "Sciences sociales": "social_sciences",
    "Arts": "arts",
    "Biologie": "biology",
    "Sport": "sport",
}

DOMINANT_PROFILES = {
    "math": "Scientifique et analytique",
    "science": "Scientifique et analytique",
    "computer_science": "Technologique et numérique",
    "economics": "Gestion, économie et stratégie",
    "languages": "Langues, communication et culture",
    "writing": "Langues, communication et culture",
    "philosophy": "Sciences humaines et réflexion",
    "social_sciences": "Sciences humaines et réflexion",
    "arts": "Créatif et artistique",
    "biology": "Santé, biologie et environnement",
    "sport": "Sport, animation et performance",
}


@dataclass(slots=True)
class AnalysisResult:
    dominant_profile: str
    summary: dict[str, Any]
    recommendations: list[dict[str, Any]]


class RecommendationEngine:
    def __init__(self, programs: list[dict[str, Any]]):
        self.programs = programs

    @staticmethod
    def _normalize_grade(value: Any) -> float:
        try:
            value = float(value)
        except (TypeError, ValueError):
            return 0.0
        return max(0.0, min(value, 20.0)) / 20.0

    def analyze(self, questionnaire: dict[str, Any], top_n: int = 5) -> AnalysisResult:
        preferred_subject_keys = {
            PREFERRED_SUBJECT_MAP[item]
            for item in questionnaire.get("preferred_subjects", []) or []
            if item in PREFERRED_SUBJECT_MAP
        }
        subject_strengths = {
            subject: self._normalize_grade(questionnaire.get(field_name, 0))
            for subject, field_name in SUBJECT_FIELDS.items()
        }
        for subject in preferred_subject_keys:
            subject_strengths[subject] = min(subject_strengths.get(subject, 0.0) + 0.12, 1.0)

        dominant_subject = max(subject_strengths, key=subject_strengths.get)
        dominant_profile = DOMINANT_PROFILES[dominant_subject]

        recommendations = [self._score_program(program, questionnaire, subject_strengths, preferred_subject_keys) for program in self.programs]
        recommendations.sort(key=lambda item: item["compatibility_score"], reverse=True)

        overall_average = float(questionnaire.get("overall_average", 0) or 0)
        estimated_admission_score = round(overall_average * 10, 2)
        top_strengths = [
            self._label_for_subject(subject)
            for subject, score in sorted(subject_strengths.items(), key=lambda item: item[1], reverse=True)[:3]
            if score > 0.55
        ]

        summary = {
            "dominant_profile": dominant_profile,
            "estimated_admission_score": estimated_admission_score,
            "top_strengths": top_strengths,
            "selected_bac": questionnaire.get("bac_type"),
            "selected_interests": questionnaire.get("interests", []) or [],
        }
        return AnalysisResult(
            dominant_profile=dominant_profile,
            summary=summary,
            recommendations=recommendations[:top_n],
        )

    def _score_program(
        self,
        program: dict[str, Any],
        questionnaire: dict[str, Any],
        subject_strengths: dict[str, float],
        preferred_subject_keys: set[str],
    ) -> dict[str, Any]:
        weights = program.get("profile_weights", {}) or {}
        weighted_subject_total = 0.0
        total_weights = 0.0
        preferred_alignment = 0.0
        for subject, grade in subject_strengths.items():
            weight = float(weights.get(subject, 0.0))
            weighted_subject_total += grade * weight
            total_weights += weight
            if subject in preferred_subject_keys:
                preferred_alignment += weight

        subject_similarity = (weighted_subject_total / max(total_weights, 1e-6)) * 100.0
        preferred_alignment_score = (
            preferred_alignment / max(len(preferred_subject_keys), 1) * 100.0 if preferred_subject_keys else subject_similarity
        )

        user_interests = set(questionnaire.get("interests", []) or [])
        program_interests = set(program.get("interest_tags", []) or [])
        common_interests = sorted(user_interests.intersection(program_interests))
        interest_match = (len(common_interests) / max(len(user_interests), 1)) * 100.0 if user_interests else 55.0

        bac_type = questionnaire.get("bac_type")
        bac_types = program.get("bac_types", []) or []
        bac_eligibility = 100.0 if bac_type in bac_types else 25.0

        estimated_score = float(questionnaire.get("overall_average", 0) or 0) * 10.0
        required_score = program.get("admission_scores_2024", {}).get(bac_type)
        if required_score is None:
            required_score = program.get("score_moyen") or program.get("score_min") or 100.0
        score_gap = estimated_score - float(required_score or 100.0)
        admission_fit = max(0.0, min(100.0, 60.0 + (score_gap * 3.0)))

        compatibility_score = (
            0.34 * subject_similarity
            + 0.18 * interest_match
            + 0.14 * preferred_alignment_score
            + 0.22 * admission_fit
            + 0.12 * bac_eligibility
        )
        if bac_type and bac_type not in bac_types:
            compatibility_score *= 0.65

        top_subjects = [
            self._label_for_subject(subject)
            for subject, _ in sorted(
                ((subject, subject_strengths[subject] * float(weights.get(subject, 0.0))) for subject in SUBJECT_FIELDS),
                key=lambda item: item[1],
                reverse=True,
            )[:3]
            if _ > 0.2
        ]

        explanation: list[str] = []
        if bac_type in bac_types:
            explanation.append(f"Votre section de bac ({bac_type}) est acceptée pour cette filière.")
        else:
            explanation.append("La filière privilégie d’autres sections du bac, ce qui réduit légèrement la compatibilité.")
        if top_subjects:
            explanation.append("Les matières qui soutiennent le plus cette recommandation : " + ", ".join(top_subjects) + ".")
        if common_interests:
            explanation.append("Centres d’intérêt alignés : " + ", ".join(common_interests) + ".")
        explanation.append(
            f"Score estimé d’admission : {estimated_score:.1f} face à un dernier admis autour de {float(required_score or 0):.1f}."
        )

        breakdown = {
            "subject_similarity": round(subject_similarity, 2),
            "interest_match": round(interest_match, 2),
            "preferred_subject_alignment": round(preferred_alignment_score, 2),
            "admission_fit": round(admission_fit, 2),
            "bac_eligibility": round(bac_eligibility, 2),
        }
        return {
            "program": program,
            "compatibility_score": round(max(0.0, min(compatibility_score, 100.0)), 2),
            "breakdown": breakdown,
            "explanation": explanation,
        }

    @staticmethod
    def _label_for_subject(subject_key: str) -> str:
        reverse = {
            "math": "Mathématiques",
            "science": "Sciences",
            "computer_science": "Informatique",
            "economics": "Économie",
            "languages": "Langues",
            "writing": "Expression écrite",
            "philosophy": "Philosophie",
            "social_sciences": "Sciences sociales",
            "arts": "Arts",
            "biology": "Biologie",
            "sport": "Sport",
        }
        return reverse.get(subject_key, subject_key)
