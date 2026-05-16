from __future__ import annotations

from flask import Blueprint, jsonify
from sqlalchemy import func
from sqlalchemy.orm import joinedload, selectinload

from ..models import BacSection, Filiere, FiliereScore, Gouvernorat, Institution, Universite
from ..serializers import display_category, infer_interest_tags, serialize_filiere

meta_bp = Blueprint("meta", __name__, url_prefix="/api/meta")

PREFERRED_SUBJECTS = [
    "Mathématiques",
    "Sciences",
    "Informatique",
    "Économie",
    "Langues",
    "Expression écrite",
    "Philosophie",
    "Sciences sociales",
    "Arts",
    "Biologie",
    "Sport",
]


@meta_bp.get("/options")
def options():
    filieres = (
        Filiere.query.options(joinedload(Filiere.institution).joinedload(Institution.universite).joinedload(Universite.gouvernorat), selectinload(Filiere.scores))
        .all()
    )
    categories = sorted({display_category(filiere) for filiere in filieres if display_category(filiere)})
    cities = sorted({serialize_filiere(filiere)["city"] for filiere in filieres if serialize_filiere(filiere)["city"]})
    universities = sorted({filiere.university_name for filiere in filieres if filiere.university_name})
    interests = sorted({tag for filiere in filieres for tag in infer_interest_tags(filiere) if tag})
    bac_types = [section.nom_fr for section in BacSection.query.order_by(BacSection.nom_fr.asc()).all()]

    return jsonify(
        {
            "categories": categories,
            "cities": cities,
            "universities": universities,
            "bac_types": bac_types,
            "interests": interests,
            "preferred_subjects": PREFERRED_SUBJECTS,
        }
    )


@meta_bp.get("/stats")
def stats():
    return jsonify(
        {
            "programs": Filiere.query.count(),
            "institutions": Institution.query.count(),
            "universities": Universite.query.count(),
            "governorates": Gouvernorat.query.count(),
            "bac_sections": BacSection.query.count(),
            "score_rows": FiliereScore.query.count(),
        }
    )
