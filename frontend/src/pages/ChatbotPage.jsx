import { useEffect, useMemo, useState } from 'react';

import { api } from '../api/client';
import Loader from '../components/Loader';

const quickPromptTemplates = [
  {
    label: 'Informatique à Tunis',
    interest: 'informatique',
    message: 'Je cherche des filières proches de l’informatique à Tunis avec un bon niveau de sélectivité.',
  },
  {
    label: 'Santé et biologie',
    interest: 'santé',
    message: 'Quelles filières puis-je viser si j’aime la santé, la biologie et les sciences médicales ?',
  },
  {
    label: 'Gestion & commerce',
    interest: 'gestion',
    message: 'Je m’intéresse à la gestion, au commerce et à l’analyse économique. Quelles pistes me conseillez-vous ?',
  },
  {
    label: 'Langues & communication',
    interest: 'langues',
    message: 'Je veux des filières autour des langues, de la communication et des relations internationales.',
  },
];

const ChatbotPage = () => {
  const [sections, setSections] = useState([]);
  const [bacSection, setBacSection] = useState('Mathématiques');
  const [score, setScore] = useState('');
  const [interest, setInterest] = useState('');
  const [message, setMessage] = useState('');
  const [messages, setMessages] = useState([]);
  const [sessionId, setSessionId] = useState('');
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    const loadConfig = async () => {
      try {
        const payload = await api.get('/calculator/config');
        setSections(payload.sections || []);
        setBacSection(payload.sections?.[0]?.label || 'Mathématiques');
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };
    loadConfig();
  }, []);

  const quickPrompts = useMemo(() => {
    return quickPromptTemplates.map((item) => ({
      ...item,
      hint: `${bacSection} · score ${score || 'à renseigner'}`,
    }));
  }, [bacSection, score]);

  const canSend = message.trim() && bacSection && score !== '';

  const handleQuickPrompt = (item) => {
    setInterest(item.interest);
    setMessage(item.message);
  };

  const handleSend = async (event) => {
    event.preventDefault();
    if (!canSend) return;
    setSending(true);
    setError('');
    const userEntry = { role: 'user', content: message };
    setMessages((prev) => [...prev, userEntry]);
    try {
      const response = await api.post('/chatbot/message', {
        session_id: sessionId,
        bac_section: bacSection,
        score: Number(score),
        interest,
        message,
      });
      setSessionId(response.session_id);
      setMessages((prev) => [...prev, { role: 'bot', content: response.answer }]);
      setMessage('');
    } catch (err) {
      setError(err.message);
    } finally {
      setSending(false);
    }
  };

  if (loading) return <Loader label="Chargement du chatbot..." />;

  return (
    <div className="page-stack chatbot-page">
      <section className="card chatbot-hero">
        <div className="chatbot-hero-copy">
          <span className="tag tag-highlight chatbot-highlight">EduBot · assistant intelligent gratuit</span>
          <h1>Discutez avec un assistant intelligent qui analyse votre score, votre section et votre objectif.</h1>
          <p>
            EduBot fonctionne sans API payante : il utilise votre profil, votre score et les données réelles de la plateforme pour vous proposer des pistes concrètes. Décrivez votre profil et obtenez une réponse claire sur les filières, les seuils et les domaines qui vous correspondent.
          </p>
          <div className="hero-actions">
            <span className="summary-pill">Section : {bacSection}</span>
            <span className="summary-pill">Score : {score || 'à renseigner'}</span>
            <span className="summary-pill">Intérêt : {interest || 'libre'}</span>
          </div>
        </div>
        <div className="chatbot-robot-card">
          <div className="robot-orbit robot-orbit-one" />
          <div className="robot-orbit robot-orbit-two" />
          <div className="robot-core">🤖</div>
          <div className="robot-caption">
            <strong>Bonjour, je suis EduBot.</strong>
            <p>
              Je peux vous guider gratuitement vers des filières selon votre section du bac, votre score estimé et votre domaine d’intérêt.
            </p>
          </div>
        </div>
      </section>

      <section className="chatbot-layout-v2">
        <aside className="card chatbot-side-panel">
          <div className="section-heading-row compact-heading-row">
            <div>
              <span className="eyebrow">Votre profil rapide</span>
              <h2>Paramètres d’échange</h2>
            </div>
          </div>

          <div className="filters-grid filters-grid-2">
            <label>
              Section du bac
              <select value={bacSection} onChange={(event) => setBacSection(event.target.value)}>
                {sections.map((section) => (
                  <option key={section.label} value={section.label}>{section.label}</option>
                ))}
              </select>
            </label>
            <label>
              Score estimé
              <input
                type="number"
                min="0"
                max="250"
                step="0.1"
                value={score}
                onChange={(event) => setScore(event.target.value)}
                placeholder="Ex. 152.4"
              />
            </label>
          </div>

          <label>
            Centre d’intérêt principal
            <input
              value={interest}
              onChange={(event) => setInterest(event.target.value)}
              placeholder="Ex. informatique, droit, design, santé..."
            />
          </label>

          <div className="chatbot-suggestions-block">
            <h3>Suggestions rapides</h3>
            <div className="chatbot-suggestions-grid">
              {quickPrompts.map((item) => (
                <button
                  key={item.label}
                  type="button"
                  className="suggestion-chip-card"
                  onClick={() => handleQuickPrompt(item)}
                >
                  <strong>{item.label}</strong>
                  <span>{item.hint}</span>
                </button>
              ))}
            </div>
          </div>

          <div className="chatbot-help-card">
            <strong>Comment poser une bonne question ?</strong>
            <ul className="bullet-list">
              <li>Indiquez votre score estimé ou votre score du bac.</li>
              <li>Précisez la ville ou la région visée si nécessaire.</li>
              <li>Ajoutez le domaine souhaité : informatique, santé, gestion, langues, design…</li>
            </ul>
          </div>
        </aside>

        <section className="card chatbot-conversation-card">
          <div className="chatbot-conversation-head">
            <div>
              <span className="eyebrow">Conversation guidée</span>
              <h2>Posez votre question à EduBot</h2>
            </div>
            <div className="chatbot-online-status">
              <span className="status-dot" />
              Assistant prêt
            </div>
          </div>

          <div className="chatbot-messages chatbot-messages-v2">
            {messages.length === 0 ? (
              <div className="empty-chatbot empty-chatbot-v2">
                <div className="empty-chatbot-icon">🧠</div>
                <h3>Commencez la conversation</h3>
                <p>
                  Exemple : « Je suis en {bacSection}, j’ai un score autour de {score || '150'}, et je veux une filière en lien avec {interest || 'l’informatique'} à Tunis. »
                </p>
              </div>
            ) : (
              messages.map((item, index) => (
                <div key={`${item.role}-${index}`} className={`chat-row chat-row-${item.role}`}>
                  <div className={`chat-avatar chat-avatar-${item.role}`}>
                    {item.role === 'user' ? '👤' : '🤖'}
                  </div>
                  <div className={`chatbot-bubble chatbot-${item.role}`}>
                    <strong>{item.role === 'user' ? 'Vous' : 'EduBot'}</strong>
                    <p>{item.content}</p>
                  </div>
                </div>
              ))
            )}
          </div>

          <form className="chatbot-form chatbot-form-v2" onSubmit={handleSend}>
            <label className="full-width">
              Votre message
              <textarea
                rows="4"
                value={message}
                onChange={(event) => setMessage(event.target.value)}
                placeholder="Expliquez votre profil, votre score et ce que vous cherchez..."
              />
            </label>
            {error && <div className="alert alert-error">{error}</div>}
            <div className="form-actions chatbot-actions-row">
              <button className="button" type="submit" disabled={!canSend || sending}>
                {sending ? 'Analyse en cours...' : 'Envoyer à EduBot'}
              </button>
              <button
                className="button button-secondary"
                type="button"
                onClick={() => {
                  setMessages([]);
                  setMessage('');
                  setSessionId('');
                  setError('');
                }}
              >
                Nouvelle discussion
              </button>
            </div>
          </form>
        </section>
      </section>
    </div>
  );
};

export default ChatbotPage;
