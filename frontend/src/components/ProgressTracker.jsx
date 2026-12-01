import React from 'react';
import { CheckCircle2, Loader2, Circle } from 'lucide-react';

const AGENT_PIPELINE = [
  { id: 'submission_analyzer', name: 'Submission Analyzer', desc: 'Parsing structure, sections & code AST' },
  { id: 'rubric_analyzer', name: 'Rubric Analyzer', desc: 'Validating criteria limits & performance expectations' },
  { id: 'grading_agent', name: 'Grading Agent', desc: 'Evaluating criteria & citing submission evidence' },
  { id: 'feedback_agent', name: 'Feedback Agent', desc: 'Synthesizing constructive student feedback' },
  { id: 'consistency_agent', name: 'Consistency Agent', desc: 'Auditing mathematical accuracy & tone alignment' },
  { id: 'integrity_agent', name: 'Academic Integrity Agent', desc: 'Screening preliminary indicators with ethical boundaries' },
  { id: 'verifier_agent', name: 'Verifier Agent', desc: 'Auditing complete dossier & sign-off' }
];

export default function ProgressTracker({ activeStep = 0, isComplete = false }) {
  return (
    <div className="card" style={{ marginBottom: '24px', background: '#FAFAFC' }}>
      <div style={{ marginBottom: '16px' }}>
        <h4 style={{ fontSize: '1rem', fontWeight: 700 }}>🤖 Multi-Agent LangGraph Pipeline</h4>
        <p style={{ fontSize: '0.85rem' }}>Seven autonomous agents collaborating sequentially to evaluate your submission.</p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', gap: '12px' }}>
        {AGENT_PIPELINE.map((agent, idx) => {
          const isDone = isComplete || idx < activeStep;
          const isCurrent = !isComplete && idx === activeStep;

          return (
            <div
              key={agent.id}
              style={{
                padding: '12px',
                borderRadius: '8px',
                border: isCurrent ? '1.5px solid #2563EB' : isDone ? '1px solid #BBF7D0' : '1px solid #E2E8F0',
                background: isCurrent ? '#EFF6FF' : isDone ? '#F0FDF4' : '#FFFFFF',
                transition: 'all 0.2s'
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                {isDone ? (
                  <CheckCircle2 size={16} color="#16A34A" />
                ) : isCurrent ? (
                  <Loader2 size={16} color="#2563EB" className="spin-icon" style={{ animation: 'spin 1s linear infinite' }} />
                ) : (
                  <Circle size={16} color="#CBD5E1" />
                )}
                <span style={{ fontSize: '0.825rem', fontWeight: 700, color: isCurrent ? '#1E40AF' : isDone ? '#15803D' : '#64748B' }}>
                  Step {idx + 1}
                </span>
              </div>
              <div style={{ fontSize: '0.825rem', fontWeight: 600, color: 'var(--text-main)' }}>
                {agent.name}
              </div>
              <div style={{ fontSize: '0.725rem', color: 'var(--text-muted)', marginTop: '2px', lineHeight: 1.3 }}>
                {agent.desc}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
