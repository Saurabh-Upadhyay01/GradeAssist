import React, { useState, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { 
  FileText, 
  CheckCircle, 
  AlertCircle, 
  ShieldAlert, 
  Download, 
  UserCheck, 
  Quote, 
  Bot,
  ExternalLink,
  ChevronDown,
  ChevronUp
} from 'lucide-react';
import api from '../services/api';
import { formatDate, formatScore, formatPercentage } from '../utils/helpers';
import Toast from '../components/Toast';

export default function EvaluationResults() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const evalId = searchParams.get('id');

  const [evaluation, setEvaluation] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('rubric'); // 'rubric' | 'feedback' | 'audit' | 'submission'
  const [toast, setToast] = useState(null);

  useEffect(() => {
    if (evalId) {
      loadEvaluation(evalId);
    } else {
      loadLatestEvaluation();
    }
  }, [evalId]);

  const loadLatestEvaluation = async () => {
    try {
      setLoading(true);
      const res = await api.getEvaluations();
      if (res.data && res.data.length > 0) {
        loadEvaluation(res.data[0].id);
      } else {
        setLoading(false);
      }
    } catch (e) {
      setLoading(false);
    }
  };

  const loadEvaluation = async (id) => {
    try {
      setLoading(true);
      const res = await api.getEvaluation(id);
      setEvaluation(res.data);
    } catch (e) {
      setToast({ type: 'error', message: 'Failed to load evaluation dossier.' });
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="card" style={{ padding: '60px', textAlign: 'center' }}>
        <p>Loading multi-agent evaluation dossier...</p>
      </div>
    );
  }

  if (!evaluation) {
    return (
      <div className="card" style={{ padding: '60px', textAlign: 'center' }}>
        <h3>No evaluation found</h3>
        <p style={{ margin: '12px 0 20px' }}>Start an evaluation to view detailed grading results.</p>
        <button onClick={() => navigate('/evaluate')} className="btn btn-primary">Start New Evaluation</button>
      </div>
    );
  }

  return (
    <div style={{ maxWidth: '1100px', margin: '0 auto' }}>
      {toast && <Toast type={toast.type} message={toast.message} onClose={() => setToast(null)} />}

      {/* Top Dossier Overview Card */}
      <div className="card" style={{ marginBottom: '24px' }}>
        <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', flexWrap: 'wrap', gap: '16px' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '6px' }}>
              <span className={`badge badge-${evaluation.teacher_status === 'approved' ? 'approved' : evaluation.teacher_status === 'rejected' ? 'rejected' : 'pending'}`}>
                {evaluation.teacher_status === 'approved' ? 'Teacher Approved' : evaluation.teacher_status === 'rejected' ? 'Rejected' : 'Pending Teacher Review'}
              </span>
              {evaluation.is_demo && <span className="badge badge-demo">Demo Mode</span>}
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>ID: {evaluation.id}</span>
            </div>

            <h2 style={{ fontSize: '1.6rem', fontWeight: 800 }}>{evaluation.student_identifier}</h2>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.925rem' }}>
              {evaluation.assignment_title} • <span style={{ textTransform: 'capitalize' }}>{evaluation.assignment_type}</span> submission • {formatDate(evaluation.created_at)}
            </p>
          </div>

          {/* Scores & Actions */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '20px' }}>
            <div style={{ textAlign: 'right' }}>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase' }}>
                AI Suggested Score
              </div>
              <div style={{ fontSize: '1.8rem', fontWeight: 800, color: 'var(--primary-accent)' }}>
                {formatScore(evaluation.suggested_score, evaluation.max_score)}
              </div>
              <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                {formatPercentage(evaluation.suggested_score, evaluation.max_score)}
              </div>

              {evaluation.teacher_approved_score !== null && evaluation.teacher_status === 'approved' && (
                <div style={{ fontSize: '0.85rem', fontWeight: 700, color: '#16A34A', marginTop: '4px' }}>
                  Approved: {evaluation.teacher_approved_score.toFixed(1)} pts
                </div>
              )}
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
              <button 
                onClick={() => navigate(`/review?id=${evaluation.id}`)} 
                className="btn btn-primary"
              >
                <UserCheck size={16} />
                <span>Teacher Review</span>
              </button>

              <a
                href={api.getPdfDownloadUrl(evaluation.id)}
                download
                className="btn btn-secondary"
                style={{ fontSize: '0.85rem' }}
              >
                <Download size={15} />
                <span>Export PDF</span>
              </a>
            </div>
          </div>
        </div>
      </div>

      {/* Tabs Header */}
      <div className="tabs-header">
        <button
          onClick={() => setActiveTab('rubric')}
          className={`tab-btn ${activeTab === 'rubric' ? 'active' : ''}`}
        >
          🎯 Rubric Breakdown
        </button>
        <button
          onClick={() => setActiveTab('feedback')}
          className={`tab-btn ${activeTab === 'feedback' ? 'active' : ''}`}
        >
          💬 Student Feedback
        </button>
        <button
          onClick={() => setActiveTab('audit')}
          className={`tab-btn ${activeTab === 'audit' ? 'active' : ''}`}
        >
          🛡️ Quality & Integrity Audit
        </button>
        <button
          onClick={() => setActiveTab('submission')}
          className={`tab-btn ${activeTab === 'submission' ? 'active' : ''}`}
        >
          📄 Original Submission
        </button>
      </div>

      {/* Tab 1: Rubric Breakdown */}
      {activeTab === 'rubric' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {evaluation.criterion_scores.map((cs, idx) => (
            <div key={cs.id || idx} className="card">
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '10px' }}>
                <h4 style={{ fontSize: '1.05rem', fontWeight: 700 }}>{cs.criterion_name}</h4>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <span style={{ fontSize: '1.1rem', fontWeight: 800, color: 'var(--primary-accent)' }}>
                    {cs.ai_suggested_marks.toFixed(1)} / {cs.max_marks.toFixed(1)} pts
                  </span>
                  {cs.teacher_approved_marks !== null && (
                    <span className="badge badge-approved">
                      Approved: {cs.teacher_approved_marks.toFixed(1)} pts
                    </span>
                  )}
                </div>
              </div>

              <p style={{ color: 'var(--text-main)', fontSize: '0.925rem', marginBottom: '12px' }}>
                <strong>Justification: </strong>{cs.justification || 'No justification recorded.'}
              </p>

              {cs.evidence && (
                <div style={{
                  background: '#F1F5F9',
                  borderLeft: '4px solid #3B82F6',
                  padding: '10px 14px',
                  borderRadius: '4px',
                  fontSize: '0.85rem',
                  color: '#1E293B',
                  display: 'flex',
                  gap: '8px'
                }}>
                  <Quote size={16} color="#3B82F6" style={{ flexShrink: 0, marginTop: '2px' }} />
                  <div>
                    <strong>Direct Evidence Cited from Submission:</strong><br />
                    <em>"{cs.evidence}"</em>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Tab 2: Feedback */}
      {activeTab === 'feedback' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          <div className="card">
            <h4 style={{ fontSize: '1.05rem', fontWeight: 700, marginBottom: '10px' }}>Overall Evaluation Summary</h4>
            <p style={{ fontSize: '0.95rem', lineHeight: 1.6, color: 'var(--text-main)' }}>
              {evaluation.ai_overall_feedback || 'No overall feedback recorded.'}
            </p>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
            <div className="card">
              <h4 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#16A34A', marginBottom: '12px' }}>
                🌟 Key Strengths
              </h4>
              <ul style={{ paddingLeft: '20px', fontSize: '0.9rem', color: 'var(--text-main)', display: 'flex', flexDirection: 'column', gap: '8px' }}>
                {evaluation.ai_strengths?.map((s, idx) => (
                  <li key={idx}>{s}</li>
                ))}
              </ul>
            </div>

            <div className="card">
              <h4 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#D97706', marginBottom: '12px' }}>
                🎯 Areas for Growth
              </h4>
              <ul style={{ paddingLeft: '20px', fontSize: '0.9rem', color: 'var(--text-main)', display: 'flex', flexDirection: 'column', gap: '8px' }}>
                {evaluation.ai_improvements?.map((imp, idx) => (
                  <li key={idx}>{imp}</li>
                ))}
              </ul>
            </div>
          </div>

          <div className="card">
            <h4 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#2563EB', marginBottom: '12px' }}>
              🚀 Actionable Recommendations
            </h4>
            <ul style={{ paddingLeft: '20px', fontSize: '0.9rem', color: 'var(--text-main)', display: 'flex', flexDirection: 'column', gap: '8px' }}>
              {evaluation.ai_recommendations?.map((r, idx) => (
                <li key={idx}>{r}</li>
              ))}
            </ul>
          </div>
        </div>
      )}

      {/* Tab 3: Multi-Agent Audit Trail */}
      {activeTab === 'audit' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '18px' }}>
          {/* Consistency */}
          <div className="card">
            <h4 style={{ fontSize: '1.05rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '10px' }}>
              <CheckCircle size={18} color="#16A34A" />
              <span>Consistency Agent Audit</span>
            </h4>
            <p style={{ fontSize: '0.9rem', marginBottom: '8px' }}>
              <strong>Status: </strong> <span style={{ textTransform: 'capitalize' }}>{evaluation.consistency_status}</span>
            </p>
            <ul style={{ paddingLeft: '20px', fontSize: '0.875rem', color: 'var(--text-muted)' }}>
              <li>Mathematical accuracy of criteria sum verified: <strong>{evaluation.consistency_notes?.math_is_accurate ? 'Yes' : 'Discrepancy detected'}</strong></li>
              <li>Feedback-to-marks alignment confirmed: <strong>{evaluation.consistency_notes?.feedback_aligns_with_scores ? 'Consistent' : 'Contradictory'}</strong></li>
            </ul>
          </div>

          {/* Integrity */}
          <div className="card">
            <h4 style={{ fontSize: '1.05rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '10px' }}>
              <ShieldAlert size={18} color="#2563EB" />
              <span>Academic Integrity Preliminary Review</span>
            </h4>
            <div style={{ background: '#EFF6FF', border: '1px solid #BFDBFE', padding: '12px', borderRadius: '6px', fontSize: '0.85rem', color: '#1E40AF', marginBottom: '12px' }}>
              <strong>Ethical Notice:</strong> Preliminary heuristics only. Automated indicators do not constitute proof of misconduct. Instructors exercise final discretion.
            </div>
            <p style={{ fontSize: '0.9rem', marginBottom: '6px' }}>
              <strong>Review Priority: </strong> <span style={{ textTransform: 'capitalize' }}>{evaluation.integrity_notes?.review_priority || 'Low'}</span>
            </p>
            <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
              {evaluation.integrity_notes?.limitations_explanation}
            </p>
          </div>

          {/* Verifier */}
          <div className="card">
            <h4 style={{ fontSize: '1.05rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '10px' }}>
              <Bot size={18} color="#7C3AED" />
              <span>Verifier Agent Sign-Off</span>
            </h4>
            <ul style={{ paddingLeft: '20px', fontSize: '0.875rem', color: 'var(--text-main)' }}>
              {evaluation.verification_notes?.verification_findings?.map((f, idx) => (
                <li key={idx} style={{ marginBottom: '4px' }}>{f}</li>
              ))}
            </ul>
          </div>
        </div>
      )}

      {/* Tab 4: Original Submission */}
      {activeTab === 'submission' && (
        <div className="card">
          <h4 style={{ fontSize: '1.05rem', fontWeight: 700, marginBottom: '14px' }}>Submitted Text Content</h4>
          <pre style={{
            background: '#F8FAFC',
            border: '1px solid var(--border-light)',
            padding: '16px',
            borderRadius: '8px',
            fontSize: '0.875rem',
            whiteSpace: 'pre-wrap',
            fontFamily: evaluation.assignment_type === 'python' ? 'var(--font-mono)' : 'inherit',
            maxHeight: '500px',
            overflowY: 'auto'
          }}>
            {evaluation.raw_submission_content}
          </pre>
        </div>
      )}
    </div>
  );
}
