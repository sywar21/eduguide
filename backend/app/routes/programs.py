from __future__ import annotations

from flask import Blueprint, jsonify, request
from sqlalchemy import or_
from sqlalchemy.orm import joinedload, selectinload

from ..models import Domaine, Filiere, FiliereScore, Institution, Universite
from ..serializers import serialize_filiere

programs_bp = Blueprint("programs", __name__, url_prefix="/api/programs")


def base_query():
    return Filiere.query.options(
        joinedload(Filiere.institution).joinedload(Institution.gouvernorat),
        joinedload(Filiere.institution).joinedload(Institution.universite).joinedload(Universite.gouvernorat),
        joinedload(Filiere.domaine_rel),
        selectinload(Filiere.scores),
        selectinload(Filiere.specialites),
        selectinload(Filiere.conditions),
    )


@programs_bp.get("")
def list_programs():
    query = base_query()

    search = str(request.args.get("search", "")).strip()
    bac_type = str(request.args.get("bac_type", "")).strip()
    limit = request.args.get("limit")
    category = str(request.args.get("category", "")).strip()
    city = str(request.args.get("city", "")).strip()
    university = str(request.args.get("university", "")).strip()

    if search:
        like_value = f"%{search}%"
        query = query.join(Filiere.domaine_rel).join(Filiere.institution).filter(
            or_(
                Filiere.nom_fr.ilike(like_value),
                Filiere.nom_ar.ilike(like_value),
                Filiere.code_orientation.ilike(like_value),
                Domaine.nom_fr.ilike(like_value),
                Domaine.nom_ar.ilike(like_value),
                Institution.nom_fr.ilike(like_value),
                Institution.nom_ar.ilike(like_value),
            )
        )
    if bac_type:
        query = query.join(FiliereScore).filter((FiliereScore.section_bac_code == bac_type) | (FiliereScore.section.has(nom_fr=bac_type)))
    programs = query.order_by(Filiere.score_moyen.desc(), Filiere.code_orientation.asc()).all()
    serialized = [serialize_filiere(program, detailed=False) for program in programs]

    if category:
        serialized = [item for item in serialized if item["category"] == category]
    if city:
        serialized = [item for item in serialized if item["city"] == city]
    if university:
        serialized = [item for item in serialized if item["university"] == university]
    if limit:
        try:
            serialized = serialized[: max(1, int(limit))]
        except (TypeError, ValueError):
            pass

    return jsonify(serialized)


@programs_bp.get("/<int:program_id>")
def get_program(program_id: int):
    program = base_query().filter(Filiere.id == program_id).first_or_404()
    return jsonify(serialize_filiere(program, detailed=True))


@programs_bp.post("/compare")
def compare_programs():
    payload = request.get_json(silent=True) or {}
    program_ids = payload.get("program_ids", []) or []
    if len(program_ids) < 2:
        return jsonify({"message": "Choisissez au moins deux filières à comparer."}), 400

    programs = base_query().filter(Filiere.id.in_(program_ids)).all()
    mapping = {program.id: serialize_filiere(program, detailed=True) for program in programs}
    ordered = [mapping[program_id] for program_id in program_ids if program_id in mapping]
    return jsonify(ordered)
