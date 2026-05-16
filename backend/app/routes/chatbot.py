from __future__ import annotations

import uuid

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from sqlalchemy.orm import joinedload, selectinload

from ..extensions import db
from ..models import Filiere, Institution, MessageChatbot, Universite
from ..serializers import serialize_filiere
from ..services.chatbot_engine import build_chatbot_response
from ..services.score_engine import normalize_bac_label

chatbot_bp = Blueprint('chatbot', __name__, url_prefix='/api/chatbot')


@chatbot_bp.post('/message')
def chatbot_message():
    payload = request.get_json(silent=True) or {}
    message = str(payload.get('message', '')).strip()
    section = normalize_bac_label(payload.get('bac_section'))
    interest = str(payload.get('interest', '')).strip()
    session_id = str(payload.get('session_id') or uuid.uuid4())
    try:
        score = float(payload.get('score', 0) or 0)
    except (TypeError, ValueError):
        score = 0.0

    if not message:
        return jsonify({'message': 'Le message est obligatoire.'}), 400
    if not section:
        return jsonify({'message': 'La section du bac est obligatoire.'}), 400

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
    answer = build_chatbot_response(message=message, bac_section=section, score=score, interest=interest, programs=programs)

    user_id = None
    try:
        verify_jwt_in_request(optional=True)
        identity = get_jwt_identity()
        user_id = int(identity) if identity else None
    except Exception:
        user_id = None

    if user_id:
        db.session.add(MessageChatbot(utilisateur_id=user_id, session_id=session_id, role='user', contenu=message))
        db.session.add(MessageChatbot(utilisateur_id=user_id, session_id=session_id, role='bot', contenu=answer))
        db.session.commit()

    return jsonify({'session_id': session_id, 'answer': answer})
