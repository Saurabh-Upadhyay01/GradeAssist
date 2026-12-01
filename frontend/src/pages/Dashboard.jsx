import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  FileCheck2, 
  Clock, 
  CheckCircle, 
  BookOpen, 
  TrendingUp, 
  PlusCircle, 
  ArrowRight,
  Sparkles
} from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import api from '../services/api';
import StatCard from '../components/StatCard';
import EmptyState from '../components/EmptyState';
import { formatDate } from '../utils/helpers';

export default function Dashboard() {
  const navigate = useNavigate();
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      setLoading(true);
      const res = await api.getDashboardStats();
      setStats(res.data);
    } catch (err) {
      console.error('Failed to load dashboard stats', err);
    } finally {
      setLoading(false);
    }
  };

  const scoreData = stats?.score_distribution
    ? Object.entries(stats.score_distribution).map(([range, count]) => ({ range, count }))
    : [];

  const statusRatio = [
    { name: 'Approved', count: stats?.approved_evaluations || 0, color: '#16A34A' },
    { name: 'Pending', count: stats?.pending_reviews || 0, color: '#F59E0B' },
    { name: 'Rejected', count: stats?.rejected_evaluations || 0, color: '#DC2626' }
  ];

  return (
    <div>
      {/* Welcome & Quick Action Hero */}
      <div className="card" style={{
        background: 'linear-gradient(135deg, #0F172A 0%, #1E293B 100%)',
        color: '#FFFFFF',
        marginBottom: '28px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        padding: '32px 36px',
        border: 'none'
      }}>
        <div>
          <div style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', background: 'rgba(59, 130, 246, 0.2)', padding: '4px 12px', borderRadius: '9999px', fontSize: '0.8rem', color: '#60A5FA', fontWeight: 600, marginBottom: '10px' }}>
            <Sparkles size={14} />
            <span>AI-Assisted Evaluation Co-Pilot</span>
          </div>
          <h2 style={{ color: '#FFFFFF', fontSize: '1.75rem', fontWeight: 800 }}>Welcome to GradeAssist</h2>
          <p style={{ color: '#94A3B8', maxWidth: '580px', marginTop: '6px', fontSize: '0.95rem' }}>
            Evaluate student essays and Python submissions against custom rubrics with multi-agent LangGraph analysis while retaining final human grading authority.
          </p>
        </div>

        <button 
          onClick={() => navigate('/evaluate')}
          className="btn btn-primary"
          style={{ padding: '12px 24px', fontSize: '1rem', background: '#2563EB' }}
        >
          <PlusCircle size={18} />
          <span>New Evaluation</span>
        </button>
      </div>

      {/* Metrics Row */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))', gap: '18px', marginBottom: '28px' }}>
        <StatCard
          title="Total Evaluated"
          value={stats?.total_evaluations ?? 0}
          subtitle="All graded submissions"
          icon={FileCheck2}
          color="#2563EB"
        />
        <StatCard
          title="Pending Review"
          value={stats?.pending_reviews ?? 0}
          subtitle="Awaiting instructor sign-off"
          icon={Clock}
          color="#F59E0B"
          trend={stats?.pending_reviews > 0 ? { text: `${stats.pending_reviews} action required`, color: '#F59E0B' } : { text: 'All caught up', color: '#16A34A' }}
        />
        <StatCard
          title="Teacher Approved"
          value={stats?.approved_evaluations ?? 0}
          subtitle="Finalized evaluations"
          icon={CheckCircle}
          color="#16A34A"
        />
        <StatCard
          title="Total Assignments"
          value={stats?.total_assignments ?? 0}
          subtitle="Distinct tasks in archive"
          icon={BookOpen}
          color="#7C3AED"
        />
        <StatCard
          title="Average Score"
          value={`${stats?.average_score ?? 0}%`}
          subtitle="Across all evaluations"
          icon={TrendingUp}
          color="#0D9488"
        />
      </div>

      {/* Charts Section */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(380px, 1fr))', gap: '20px', marginBottom: '28px' }}>
        <div className="card">
          <h3 style={{ fontSize: '1.05rem', fontWeight: 700, marginBottom: '6px' }}>📊 Score Distribution</h3>
          <p style={{ fontSize: '0.85rem', marginBottom: '20px' }}>Frequency of student percentages across performance bands.</p>
          
          <div style={{ height: '220px', width: '100%' }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={scoreData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <XAxis dataKey="range" tick={{ fontSize: 11 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="count" fill="#2563EB" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <h3 style={{ fontSize: '1.05rem', fontWeight: 700, marginBottom: '6px' }}>🎯 Review Status Breakdown</h3>
          <p style={{ fontSize: '0.85rem', marginBottom: '20px' }}>Status of teacher review and final sign-off decisions.</p>

          <div style={{ height: '220px', width: '100%' }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={statusRatio} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                  {statusRatio.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Recent Evaluations Table */}
      <div className="card">
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '18px' }}>
          <div>
            <h3 style={{ fontSize: '1.1rem', fontWeight: 700 }}>🕒 Recent Evaluations</h3>
            <p style={{ fontSize: '0.85rem' }}>Latest student submissions processed by the multi-agent co-pilot.</p>
          </div>
          <button onClick={() => navigate('/history')} className="btn btn-secondary" style={{ fontSize: '0.825rem', padding: '6px 14px' }}>
            <span>View All History</span>
            <ArrowRight size={14} />
          </button>
        </div>

        {(!stats?.recent_evaluations || stats.recent_evaluations.length === 0) ? (
          <EmptyState
            title="No evaluations yet"
            description="Start your first evaluation to see live metrics, scoring breakdown, and agent audit trails."
            actionText="Start First Evaluation"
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
                {stats.recent_evaluations.map((ev) => (
                  <tr key={ev.id} style={{ borderBottom: '1px solid var(--border-light)' }}>
                    <td style={{ padding: '12px 14px', fontWeight: 600 }}>
                      {ev.student_identifier}
                      {ev.is_demo && <span className="badge badge-demo" style={{ marginLeft: '8px' }}>Demo</span>}
                    </td>
                    <td style={{ padding: '12px 14px', color: 'var(--text-muted)' }}>{ev.assignment_title}</td>
                    <td style={{ padding: '12px 14px', fontWeight: 700 }}>
                      {ev.suggested_score.toFixed(1)} / {ev.max_score.toFixed(1)} ({ev.percentage.toFixed(1)}%)
                    </td>
                    <td style={{ padding: '12px 14px' }}>
                      <span className={`badge badge-${ev.teacher_status === 'approved' ? 'approved' : ev.teacher_status === 'rejected' ? 'rejected' : 'pending'}`}>
                        {ev.teacher_status === 'approved' ? 'Approved' : ev.teacher_status === 'rejected' ? 'Rejected' : 'Pending Review'}
                      </span>
                    </td>
                    <td style={{ padding: '12px 14px', color: 'var(--text-muted)', fontSize: '0.825rem' }}>
                      {formatDate(ev.created_at)}
                    </td>
                    <td style={{ padding: '12px 14px', textAlign: 'right' }}>
                      <button
                        onClick={() => navigate(`/results?id=${ev.id}`)}
                        className="btn btn-secondary"
                        style={{ padding: '5px 12px', fontSize: '0.8rem', marginRight: '6px' }}
                      >
                        View
                      </button>
                      <button
                        onClick={() => navigate(`/review?id=${ev.id}`)}
                        className="btn btn-primary"
                        style={{ padding: '5px 12px', fontSize: '0.8rem' }}
                      >
                        Review
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
