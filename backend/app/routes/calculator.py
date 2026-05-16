from __future__ import annotations

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from sqlalchemy.orm import joinedload, selectinload

from ..extensions import db
from ..models import AnalyseOrientation, AnalyseRecommendation, Filiere, Institution, Universite
from ..serializers import serialize_filiere
from ..services.score_engine import compute_average, evaluate_formula, get_section_config, list_section_configs, normalize_bac_label, score_result_label, token_values

calculator_bp = Blueprint('calculator', __name__, url_prefix='/api/calculator')


@calculator_bp.get('/config')
def get_config():
    return jsonify({'sections': list_section_configs()})


@calculator_bp.post('/compute')
def compute_scores():
    payload = request.get_json(silent=True) or {}
    section = normalize_bac_label(payload.get('bac_section'))
    grades = payload.get('grades', {}) or {}
    if not section:
        return jsonify({'message': 'La section du bac est obligatoire.'}), 400

    config = get_section_config(section)
    average, subjects = compute_average(section, grades)
    values = token_values(section, grades, average)
    fg = values['FG']

    filieres = (
        Filiere.query.options(
            joinedload(Filiere.institution),
            joinedload(Filiere.institution).joinedload(Institution.universite).joinedload(Universite.gouvernorat),
            joinedload(Filiere.institution).joinedload(Institution.gouvernorat),
            selectinload(Filiere.scores),
        )
        .all()
    )

    results = []
    for filiere in filieres:
        serialized = serialize_filiere(filiere, detailed=True)
        if section not in serialized.get('bac_types', []):
            continue
        selected_row = next((row for row in serialized.get('score_rows', []) if row.get('label') == section), None)
        formula = (selected_row or {}).get('formula') or serialized.get('formula')
        estimated_score = evaluate_formula(formula, values)
        required_score = (selected_row or {}).get('score') or serialized.get('score_min') or 0
        delta = round(float(estimated_score or 0) - float(required_score or 0), 2)
        results.append({
            'program': serialized,
            'formula_used': formula,
            'estimated_score': round(float(estimated_score or 0), 2),
            'required_score': round(float(required_score or 0), 2),
            'delta': delta,
            'status_label': score_result_label(delta),
            'compatibility_score': round(max(0.0, min(100.0, 70 + delta * 2.5)), 2),
        })

    results.sort(key=lambda item: (item['delta'], item['compatibility_score'], -(item['required_score'] or 0)), reverse=True)
    top_results = results[:20]

    user_id = None
    try:
        verify_jwt_in_request(optional=True)
        identity = get_jwt_identity()
        user_id = int(identity) if identity else None
    except Exception:
        user_id = None

    assessment_payload = None
    if user_id:
        assessment = AnalyseOrientation(
            utilisateur_id=user_id,
            bac_section=section,
            moyenne_generale=average,
            score_estime=fg,
            profil_dominant='Calcul de score',
            questionnaire={'bac_section': section, 'grades': grades},
            resume={'selected_bac': section, 'fg': fg, 'section': section},
        )
        db.session.add(assessment)
        db.session.flush()
        for rank, item in enumerate(top_results[:5], start=1):
            db.session.add(
                AnalyseRecommendation(
                    analyse_id=assessment.id,
                    programme_id=item['program']['id'],
                    compatibility_score=item['compatibility_score'],
                    breakdown={
                        'estimated_score': item['estimated_score'],
                        'required_score': item['required_score'],
                        'delta': item['delta'],
                    },
                    explanation=[
                        f"Formule utilisée : {item['formula_used'] or 'FG'}",
                        f"Score estimé : {item['estimated_score']}",
                        f"Seuil observé : {item['required_score']}",
                    ],
                    rank_position=rank,
                )
            )
        db.session.commit()
        assessment_payload = assessment.to_dict(include_recommendations=False)

    return jsonify({
        'section': section,
        'average': average,
        'fg': fg,
        'subjects': subjects,
        'results': top_results,
        'assessment': assessment_payload,
        'display_groups': {
            'common': config.get('common', []),
            'specific': config.get('specific', []),
            'optional': config.get('optional'),
        },
    })
