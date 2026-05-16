from __future__ import annotations

from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required

from ..extensions import db
from ..models import BacSection, Gouvernorat, Utilisateur

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def split_full_name(full_name: str) -> tuple[str, str]:
    parts = [chunk for chunk in full_name.split() if chunk]
    if not parts:
        return "", ""
    if len(parts) == 1:
        return parts[0], parts[0]
    return parts[0], " ".join(parts[1:])


@auth_bp.post("/register")
def register():
    payload = request.get_json(silent=True) or {}
    full_name = str(payload.get("full_name", "")).strip()
    email = str(payload.get("email", "")).strip().lower()
    password = str(payload.get("password", ""))
    serie = str(payload.get("serie") or payload.get("section_bac_code") or "").strip() or None
    gouvernorat = str(payload.get("gouvernorat") or payload.get("gouvernorat_id") or "").strip() or None

    if not full_name or not email or not password:
        return jsonify({"message": "Nom complet, email et mot de passe sont obligatoires."}), 400
    if len(password) < 6:
        return jsonify({"message": "Le mot de passe doit contenir au moins 6 caractères."}), 400
    if Utilisateur.query.filter_by(email=email).first():
        return jsonify({"message": "Cet email est déjà utilisé."}), 409

    prenom, nom = split_full_name(full_name)
    if not prenom or not nom:
        return jsonify({"message": "Veuillez saisir un nom complet valide."}), 400

    score_bac = payload.get("score_bac")
    if score_bac in ("", None):
        score_bac = None
    else:
        try:
            score_bac = float(score_bac)
        except (TypeError, ValueError):
            return jsonify({"message": "Le score du bac doit être numérique."}), 400

    section = None
    if serie:
        section = BacSection.query.filter((BacSection.code == serie) | (BacSection.nom_fr == serie) | (BacSection.nom_ar == serie)).first()
    gov = None
    if gouvernorat:
        gov = Gouvernorat.query.filter((Gouvernorat.id == gouvernorat) | (Gouvernorat.nom_fr == gouvernorat) | (Gouvernorat.nom_ar == gouvernorat) | (Gouvernorat.code == gouvernorat)).first()

    user = Utilisateur(
        prenom=prenom,
        nom=nom,
        email=email,
        section_bac_code=section.code if section else None,
        score_bac=score_bac,
        gouvernorat_id=gov.id if gov else None,
        role="etudiant",
    )
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    token = create_access_token(identity=str(user.id))
    return (
        jsonify({"message": "Compte créé avec succès.", "token": token, "user": user.to_dict()}),
        201,
    )


@auth_bp.post("/login")
def login():
    payload = request.get_json(silent=True) or {}
    email = str(payload.get("email", "")).strip().lower()
    password = str(payload.get("password", ""))

    user = Utilisateur.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"message": "Email ou mot de passe incorrect."}), 401

    token = create_access_token(identity=str(user.id))
    return jsonify({"message": "Connexion réussie.", "token": token, "user": user.to_dict()})


@auth_bp.get("/me")
@jwt_required()
def me():
    user = Utilisateur.query.get_or_404(int(get_jwt_identity()))
    return jsonify(user.to_dict())
