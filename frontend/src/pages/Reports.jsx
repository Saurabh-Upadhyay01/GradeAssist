import React, { useState, useEffect } from 'react';
import { Download, FileText, CheckCircle2, UserCheck } from 'lucide-react';
import api from '../services/api';
import { formatDate } from '../utils/helpers';
import EmptyState from '../components/EmptyState';

export default function Reports() {
  const [evaluations, setEvaluations] = useState([]);
  const [selectedId, setSelectedId] = useState('');
  const [evaluation, setEvaluation] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchList();
  }, []);

  const fetchList = async () => {
    try {
      setLoading(true);
      const res = await api.getEvaluations();
      setEvaluations(res.data);
      if (res.data.length > 0) {
        setSelectedId(res.data[0].id);
        fetchEvaluationDetail(res.data[0].id);
      } else {
        setLoading(false);
      }
    } catch (e) {
      setLoading(false);
    }
  };

  const fetchEvaluationDetail = async (id) => {
    try {
      const res = await api.getEvaluation(id);
      setEvaluation(res.data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleSelectChange = (id) => {
    setSelectedId(id);
    fetchEvaluationDetail(id);
  };

  if (loading) {
    return <div className="card" style={{ padding: '40px', textAlign: 'center' }}><p>Loading reports...</p></div>;
  }

  if (evaluations.length === 0) {
    return (
      <div style={{ maxWidth: '900px', margin: '0 auto' }}>
        <EmptyState
          title="No evaluations available for export"
          description="Create and finalize an evaluation first before downloading official PDF reports."
        />
      </div>
    );
  }

  return (
    <div style={{ maxWidth: '960px', margin: '0 auto' }}>
      <div style={{ marginBottom: '24px' }}>
        <h2 style={{ fontSize: '1.5rem', fontWeight: 800 }}>Official Evaluation Reports</h2>
        <p style={{ fontSize: '0.9rem' }}>Generate and download publication-ready ReportLab PDF dossiers for academic records.</p>
      </div>

      {/* Selector & Export Bar */}
      <div className="card" style={{ marginBottom: '24px' }}>
        <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '16px', alignItems: 'center' }}>
          <div>
            <label className="form-label">Select Evaluation Dossier</label>
            <select
              className="form-select"
              value={selectedId}
              onChange={(e) => handleSelectChange(e.target.value)}
            >
              {evaluations.map((ev) => (
                <option key={ev.id} value={ev.id}>
                  [{ev.teacher_status.toUpperCase()}] {ev.student_identifier} - {ev.assignment_title} ({ev.suggested_score.toFixed(1)} pts)
                </option>
              ))}
            </select>
          </div>

          <div style={{ textAlign: 'right', paddingTop: '22px' }}>
            {selectedId && (
              <a
                href={api.getPdfDownloadUrl(selectedId)}
                download
                className="btn btn-primary"
                style={{ padding: '11px 20px', width: '100%' }}
              >
                <Download size={16} />
                <span>Download PDF Dossier</span>
              </a>
            )}
          </div>
        </div>
      </div>

      {/* Preview Card */}
      {evaluation && (
        <div className="card" style={{ background: '#FFFFFF', border: '1px solid var(--border-light)' }}>
          <div style={{ borderBottom: '2px solid #1E40AF', paddingBottom: '16px', marginBottom: '20px', display: 'flex', justifyContent: 'space-between' }}>
            <div>
              <div style={{ fontSize: '1.4rem', fontWeight: 800, color: '#1E40AF' }}>GradeAssist</div>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Official Academic Evaluation Dossier</div>
            </div>
            <div style={{ textAlign: 'right', fontSize: '0.85rem', color: 'var(--text-muted)' }}>
              <div><strong>Date:</strong> {formatDate(evaluation.created_at)}</div>
              <div><strong>Status:</strong> <span style={{ textTransform: 'capitalize', fontWeight: 700 }}>{evaluation.teacher_status.replace('_', ' ')}</span></div>
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px', background: '#F8FAFC', padding: '16px', borderRadius: '8px', marginBottom: '20px' }}>
            <div>
              <div><strong>Student:</strong> {evaluation.student_identifier}</div>
              <div><strong>Assignment:</strong> {evaluation.assignment_title}</div>
            </div>
            <div>
              <div><strong>AI Suggested Score:</strong> {evaluation.suggested_score.toFixed(1)} / {evaluation.max_score.toFixed(1)} pts</div>
              {evaluation.teacher_approved_score !== null && (
                <div style={{ color: '#16A34A', fontWeight: 700 }}><strong>Teacher Approved:</strong> {evaluation.teacher_approved_score.toFixed(1)} pts</div>
              )}
            </div>
          </div>

          <h4 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '10px' }}>Rubric Evaluation Summary</h4>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', marginBottom: '20px' }}>
            {evaluation.criterion_scores.map((cs) => (
              <div key={cs.id} style={{ borderBottom: '1px solid var(--border-light)', paddingBottom: '8px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontWeight: 600 }}>
                  <span>{cs.criterion_name}</span>
                  <span>{cs.ai_suggested_marks.toFixed(1)} / {cs.max_marks.toFixed(1)} pts</span>
                </div>
                <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: '2px' }}>
                  {cs.justification}
                </div>
              </div>
            ))}
          </div>

          <h4 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '8px' }}>Student-Facing Feedback</h4>
          <p style={{ fontSize: '0.9rem', lineHeight: 1.5, color: 'var(--text-main)', marginBottom: '16px' }}>
            {evaluation.ai_overall_feedback}
          </p>

          {evaluation.teacher_notes && (
            <div style={{ background: '#F1F5F9', padding: '14px', borderRadius: '6px', fontSize: '0.875rem' }}>
              <strong>Instructor Notes:</strong> {evaluation.teacher_notes}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
