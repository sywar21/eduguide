from __future__ import annotations

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from sqlalchemy.orm import joinedload

from ..extensions import db
from ..models import Filiere, ProgrammeReview, Utilisateur

reviews_bp = Blueprint("reviews", __name__, url_prefix="/api/programs")


def _program_review_summary(program_id: int) -> dict:
    reviews = ProgrammeReview.query.options(joinedload(ProgrammeReview.utilisateur)).filter_by(programme_id=program_id).order_by(ProgrammeReview.created_at.desc()).all()
    count = len(reviews)
    average = round(sum(review.rating for review in reviews) / count, 1) if count else 0
    return {
        "average_rating": average,
        "reviews_count": count,
        "reviews": [review.to_dict() for review in reviews],
    }


@reviews_bp.get("/<int:program_id>/reviews")
def list_reviews(program_id: int):
    Filiere.query.get_or_404(program_id)
    return jsonify(_program_review_summary(program_id))


@reviews_bp.post("/<int:program_id>/reviews")
@jwt_required()
def create_or_update_review(program_id: int):
    Filiere.query.get_or_404(program_id)
    user_id = int(get_jwt_identity())
    user = Utilisateur.query.get_or_404(user_id)
    payload = request.get_json(silent=True) or {}

    try:
        rating = int(payload.get("rating", 0))
    except (TypeError, ValueError):
        return jsonify({"message": "La note doit être un nombre entre 1 et 5."}), 400

    comment = str(payload.get("comment", "")).strip()

    if rating < 1 or rating > 5:
        return jsonify({"message": "La note doit être comprise entre 1 et 5."}), 400
    if len(comment) < 8:
        return jsonify({"message": "Veuillez écrire un commentaire un peu plus détaillé."}), 400

    review = ProgrammeReview.query.filter_by(programme_id=program_id, utilisateur_id=user.id).first()
    if review:
        review.rating = rating
        review.comment = comment
    else:
        review = ProgrammeReview(programme_id=program_id, utilisateur_id=user.id, rating=rating, comment=comment)
        db.session.add(review)

    db.session.commit()
    return jsonify({
        "message": "Votre avis a été enregistré.",
        "review": review.to_dict(),
        **_program_review_summary(program_id),
    }), 201

@reviews_bp.delete("/<int:program_id>/reviews/me")
@jwt_required()
def delete_my_review(program_id: int):
    Filiere.query.get_or_404(program_id)
    user_id = int(get_jwt_identity())
    review = ProgrammeReview.query.filter_by(programme_id=program_id, utilisateur_id=user_id).first()

    if not review:
        return jsonify({"message": "Aucun avis à supprimer pour cette filière."}), 404

    db.session.delete(review)
    db.session.commit()

    return jsonify({
        "message": "Votre avis a été supprimé.",
        **_program_review_summary(program_id),
    })

