from __future__ import annotations

from datetime import datetime
from typing import Any

import bcrypt
from sqlalchemy import func, select
from sqlalchemy.orm import column_property
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db
from .text_utils import (
    clean_institution_label,
    infer_city_name,
    infer_university_name,
    is_generic_title,
    normalize_space,
    recover_title_from_fragments,
)


class CreatedAtMixin:
    created_at = db.Column(db.DateTime, nullable=False, server_default=func.now())


class TimestampMixin(CreatedAtMixin):
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        server_default=func.now(),
        onupdate=datetime.utcnow,
    )


class Gouvernorat(db.Model):
    __tablename__ = "gouvernorats"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(3), nullable=False, unique=True)
    nom_fr = db.Column(db.String(60), nullable=False, unique=True)
    nom_ar = db.Column(db.String(60), nullable=False, unique=True)
    region_fr = db.Column(db.String(60), nullable=False)

    universites = db.relationship("Universite", back_populates="gouvernorat")
    institutions = db.relationship("Institution", back_populates="gouvernorat")
    utilisateurs = db.relationship("Utilisateur", back_populates="gouvernorat_rel")

    @property
    def nom(self) -> str:
        return self.nom_fr

    @property
    def region(self) -> str:
        return self.region_fr


class Universite(db.Model):
    __tablename__ = "universites"

    id = db.Column(db.Integer, primary_key=True)
    nom_ar = db.Column(db.String(200), nullable=False, unique=True)
    nom_fr = db.Column(db.String(200))
    sigle = db.Column(db.String(20))
    gouvernorat_id = db.Column(db.Integer, db.ForeignKey("gouvernorats.id"))
    type = db.Column(db.String(20), nullable=False, default="publique")
    site_web = db.Column(db.String(255))

    gouvernorat = db.relationship("Gouvernorat", back_populates="universites")
    institutions = db.relationship("Institution", back_populates="universite")
    filieres = db.relationship(
        "Filiere",
        secondary="institutions",
        primaryjoin="Universite.id == Institution.universite_id",
        secondaryjoin="Institution.id == Filiere.institution_id",
        viewonly=True,
        lazy="selectin",
    )

    @property
    def nom(self) -> str:
        return normalize_space(self.nom_fr) or normalize_space(self.nom_ar) or "Université non précisée"


class Domaine(db.Model):
    __tablename__ = "domaines"

    id = db.Column(db.Integer, primary_key=True)
    nom_ar = db.Column(db.String(255), nullable=False, unique=True)
    nom_fr = db.Column(db.String(255))

    programmes = db.relationship("Filiere", back_populates="domaine_rel")

    @property
    def nom(self) -> str:
        return normalize_space(self.nom_fr) or normalize_space(self.nom_ar) or "Domaine"


class Institution(db.Model):
    __tablename__ = "institutions"

    id = db.Column(db.Integer, primary_key=True)
    nom_ar = db.Column(db.String(255), nullable=False)
    nom_fr = db.Column(db.String(255))
    universite_id = db.Column(db.Integer, db.ForeignKey("universites.id"), nullable=False)
    gouvernorat_id = db.Column(db.Integer, db.ForeignKey("gouvernorats.id"))
    type_institution = db.Column(db.String(30), nullable=False, default="autre")
    ville_ar = db.Column(db.String(80))
    adresse = db.Column(db.String(255))
    site_web = db.Column(db.String(255))

    universite = db.relationship("Universite", back_populates="institutions")
    gouvernorat = db.relationship("Gouvernorat", back_populates="institutions")
    filieres = db.relationship("Filiere", back_populates="institution")

    @property
    def nom(self) -> str:
        return normalize_space(self.nom_fr) or normalize_space(self.nom_ar) or "Institution non précisée"

    @property
    def type(self) -> str:
        return self.type_institution


class BacSection(db.Model):
    __tablename__ = "sections_bac"

    code = db.Column(db.String(10), primary_key=True)
    nom_ar = db.Column(db.String(80), nullable=False, unique=True)
    nom_fr = db.Column(db.String(120), nullable=False, unique=True)

    scores = db.relationship("FiliereScore", back_populates="section")
    utilisateurs = db.relationship("Utilisateur", back_populates="section_bac")

    @property
    def id(self) -> str:
        return self.code

    def to_dict(self) -> dict[str, str | None]:
        return {
            "id": self.code,
            "code": self.code,
            "label": self.nom_fr,
            "label_ar": self.nom_ar,
        }


