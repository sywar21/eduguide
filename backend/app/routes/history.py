from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from sqlalchemy.orm import joinedload, selectinload

from ..extensions import db
from ..models import AnalyseOrientation, AnalyseRecommendation, Filiere, Institution, Universite

history_bp = Blueprint("history", __name__, url_prefix="/api/history")


@history_bp.get("")
@jwt_required()
def list_history():
    assessments = (
        AnalyseOrientation.query.options(
            selectinload(AnalyseOrientation.recommandations)
            .joinedload(AnalyseRecommendation.filiere)
            .joinedload(Filiere.institution),
            selectinload(AnalyseOrientation.recommandations)
            .joinedload(AnalyseRecommendation.filiere)
            .joinedload(Filiere.institution)
            .joinedload(Institution.universite)
            .joinedload(Universite.gouvernorat),
            selectinload(AnalyseOrientation.recommandations)
            .joinedload(AnalyseRecommendation.filiere)
            .selectinload(Filiere.scores),
        )
        .filter_by(utilisateur_id=int(get_jwt_identity()))
        .order_by(AnalyseOrientation.created_at.desc())
        .all()
    )
    return jsonify([assessment.to_dict(include_recommendations=True) for assessment in assessments])


@history_bp.get("/<int:assessment_id>")
@jwt_required()
def get_history_item(assessment_id: int):
    assessment = AnalyseOrientation.query.filter_by(
        id=assessment_id, utilisateur_id=int(get_jwt_identity())
    ).first_or_404()
    return jsonify(assessment.to_dict(include_recommendations=True))


@history_bp.delete("/<int:assessment_id>")
@jwt_required()
def delete_history_item(assessment_id: int):
    assessment = AnalyseOrientation.query.filter_by(
        id=assessment_id, utilisateur_id=int(get_jwt_identity())
    ).first_or_404()
    db.session.delete(assessment)
    db.session.commit()
    return jsonify({"message": "Historique supprimé avec succès."})
