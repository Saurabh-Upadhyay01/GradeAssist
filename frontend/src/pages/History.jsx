import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  Search, 
  Filter, 
  Trash2, 
  Eye, 
  UserCheck, 
  Download,
  AlertTriangle
} from 'lucide-react';
import api from '../services/api';
import { formatDate } from '../utils/helpers';
import Modal from '../components/Modal';
import Toast from '../components/Toast';
import EmptyState from '../components/EmptyState';

export default function History() {
  const navigate = useNavigate();
  const [evaluations, setEvaluations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [deleteTargetId, setDeleteTargetId] = useState(null);
  const [toast, setToast] = useState(null);

  useEffect(() => {
    fetchEvaluations();
  }, [statusFilter]);

  const fetchEvaluations = async () => {
    try {
      setLoading(true);
      const params = {};
      if (statusFilter !== 'all') params.status = statusFilter;
      if (search.trim()) params.search = search.trim();
      const res = await api.getEvaluations(params);
      setEvaluations(res.data);
    } catch (e) {
      setToast({ type: 'error', message: 'Failed to load evaluation history.' });
    } finally {
      setLoading(false);
    }
  };

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    fetchEvaluations();
  };

  const handleDeleteConfirm = async () => {
    if (!deleteTargetId) return;
    try {
      await api.deleteEvaluation(deleteTargetId);
      setToast({ type: 'success', message: 'Evaluation record deleted.' });
      setEvaluations(evaluations.filter(e => e.id !== deleteTargetId));
      setDeleteTargetId(null);
    } catch (e) {
      setToast({ type: 'error', message: 'Failed to delete evaluation.' });
    }
  };

  return (
    <div style={{ maxWidth: '1100px', margin: '0 auto' }}>
      {toast && <Toast type={toast.type} message={toast.message} onClose={() => setToast(null)} />}

      <div style={{ marginBottom: '24px' }}>
        <h2 style={{ fontSize: '1.5rem', fontWeight: 800 }}>Evaluation History & Archive</h2>
        <p style={{ fontSize: '0.9rem' }}>Search, filter, view details, export reports, and manage past evaluations.</p>
      </div>

      {/* Filter Controls */}
      <div className="card" style={{ marginBottom: '20px', padding: '16px 20px' }}>
        <form onSubmit={handleSearchSubmit} style={{ display: 'flex', gap: '12px', flexWrap: 'wrap' }}>
          <div style={{ flex: 1, minWidth: '240px', position: 'relative' }}>
            <input
              type="text"
              className="form-input"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search by student identifier or evaluation ID..."
              style={{ paddingLeft: '36px' }}
            />
            <Search size={18} color="#94A3B8" style={{ position: 'absolute', left: '10px', top: '50%', transform: 'translateY(-50%)' }} />
          </div>

          <div style={{ width: '180px' }}>
            <select
              className="form-select"
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
            >
              <option value="all">All Review Statuses</option>
              <option value="pending_review">Pending Review</option>
              <option value="approved">Approved</option>
              <option value="rejected">Rejected</option>
            </select>
          </div>

          <button type="submit" className="btn btn-primary">
            Filter
          </button>
        </form>
      </div>

      {/* Evaluations Table */}
      <div className="card">
        {loading ? (
          <p style={{ textAlign: 'center', padding: '30px' }}>Loading evaluation records...</p>
        ) : evaluations.length === 0 ? (
          <EmptyState
            title="No evaluations found"
            description="No submissions matched your search or filter criteria."
            actionText="Start New Evaluation"
            onAction={() => navigate('/evaluate')}
          />
        ) : (
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.9rem' }}>
              <thead>
                <tr style={{ borderBottom: '1px solid var(--border-light)', color: 'var(--text-muted)' }}>
                  <th style={{ padding: '12px 14px' }}>Student</th>
                  <th style={{ padding: '12px 14px' }}>Assignment</th>
                  <th style={{ padding: '12px 14px' }}>AI Suggested</th>
                  <th style={{ padding: '12px 14px' }}>Teacher Status</th>
                  <th style={{ padding: '12px 14px' }}>Date</th>
                  <th style={{ padding: '12px 14px', textAlign: 'right' }}>Actions</th>
                </tr>
              </thead>
              <tbody>
                {evaluations.map((ev) => (
                  <tr key={ev.id} style={{ borderBottom: '1px solid var(--border-light)' }}>
                    <td style={{ padding: '12px 14px', fontWeight: 600 }}>
                      {ev.student_identifier}
                      {ev.is_demo && <span className="badge badge-demo" style={{ marginLeft: '8px' }}>Demo</span>}
                      <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 400 }}>{ev.id}</div>
                    </td>
                    <td style={{ padding: '12px 14px', color: 'var(--text-main)' }}>
                      {ev.assignment_title}
                      <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textTransform: 'capitalize' }}>{ev.assignment_type}</div>
                    </td>
                    <td style={{ padding: '12px 14px', fontWeight: 700 }}>
                      {ev.suggested_score.toFixed(1)} / {ev.max_score.toFixed(1)}
                      <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{ev.percentage.toFixed(1)}%</div>
                    </td>
                    <td style={{ padding: '12px 14px' }}>
                      <span className={`badge badge-${ev.teacher_status === 'approved' ? 'approved' : ev.teacher_status === 'rejected' ? 'rejected' : 'pending'}`}>
                        {ev.teacher_status === 'approved' ? 'Approved' : ev.teacher_status === 'rejected' ? 'Rejected' : 'Pending Review'}
                      </span>
                      {ev.teacher_approved_score !== null && (
                        <div style={{ fontSize: '0.75rem', color: '#16A34A', fontWeight: 600 }}>{ev.teacher_approved_score.toFixed(1)} pts</div>
                      )}
                    </td>
                    <td style={{ padding: '12px 14px', color: 'var(--text-muted)', fontSize: '0.825rem' }}>
                      {formatDate(ev.created_at)}
                    </td>
                    <td style={{ padding: '12px 14px', textAlign: 'right' }}>
                      <div style={{ display: 'inline-flex', gap: '6px' }}>
                        <button
                          onClick={() => navigate(`/results?id=${ev.id}`)}
                          className="btn btn-secondary"
                          style={{ padding: '6px 10px', fontSize: '0.8rem' }}
                          title="View Results"
                        >
                          <Eye size={14} />
                        </button>
                        <button
                          onClick={() => navigate(`/review?id=${ev.id}`)}
                          className="btn btn-secondary"
                          style={{ padding: '6px 10px', fontSize: '0.8rem' }}
                          title="Teacher Review"
                        >
                          <UserCheck size={14} />
                        </button>
                        <a
                          href={api.getPdfDownloadUrl(ev.id)}
                          download
                          className="btn btn-secondary"
                          style={{ padding: '6px 10px', fontSize: '0.8rem' }}
                          title="Download PDF"
                        >
                          <Download size={14} />
                        </a>
                        <button
                          onClick={() => setDeleteTargetId(ev.id)}
                          className="btn btn-secondary"
                          style={{ padding: '6px 10px', fontSize: '0.8rem', color: '#DC2626' }}
                          title="Delete"
                        >
                          <Trash2 size={14} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Delete Confirmation Modal */}
      <Modal
        isOpen={Boolean(deleteTargetId)}
        title="Delete Evaluation Record?"
        onClose={() => setDeleteTargetId(null)}
        footer={
          <>
            <button onClick={() => setDeleteTargetId(null)} className="btn btn-secondary">Cancel</button>
            <button onClick={handleDeleteConfirm} className="btn btn-danger">Confirm Delete</button>
          </>
        }
      >
        <p style={{ fontSize: '0.925rem', color: 'var(--text-main)', marginBottom: '10px' }}>
          Are you sure you want to permanently delete this evaluation and all its criterion scores?
        </p>
        <p style={{ fontSize: '0.85rem', color: '#B45309' }}>
          <AlertTriangle size={14} style={{ display: 'inline', marginRight: '4px' }} />
          This action cannot be undone.
        </p>
      </Modal>
    </div>
  );
}