class Filiere(db.Model):
    __tablename__ = "programmes"

    id = db.Column(db.Integer, primary_key=True)
    code_orientation = db.Column(db.String(10), nullable=False, unique=True, index=True)
    nom_ar = db.Column(db.String(255), nullable=False)
    nom_fr = db.Column(db.String(255))
    domaine_id = db.Column(db.Integer, db.ForeignKey("domaines.id"), nullable=False)
    institution_id = db.Column(db.Integer, db.ForeignKey("institutions.id"), nullable=False)
    duree_annees = db.Column(db.SmallInteger)
    duree_label_ar = db.Column(db.String(80))
    niveau = db.Column(db.String(20), nullable=False)
    langue_enseignement = db.Column(db.String(40))
    capacite_totale = db.Column(db.Integer)
    source_page = db.Column(db.SmallInteger)

    domaine_rel = db.relationship("Domaine", back_populates="programmes")
    institution = db.relationship("Institution", back_populates="filieres")
    scores = db.relationship(
        "FiliereScore",
        back_populates="filiere",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    specialites = db.relationship(
        "ProgrammeSpecialite",
        back_populates="programme",
        cascade="all, delete-orphan",
        order_by="ProgrammeSpecialite.ordre",
        lazy="selectin",
    )
    conditions = db.relationship(
        "ProgrammeCondition",
        back_populates="programme",
        cascade="all, delete-orphan",
        order_by="ProgrammeCondition.ordre",
        lazy="selectin",
    )
    analysis_recommendations = db.relationship("AnalyseRecommendation", back_populates="filiere")
    candidatures = db.relationship("Candidature", back_populates="filiere")
    reviews = db.relationship(
        "ProgrammeReview",
        back_populates="programme",
        cascade="all, delete-orphan",
        order_by="desc(ProgrammeReview.created_at)",
        lazy="selectin",
    )


    @property
    def universite(self) -> Universite | None:
        return self.institution.universite if self.institution else None

    @property
    def titre(self) -> str | None:
        return self.nom_fr

    @property
    def titre_ar(self) -> str | None:
        return self.nom_ar

    @property
    def domaine(self) -> str:
        return self.domaine_rel.nom_fr if self.domaine_rel and self.domaine_rel.nom_fr else (self.domaine_rel.nom_ar if self.domaine_rel else "Domaine")

    @property
    def domaine_ar(self) -> str | None:
        return self.domaine_rel.nom_ar if self.domaine_rel else None

    @property
    def type_formation(self) -> str:
        labels = {
            "licence": "Licence",
            "bachelor": "Bachelor",
            "preparatoire": "Cycle préparatoire",
        }
        return labels.get(self.niveau, self.niveau or "Formation")

    @property
    def description(self) -> str:
        return self.short_description

    @property
    def description_longue(self) -> str:
        parts: list[str] = []
        if self.specialites:
            vals = [normalize_space(item.specialite_fr) or normalize_space(item.specialite_ar) for item in self.specialites]
            vals = [v for v in vals if v]
            if vals:
                parts.append("Spécialités: " + ", ".join(vals[:8]))
        if self.conditions:
            vals = [normalize_space(item.condition_ar) for item in self.conditions]
            vals = [v for v in vals if v]
            if vals:
                parts.append("Conditions: " + " ; ".join(vals[:8]))
        return " ".join(parts) or self.short_description

    @property
    def debouches(self) -> list[str]:
        return []

    @property
    def matieres(self) -> list[str]:
        return []

    @property
    def capacite(self) -> int | None:
        return self.capacite_totale

    @property
    def duree(self) -> int:
        return int(self.duree_annees or 3)

    @property
    def langue(self) -> str:
        return normalize_space(self.langue_enseignement) or "Arabe / Français"

    @property
    def bac_requis(self) -> str:
        labels = [score.bac_section_fr for score in self.scores if score.bac_section_fr]
        return ", ".join(dict.fromkeys(labels))

    @property
    def icon(self) -> str:
        return "🎓"

    @property
    def couleur_classe(self) -> str:
        return "ct-def"

    @property
    def statut(self) -> str:
        return "active"

    @property
    def governorate_name(self) -> str:
        fallback = None
        if self.institution and self.institution.gouvernorat:
            fallback = self.institution.gouvernorat.nom_fr
        elif self.universite and self.universite.gouvernorat:
            fallback = self.universite.gouvernorat.nom_fr
        return infer_city_name(self.institution_name, self.university_name, self.institution.ville_ar if self.institution else None, fallback=fallback)

    @property
    def institution_name(self) -> str:
        if self.institution:
            return clean_institution_label(self.institution.nom)
        return "Institution non précisée"

    @property
    def university_name(self) -> str:
        fallback = self.universite.nom if self.universite else None
        source = self.institution.nom if self.institution else None
        return infer_university_name(source, fallback=fallback)

    @property
    def display_title(self) -> str:
        candidates = [self.nom_fr, self.nom_ar]
        candidates.extend(normalize_space(item.specialite_fr) or normalize_space(item.specialite_ar) for item in self.specialites[:2])
        for candidate in candidates:
            value = normalize_space(candidate)
            if value and not is_generic_title(value):
                return value
        recovered = recover_title_from_fragments(self.nom_fr, self.nom_ar, self.description_longue)
        if recovered:
            return recovered
        return f"Programme {self.code_orientation}"

    @property
    def short_description(self) -> str:
        if self.specialites:
            vals = [normalize_space(item.specialite_fr) or normalize_space(item.specialite_ar) for item in self.specialites]
            vals = [v for v in vals if v]
            if vals:
                return "Parcours avec spécialités: " + ", ".join(vals[:4]) + "."
        if self.conditions:
            vals = [normalize_space(item.condition_ar) for item in self.conditions]
            vals = [v for v in vals if v]
            if vals:
                return "Conditions d'accès: " + " ; ".join(vals[:3]) + "."
        return f"{self.type_formation} universitaire importée depuis le guide officiel 2025."


class ProgrammeSpecialite(db.Model):
    __tablename__ = "programme_specialites"

    programme_id = db.Column(db.Integer, db.ForeignKey("programmes.id", ondelete="CASCADE"), primary_key=True)
    ordre = db.Column(db.SmallInteger, primary_key=True)
    specialite_ar = db.Column(db.String(255), nullable=False)
    specialite_fr = db.Column(db.String(255))

    programme = db.relationship("Filiere", back_populates="specialites")


class ProgrammeCondition(db.Model):
    __tablename__ = "programme_conditions"

    programme_id = db.Column(db.Integer, db.ForeignKey("programmes.id", ondelete="CASCADE"), primary_key=True)
    ordre = db.Column(db.SmallInteger, primary_key=True)
    condition_ar = db.Column(db.String(255), nullable=False)

    programme = db.relationship("Filiere", back_populates="conditions")


class FiliereScore(db.Model):
    __tablename__ = "admission_scores"

    programme_id = db.Column(db.Integer, db.ForeignKey("programmes.id", ondelete="CASCADE"), primary_key=True)
    section_bac_code = db.Column(db.String(10), db.ForeignKey("sections_bac.code"), primary_key=True)
    formule_calcul = db.Column(db.String(255))
    formule_calcul_brute = db.Column(db.String(255))
    score_dernier_admis = db.Column(db.Numeric(6, 2))
    capacite_section = db.Column(db.Integer)
    source_page = db.Column(db.SmallInteger)

    filiere = db.relationship("Filiere", back_populates="scores")
    section = db.relationship("BacSection", back_populates="scores")

    @property
    def filiere_id(self) -> int:
        return self.programme_id

    @property
    def bac_section_fr(self) -> str:
        return self.section.nom_fr if self.section else self.section_bac_code

    @property
    def bac_section_ar(self) -> str | None:
        return self.section.nom_ar if self.section else None

    def to_dict(self) -> dict[str, Any]:
        return {
            "code": self.section_bac_code,
            "label": self.bac_section_fr,
            "label_ar": self.bac_section_ar,
            "score": float(self.score_dernier_admis) if self.score_dernier_admis is not None else None,
            "capacity": self.capacite_section,
            "formula": self.formule_calcul,
        }


class Utilisateur(db.Model, CreatedAtMixin):
    __tablename__ = "utilisateurs"

    id = db.Column(db.Integer, primary_key=True)
    prenom = db.Column(db.String(80), nullable=False)
    nom = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(190), nullable=False, unique=True, index=True)
    mot_de_passe_hash = db.Column(db.String(255), nullable=False)
    section_bac_code = db.Column(db.String(10), db.ForeignKey("sections_bac.code"))
    score_bac = db.Column(db.Numeric(6, 2))
    gouvernorat_id = db.Column(db.Integer, db.ForeignKey("gouvernorats.id"))
    role = db.Column(db.String(20), default="etudiant")

    section_bac = db.relationship("BacSection", back_populates="utilisateurs")
    gouvernorat_rel = db.relationship("Gouvernorat", back_populates="utilisateurs")
    candidatures = db.relationship("Candidature", back_populates="utilisateur", cascade="all, delete-orphan")
    reviews = db.relationship("ProgrammeReview", back_populates="utilisateur", cascade="all, delete-orphan")
    analyses = db.relationship(
        "AnalyseOrientation",
        back_populates="utilisateur",
        cascade="all, delete-orphan",
        order_by="desc(AnalyseOrientation.created_at)",
    )

    @property
    def full_name(self) -> str:
        return f"{self.prenom} {self.nom}".strip()

    @property
    def serie(self) -> str | None:
        return self.section_bac.nom_fr if self.section_bac else None

    @property
    def gouvernorat(self) -> str | None:
        return self.gouvernorat_rel.nom_fr if self.gouvernorat_rel else None

    @property
    def mot_de_passe(self) -> str:
        return self.mot_de_passe_hash

    @mot_de_passe.setter
    def mot_de_passe(self, value: str) -> None:
        self.mot_de_passe_hash = value

    def set_password(self, password: str) -> None:
        self.mot_de_passe_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        stored = self.mot_de_passe_hash or ""
        if stored.startswith(("$2y$", "$2a$", "$2b$")):
            bcrypt_hash = stored.replace("$2y$", "$2b$", 1).encode("utf-8")
            return bcrypt.checkpw(password.encode("utf-8"), bcrypt_hash)
        return check_password_hash(stored, password)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "full_name": self.full_name,
            "first_name": self.prenom,
            "last_name": self.nom,
            "email": self.email,
            "serie": self.serie,
            "section_bac_code": self.section_bac_code,
            "score_bac": float(self.score_bac) if self.score_bac is not None else None,
            "gouvernorat": self.gouvernorat,
            "gouvernorat_id": self.gouvernorat_id,
            "role": self.role,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Candidature(db.Model, CreatedAtMixin):
    __tablename__ = "candidatures"

    id = db.Column(db.Integer, primary_key=True)
    utilisateur_id = db.Column(db.Integer, db.ForeignKey("utilisateurs.id", ondelete="CASCADE"), nullable=False)
    programme_id = db.Column(db.Integer, db.ForeignKey("programmes.id", ondelete="CASCADE"), nullable=False)
    note = db.Column(db.Text)

    utilisateur = db.relationship("Utilisateur", back_populates="candidatures")
    filiere = db.relationship("Filiere", back_populates="candidatures")

    @property
    def filiere_id(self) -> int:
        return self.programme_id


