import React, { useState, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { 
  UserCheck, 
  CheckCircle, 
  XCircle, 
  Save, 
  ArrowLeft,
  AlertTriangle
} from 'lucide-react';
import api from '../services/api';
import Toast from '../components/Toast';

export default function TeacherReview() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const evalId = searchParams.get('id');

  const [evaluation, setEvaluation] = useState(null);
  const [loading, setLoading] = useState(true);
  const [adjustedMarks, setAdjustedMarks] = useState({});
  const [teacherNotes, setTeacherNotes] = useState('');
  const [toast, setToast] = useState(null);

  useEffect(() => {
    if (evalId) {
      loadEvaluation(evalId);
    }
  }, [evalId]);

  const loadEvaluation = async (id) => {
    try {
      setLoading(true);
      const res = await api.getEvaluation(id);
      const data = res.data;
      setEvaluation(data);

      const initialMarks = {};
      data.criterion_scores.forEach((cs) => {
        initialMarks[cs.id] = cs.teacher_approved_marks !== null ? cs.teacher_approved_marks : cs.ai_suggested_marks;
      });
      setAdjustedMarks(initialMarks);
      setTeacherNotes(data.teacher_notes || '');
    } catch (e) {
      setToast({ type: 'error', message: 'Failed to load evaluation for review.' });
    } finally {
      setLoading(false);
    }
  };

  const handleMarkChange = (scoreId, maxMarks, val) => {
    const num = parseFloat(val) || 0;
    const clamped = Math.min(Math.max(0, num), maxMarks);
    setAdjustedMarks(prev => ({ ...prev, [scoreId]: clamped }));
  };

  const currentTotal = Object.values(adjustedMarks).reduce((sum, m) => sum + m, 0);

  const handleSubmitReview = async (status) => {
    try {
      const payload = {
        teacher_status: status,
        teacher_approved_score: status === 'rejected' ? 0.0 : currentTotal,
        teacher_notes: teacherNotes,
        criterion_approved_marks: adjustedMarks
      };

      const res = await api.updateReview(evalId, payload);
      setToast({ type: 'success', message: `Evaluation marked as "${status.replace('_', ' ')}"!` });
      setEvaluation(res.data.evaluation);
    } catch (e) {
      setToast({ type: 'error', message: 'Failed to save review.' });
    }
  };

  if (!evalId) {
    return (
      <div className="card" style={{ padding: '60px', textAlign: 'center' }}>
        <h3>Select an evaluation to review</h3>
        <p style={{ margin: '12px 0 20px' }}>Choose a submission from History or Dashboard to review and finalize marks.</p>
        <button onClick={() => navigate('/history')} className="btn btn-primary">Browse History</button>
      </div>
    );
  }

  if (loading || !evaluation) {
    return <div className="card" style={{ padding: '40px', textAlign: 'center' }}><p>Loading review interface...</p></div>;
  }

  return (
    <div style={{ maxWidth: '1000px', margin: '0 auto' }}>
      {toast && <Toast type={toast.type} message={toast.message} onClose={() => setToast(null)} />}

      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '20px' }}>
        <button onClick={() => navigate(`/results?id=${evalId}`)} className="btn btn-secondary" style={{ fontSize: '0.85rem' }}>
          <ArrowLeft size={16} />
          <span>Back to Results</span>
        </button>

        <div style={{ display: 'flex', gap: '8px' }}>
          <button onClick={() => handleSubmitReview('approved')} className="btn btn-success">
            <CheckCircle size={16} />
            <span>Approve Evaluation</span>
          </button>
          <button onClick={() => handleSubmitReview('pending_review')} className="btn btn-secondary">
            <Save size={16} />
            <span>Save Draft</span>
          </button>
          <button onClick={() => handleSubmitReview('rejected')} className="btn btn-danger">
            <XCircle size={16} />
            <span>Reject</span>
          </button>
        </div>
      </div>

      {/* Header Banner */}
      <div className="card" style={{ marginBottom: '24px' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '16px' }}>
          <div>
            <span className={`badge badge-${evaluation.teacher_status === 'approved' ? 'approved' : evaluation.teacher_status === 'rejected' ? 'rejected' : 'pending'}`}>
              Status: {evaluation.teacher_status.replace('_', ' ').toUpperCase()}
            </span>
            <h2 style={{ fontSize: '1.4rem', fontWeight: 800, marginTop: '8px' }}>Review: {evaluation.student_identifier}</h2>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>{evaluation.assignment_title}</p>
          </div>

          <div style={{ textAlign: 'right' }}>
            <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Teacher Approved Total</div>
            <div style={{ fontSize: '1.8rem', fontWeight: 800, color: '#16A34A' }}>
              {currentTotal.toFixed(1)} / {evaluation.max_score.toFixed(1)} pts
            </div>
            <div style={{ fontSize: '0.825rem', color: 'var(--text-muted)' }}>
              AI Suggested: {evaluation.suggested_score.toFixed(1)} pts
            </div>
          </div>
        </div>
      </div>

      {/* Criterion Adjustments */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '16px', marginBottom: '24px' }}>
        <h3 style={{ fontSize: '1.1rem', fontWeight: 700 }}>Adjust Marks Criterion-by-Criterion</h3>

        {evaluation.criterion_scores.map((cs) => (
          <div key={cs.id} className="card">
            <div style={{ display: 'grid', gridTemplateColumns: '1fr auto', gap: '16px', alignItems: 'flex-start' }}>
              <div>
                <h4 style={{ fontSize: '1rem', fontWeight: 700 }}>{cs.criterion_name}</h4>
                <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', margin: '4px 0 8px' }}>
                  AI Justification: {cs.justification}
                </p>
                {cs.evidence && (
                  <div style={{ fontSize: '0.8rem', color: '#1E293B', background: '#F8FAFC', padding: '6px 10px', borderRadius: '4px' }}>
                    <em>"{cs.evidence}"</em>
                  </div>
                )}
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: '4px' }}>
                <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Max: {cs.max_marks} pts</span>
                <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <input
                    type="number"
                    step="0.5"
                    min="0"
                    max={cs.max_marks}
                    className="form-input"
                    style={{ width: '90px', fontWeight: 700, textAlign: 'center' }}
                    value={adjustedMarks[cs.id] ?? cs.ai_suggested_marks}
                    onChange={(e) => handleMarkChange(cs.id, cs.max_marks, e.target.value)}
                  />
                  <span style={{ fontSize: '0.9rem', fontWeight: 600 }}>pts</span>
                </div>
                <span style={{ fontSize: '0.75rem', color: '#64748B' }}>AI gave: {cs.ai_suggested_marks.toFixed(1)}</span>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Teacher Notes */}
      <div className="card" style={{ marginBottom: '24px' }}>
        <h4 style={{ fontSize: '1.05rem', fontWeight: 700, marginBottom: '8px' }}>Teacher Notes & Official Annotations</h4>
        <textarea
          className="form-textarea"
          value={teacherNotes}
          onChange={(e) => setTeacherNotes(e.target.value)}
          placeholder="Add instructor comments, special commendations, or reasons for score adjustments..."
        />
      </div>

      {/* Action Footer */}
      <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px' }}>
        <button onClick={() => handleSubmitReview('approved')} className="btn btn-success" style={{ padding: '12px 24px' }}>
          <CheckCircle size={18} />
          <span>Approve Evaluation</span>
        </button>
      </div>
    </div>
  );
}
