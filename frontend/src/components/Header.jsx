import React from 'react';
import { Cpu, ShieldCheck } from 'lucide-react';

export default function Header({ title, subtitle, health }) {
  const modelName = health?.default_model || 'llama-3.3-70b-versatile';

  return (
    <header style={{
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
      paddingBottom: '24px',
      marginBottom: '24px',
      borderBottom: '1px solid var(--border-light)'
    }}>
      <div>
        <h1 style={{ fontSize: '1.75rem', fontWeight: 800 }}>{title}</h1>
        {subtitle && <p style={{ color: 'var(--text-muted)', fontSize: '0.925rem', marginTop: '2px' }}>{subtitle}</p>}
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '8px',
          background: '#FFFFFF',
          border: '1px solid var(--border-light)',
          padding: '6px 14px',
          borderRadius: '8px',
          boxShadow: 'var(--shadow-sm)'
        }}>
          <Cpu size={16} color="#2563EB" />
          <span style={{ fontSize: '0.825rem', color: 'var(--text-muted)' }}>Model:</span>
          <span style={{ fontSize: '0.825rem', fontWeight: 600, color: 'var(--text-main)' }}>{modelName}</span>
        </div>

        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '6px',
          background: '#EFF6FF',
          border: '1px solid #BFDBFE',
          padding: '6px 12px',
          borderRadius: '8px',
          color: '#1E40AF',
          fontSize: '0.8rem',
          fontWeight: 600
        }}>
          <ShieldCheck size={16} />
          <span>Teacher Authority Enabled</span>
        </div>
      </div>
    </header>
  );
}