class ProgrammeReview(db.Model, TimestampMixin):
    __tablename__ = "programme_reviews"

    id = db.Column(db.Integer, primary_key=True)
    programme_id = db.Column(db.Integer, db.ForeignKey("programmes.id", ondelete="CASCADE"), nullable=False, index=True)
    utilisateur_id = db.Column(db.Integer, db.ForeignKey("utilisateurs.id", ondelete="CASCADE"), nullable=False, index=True)
    rating = db.Column(db.SmallInteger, nullable=False)
    comment = db.Column(db.Text, nullable=False)

    programme = db.relationship("Filiere", back_populates="reviews")
    utilisateur = db.relationship("Utilisateur", back_populates="reviews")

    __table_args__ = (
        db.UniqueConstraint("programme_id", "utilisateur_id", name="uq_programme_review_user"),
    )

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "program_id": self.programme_id,
            "user_id": self.utilisateur_id,
            "rating": int(self.rating),
            "comment": self.comment,
            "author_name": self.utilisateur.full_name if self.utilisateur else "Étudiant",
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class MessageChatbot(db.Model, CreatedAtMixin):
    __tablename__ = "messages_chatbot"

    id = db.Column(db.Integer, primary_key=True)
    utilisateur_id = db.Column(db.Integer, db.ForeignKey("utilisateurs.id", ondelete="SET NULL"))
    session_id = db.Column(db.String(80), nullable=False)
    role = db.Column(db.String(10), nullable=False)
    contenu = db.Column(db.Text, nullable=False)


