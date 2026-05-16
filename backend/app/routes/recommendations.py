from __future__ import annotations

from typing import Any

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from sqlalchemy.orm import joinedload, selectinload

from ..ai.recommender import RecommendationEngine
from ..extensions import db
from ..models import AnalyseOrientation, AnalyseRecommendation, Filiere, Institution, Universite
from ..serializers import serialize_filiere

recommendations_bp = Blueprint("recommendations", __name__, url_prefix="/api/recommendations")

REQUIRED_FIELDS = [
    "bac_type",
    "overall_average",
    "math_grade",
    "science_grade",
    "computer_science_grade",
    "economics_grade",
    "languages_grade",
    "writing_grade",
    "philosophy_grade",
    "social_sciences_grade",
    "arts_grade",
    "biology_grade",
    "sport_grade",
]


@recommendations_bp.post("/analyze")
@jwt_required()
def analyze_profile():
    payload = request.get_json(silent=True) or {}
    error = validate_questionnaire(payload)
    if error:
        return jsonify({"message": error}), 400

    filieres = (
        Filiere.query.options(
            joinedload(Filiere.institution),
            joinedload(Filiere.institution).joinedload(Institution.universite).joinedload(Universite.gouvernorat),
            joinedload(Filiere.institution).joinedload(Institution.gouvernorat),
            selectinload(Filiere.scores),
        )
        .all()
    )
    programs = [serialize_filiere(filiere, detailed=True) for filiere in filieres]
    engine = RecommendationEngine(programs)
    result = engine.analyze(payload, top_n=5)

    assessment = AnalyseOrientation(
        utilisateur_id=int(get_jwt_identity()),
        bac_section=str(payload["bac_type"]),
        moyenne_generale=float(payload["overall_average"]),
        score_estime=result.summary.get("estimated_admission_score"),
        profil_dominant=result.dominant_profile,
        questionnaire=payload,
        resume=result.summary,
    )
    db.session.add(assessment)
    db.session.flush()

    serialized_recommendations = []
    filiere_map = {filiere.id: filiere for filiere in filieres}

    for rank, recommendation in enumerate(result.recommendations, start=1):
        program = recommendation["program"]
        record = AnalyseRecommendation(
            analyse_id=assessment.id,
            programme_id=program["id"],
            compatibility_score=recommendation["compatibility_score"],
            breakdown=recommendation["breakdown"],
            explanation=recommendation["explanation"],
            rank_position=rank,
        )
        db.session.add(record)
        serialized_recommendations.append(
            {
                "program": serialize_filiere(filiere_map[program["id"]], detailed=True),
                "compatibility_score": recommendation["compatibility_score"],
                "breakdown": recommendation["breakdown"],
                "explanation": recommendation["explanation"],
                "rank_position": rank,
            }
        )

    db.session.commit()

    return jsonify(
        {
            "assessment": assessment.to_dict(include_recommendations=False),
            "summary": result.summary,
            "recommendations": serialized_recommendations,
        }
    )


def validate_questionnaire(payload: dict[str, Any]) -> str | None:
    for field in REQUIRED_FIELDS:
        if field not in payload:
            return f"Le champ '{field}' est obligatoire."

    for numeric_field in REQUIRED_FIELDS[1:]:
        try:
            value = float(payload.get(numeric_field, 0))
        except (TypeError, ValueError):
            return f"Le champ '{numeric_field}' doit être numérique."
        if value < 0 or value > 20:
            return f"Le champ '{numeric_field}' doit être compris entre 0 et 20."

    if not str(payload.get("bac_type", "")).strip():
        return "La section du baccalauréat est obligatoire."

    preferred_subjects = payload.get("preferred_subjects", []) or []
    interests = payload.get("interests", []) or []
    if not isinstance(preferred_subjects, list) or not isinstance(interests, list):
        return "Les matières préférées et les centres d'intérêt doivent être des listes."

    return None
