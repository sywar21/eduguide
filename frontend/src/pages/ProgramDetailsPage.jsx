import { useEffect, useMemo, useState } from 'react';
import { Link, useParams } from 'react-router-dom';

import { api } from '../api/client';
import Loader from '../components/Loader';
import { useAuth } from '../context/AuthContext';

const STAR_VALUES = [1, 2, 3, 4, 5];

const renderStars = (value) => STAR_VALUES.map((star) => (star <= Math.round(value || 0) ? '★' : '☆')).join('');

const formatDate = (value) => {
  if (!value) return '';
  try {
    return new Date(value).toLocaleDateString('fr-FR');
  } catch {
    return '';
  }
};

const ProgramDetailsPage = () => {
  const { programId } = useParams();
  const { user, isAuthenticated } = useAuth();
  const [program, setProgram] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [reviewsData, setReviewsData] = useState({ average_rating: 0, reviews_count: 0, reviews: [] });
  const [reviewsLoading, setReviewsLoading] = useState(true);
  const [reviewsError, setReviewsError] = useState('');
  const [submittingReview, setSubmittingReview] = useState(false);
  const [deletingReview, setDeletingReview] = useState(false);
  const [reviewForm, setReviewForm] = useState({ rating: 5, comment: '' });

  useEffect(() => {
    const fetchProgram = async () => {
      setLoading(true);
      setError('');
      try {
        const data = await api.get(`/programs/${programId}`);
        setProgram(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    fetchProgram();
  }, [programId]);

  useEffect(() => {
    const fetchReviews = async () => {
      setReviewsLoading(true);
      setReviewsError('');
      try {
        const data = await api.get(`/programs/${programId}/reviews`);
        setReviewsData(data);
      } catch (err) {
        setReviewsError(err.message);
      } finally {
        setReviewsLoading(false);
      }
    };

    fetchReviews();
  }, [programId]);

  const myReview = useMemo(() => {
    if (!user) return null;
    return reviewsData.reviews.find((review) => review.user_id === user.id) || null;
  }, [reviewsData, user]);

  useEffect(() => {
    if (myReview) {
      setReviewForm({ rating: myReview.rating, comment: myReview.comment });
    }
  }, [myReview]);

  const handleSubmitReview = async (event) => {
    event.preventDefault();
    setReviewsError('');
    setSubmittingReview(true);
    try {
      const data = await api.post(`/programs/${programId}/reviews`, reviewForm);
      setReviewsData({
        average_rating: data.average_rating,
        reviews_count: data.reviews_count,
        reviews: data.reviews,
      });
    } catch (err) {
      setReviewsError(err.message);
    } finally {
      setSubmittingReview(false);
    }
  };

  const handleDeleteReview = async () => {
    if (!window.confirm('Voulez-vous vraiment supprimer votre avis ?')) return;

    setReviewsError('');
    setDeletingReview(true);
    try {
      const data = await api.del(`/programs/${programId}/reviews/me`);
      setReviewsData({
        average_rating: data.average_rating,
        reviews_count: data.reviews_count,
        reviews: data.reviews,
      });
      setReviewForm({ rating: 5, comment: '' });
    } catch (err) {
      setReviewsError(err.message);
    } finally {
      setDeletingReview(false);
    }
  };

  if (loading) return <Loader label="Chargement de la fiche filière..." />;
  if (error) return <div className="alert alert-error">{error}</div>;
  if (!program) return null;

  return (
    <div className="page-stack">
      <section className="card detail-hero detail-hero-v2">
        <div>
          <span className="tag tag-soft">{program.category}</span>
          <h1>{program.degree_name}</h1>
          <p className="program-title">{program.title}</p>
          <p className="muted">
            {program.institution} · {program.university} · {program.city}
          </p>
        </div>
        <div className="detail-badges detail-badges-grid">
          <div className="detail-chip">Code : {program.code}</div>
          <div className="detail-chip">Durée : {program.duration_years} ans</div>
          <div className="detail-chip">Langue : {program.study_language}</div>
          <div className="detail-chip">Capacité totale : {program.total_capacity ?? '—'}</div>
        </div>
      </section>

      <section className="detail-grid detail-grid-two">
        <article className="card">
          <h3>Présentation</h3>
          <p>{program.description_longue || program.description}</p>
          <div className="detail-tags-grid">
            <span className="tag">Formule : {program.formula || 'Non précisée'}</span>
            <span className="tag">Qualité des données : {program.data_quality === 'limited' ? 'Partiellement nettoyée' : 'Standard'}</span>
          </div>
        </article>

        <article className="card">
          <h3>Points clés</h3>
          <ul className="bullet-list">
            <li>Bacs acceptés : {program.bac_types.join(', ') || 'Non précisés'}</li>
            <li>Centres d’intérêt associés : {program.interest_tags.join(', ') || 'Non précisés'}</li>
            <li>Score minimal global : {program.score_min ?? '—'}</li>
            <li>Score moyen observé : {program.score_moyen ?? '—'}</li>
            <li>Score maximal observé : {program.score_max ?? '—'}</li>
          </ul>
        </article>
      </section>

      <section className="detail-grid detail-grid-two detail-grid-reviews">
        <article className="card reviews-card">
          <div className="reviews-header">
            <div>
              <h3>Avis des étudiants</h3>
              <p className="muted">Partagez votre expérience dans cette faculté pour aider les autres étudiants.</p>
            </div>
            <div className="reviews-summary">
              <strong>{reviewsData.average_rating ? reviewsData.average_rating.toFixed(1) : 'N/A'}</strong>
              <span className="stars-display">{renderStars(reviewsData.average_rating)}</span>
              <small>{reviewsData.reviews_count} avis</small>
            </div>
          </div>

          {isAuthenticated ? (
            <form className="review-form" onSubmit={handleSubmitReview}>
              <label>
                Votre note
                <select
                  value={reviewForm.rating}
                  onChange={(event) => setReviewForm((prev) => ({ ...prev, rating: Number(event.target.value) }))}
                >
                  {STAR_VALUES.map((value) => (
                    <option key={value} value={value}>
                      {value} / 5
                    </option>
                  ))}
                </select>
              </label>

              <label>
                Votre commentaire
                <textarea
                  rows="4"
                  placeholder="Exemple : bonne ambiance, enseignants disponibles, charge de travail soutenue..."
                  value={reviewForm.comment}
                  onChange={(event) => setReviewForm((prev) => ({ ...prev, comment: event.target.value }))}
                />
              </label>

              <div className="review-form-actions">
                <button className="button" type="submit" disabled={submittingReview || deletingReview}>
                  {submittingReview ? 'Enregistrement...' : myReview ? 'Mettre à jour mon avis' : 'Publier mon avis'}
                </button>

                {myReview && (
                  <button
                    className="button button-danger"
                    type="button"
                    onClick={handleDeleteReview}
                    disabled={submittingReview || deletingReview}
                  >
                    {deletingReview ? 'Suppression...' : 'Supprimer mon avis'}
                  </button>
                )}
              </div>
            </form>
          ) : (
            <div className="review-login-box">
              <p>Connectez-vous pour laisser un avis et noter cette filière dans votre faculté.</p>
              <Link className="button button-secondary" to="/login">Se connecter</Link>
            </div>
          )}

          {reviewsError && <div className="alert alert-error">{reviewsError}</div>}
        </article>

        <article className="card reviews-list-card">
          <h3>Retours récents</h3>
          {reviewsLoading ? (
            <Loader label="Chargement des avis..." />
          ) : reviewsData.reviews.length ? (
            <div className="reviews-list">
              {reviewsData.reviews.map((review) => (
                <article className="review-item" key={review.id}>
                  <div className="review-item-head">
                    <div>
                      <strong>{review.author_name}</strong>
                      <small>{formatDate(review.updated_at || review.created_at)}</small>
                    </div>
                    <div className="review-item-actions">
                      <span className="review-badge">{renderStars(review.rating)} {review.rating}/5</span>
                      {user?.id === review.user_id && (
                        <button
                          className="link-danger"
                          type="button"
                          onClick={handleDeleteReview}
                          disabled={deletingReview}
                        >
                          Supprimer
                        </button>
                      )}
                    </div>
                  </div>
                  <p>{review.comment}</p>
                </article>
              ))}
            </div>
          ) : (
            <p className="muted">Aucun avis pour le moment. Soyez le premier à partager votre expérience.</p>
          )}
        </article>
      </section>

      <section className="detail-grid detail-grid-two">
        <article className="card">
          <h3>Scores d’admission 2024 par section</h3>
          <div className="table-responsive">
            <table className="simple-table">
              <thead>
                <tr>
                  <th>Section du bac</th>
                  <th>Dernier admis</th>
                  <th>Capacité</th>
                  <th>Formule</th>
                </tr>
              </thead>
              <tbody>
                {program.score_rows.map((row) => (
                  <tr key={row.code}>
                    <td>{row.label}</td>
                    <td>{row.score ?? '—'}</td>
                    <td>{row.capacity ?? '—'}</td>
                    <td>{row.formula || '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </article>

        <article className="card">
          <h3>Capacité indicative par section</h3>
          <div className="table-responsive">
            <table className="simple-table">
              <thead>
                <tr>
                  <th>Section</th>
                  <th>Places</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(program.capacity_by_bac).map(([bac, capacity]) => (
                  <tr key={bac}>
                    <td>{bac}</td>
                    <td>{capacity ?? '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </article>
      </section>
    </div>
  );
};

export default ProgramDetailsPage;