class AnalyseOrientation(db.Model, TimestampMixin):
    __tablename__ = "analyses_orientation"

    id = db.Column(db.Integer, primary_key=True)
    utilisateur_id = db.Column(db.Integer, db.ForeignKey("utilisateurs.id", ondelete="CASCADE"), nullable=False, index=True)
    bac_section = db.Column(db.String(100), nullable=False)
    moyenne_generale = db.Column(db.Float, nullable=False)
    score_estime = db.Column(db.Float)
    profil_dominant = db.Column(db.String(100), nullable=False)
    questionnaire = db.Column(db.JSON, nullable=False, default=dict)
    resume = db.Column(db.JSON, nullable=False, default=dict)

    utilisateur = db.relationship("Utilisateur", back_populates="analyses")
    recommandations = db.relationship(
        "AnalyseRecommendation",
        back_populates="analyse",
        cascade="all, delete-orphan",
        order_by="AnalyseRecommendation.rank_position",
    )

    def to_dict(self, include_recommendations: bool = False) -> dict[str, Any]:
        payload = {
            "id": self.id,
            "user_id": self.utilisateur_id,
            "bac_section": self.bac_section,
            "overall_average": self.moyenne_generale,
            "estimated_admission_score": self.score_estime,
            "dominant_profile": self.profil_dominant,
            "questionnaire": self.questionnaire,
            "summary": self.resume,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_recommendations:
            payload["recommendations"] = [
                recommendation.to_dict(include_program=True)
                for recommendation in self.recommandations
            ]
        return payload


class AnalyseRecommendation(db.Model):
    __tablename__ = "analyses_recommandations"

    id = db.Column(db.Integer, primary_key=True)
    analyse_id = db.Column(db.Integer, db.ForeignKey("analyses_orientation.id", ondelete="CASCADE"), nullable=False, index=True)
    programme_id = db.Column(db.Integer, db.ForeignKey("programmes.id", ondelete="CASCADE"), nullable=False, index=True)
    compatibility_score = db.Column(db.Float, nullable=False)
    breakdown = db.Column(db.JSON, nullable=False, default=dict)
    explanation = db.Column(db.JSON, nullable=False, default=list)
    rank_position = db.Column(db.Integer, nullable=False)

    analyse = db.relationship("AnalyseOrientation", back_populates="recommandations")
    filiere = db.relationship("Filiere", back_populates="analysis_recommendations")

    @property
    def filiere_id(self) -> int:
        return self.programme_id

    def to_dict(self, include_program: bool = False) -> dict[str, Any]:
        payload = {
            "id": self.id,
            "assessment_id": self.analyse_id,
            "program_id": self.programme_id,
            "compatibility_score": round(float(self.compatibility_score), 2),
            "breakdown": self.breakdown,
            "explanation": self.explanation,
            "rank_position": self.rank_position,
        }
        if include_program:
            from .serializers import serialize_filiere

            payload["program"] = serialize_filiere(self.filiere, detailed=True)
        return payload


Filiere.score_min = column_property(
    select(func.min(FiliereScore.score_dernier_admis))
    .where(FiliereScore.programme_id == Filiere.id)
    .correlate_except(FiliereScore)
    .scalar_subquery()
)
Filiere.score_moyen = column_property(
    select(func.avg(FiliereScore.score_dernier_admis))
    .where(FiliereScore.programme_id == Filiere.id)
    .correlate_except(FiliereScore)
    .scalar_subquery()
)
Filiere.score_max = column_property(
    select(func.max(FiliereScore.score_dernier_admis))
    .where(FiliereScore.programme_id == Filiere.id)
    .correlate_except(FiliereScore)
    .scalar_subquery()
)
Filiere.formule_calcul = column_property(
    select(func.min(FiliereScore.formule_calcul))
    .where(FiliereScore.programme_id == Filiere.id)
    .correlate_except(FiliereScore)
    .scalar_subquery()
)
