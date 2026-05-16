import { Navigate, Route, Routes } from 'react-router-dom';

import Layout from './components/Layout';
import ChatbotPage from './pages/ChatbotPage';
import ComparePage from './pages/ComparePage';
import DashboardPage from './pages/DashboardPage';
import HistoryPage from './pages/HistoryPage';
import LoginPage from './pages/LoginPage';
import ProgramDetailsPage from './pages/ProgramDetailsPage';
import ProgramsPage from './pages/ProgramsPage';
import RegisterPage from './pages/RegisterPage';
import ScoreCalculatorPage from './pages/ScoreCalculatorPage';

const App = () => (
  <Layout>
    <Routes>
      <Route path="/" element={<DashboardPage />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/programs" element={<ProgramsPage />} />
      <Route path="/programs/:programId" element={<ProgramDetailsPage />} />
      <Route path="/compare" element={<ComparePage />} />
      <Route path="/score-calculator" element={<ScoreCalculatorPage />} />
      <Route path="/chatbot" element={<ChatbotPage />} />
      <Route path="/history" element={<HistoryPage />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  </Layout>
);

export default App;
