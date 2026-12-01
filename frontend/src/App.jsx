import React, { useState, useEffect } from 'react';
import { Routes, Route, useLocation } from 'react-router-dom';
import Sidebar from './components/Sidebar';
import Header from './components/Header';
import Dashboard from './pages/Dashboard';
import NewEvaluation from './pages/NewEvaluation';
import EvaluationResults from './pages/EvaluationResults';
import TeacherReview from './pages/TeacherReview';
import History from './pages/History';
import Reports from './pages/Reports';
import api from './services/api';

const PAGE_TITLES = {
  '/': { title: 'Teacher Cockpit & Analytics', subtitle: 'Live overview of evaluations, review backlog, and score distributions.' },
  '/evaluate': { title: 'New Evaluation Wizard', subtitle: 'Upload written essays or Python code to grade against custom rubrics.' },
  '/results': { title: 'Evaluation Results & Audit', subtitle: 'Granular criterion explanations, cited submission evidence, and multi-agent audit.' },
  '/review': { title: 'Teacher Review Portal', subtitle: 'Human-in-the-loop sign-off. Adjust individual criterion marks and annotate notes.' },
  '/history': { title: 'Evaluation Archive', subtitle: 'Search, filter, and inspect previous evaluations.' },
  '/reports': { title: 'Official Reports', subtitle: 'Download presentation-ready PDF evaluation dossiers.' }
};

export default function App() {
  const location = useLocation();
  const [health, setHealth] = useState(null);

  useEffect(() => {
    checkHealth();
  }, []);

  const checkHealth = async () => {
    try {
      const res = await api.getHealth();
      setHealth(res.data);
    } catch (e) {
      console.warn('API health check offline or connecting...', e);
    }
  };

  const currentMeta = PAGE_TITLES[location.pathname] || { title: 'GradeAssist', subtitle: 'AI Grading Co-Pilot' };

  return (
    <div className="app-layout">
      <Sidebar health={health} />
      
      <main className="main-content">
        <Header title={currentMeta.title} subtitle={currentMeta.subtitle} health={health} />
        
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/evaluate" element={<NewEvaluation />} />
          <Route path="/results" element={<EvaluationResults />} />
          <Route path="/review" element={<TeacherReview />} />
          <Route path="/history" element={<History />} />
          <Route path="/reports" element={<Reports />} />
        </Routes>
      </main>
    </div>
  );
}
