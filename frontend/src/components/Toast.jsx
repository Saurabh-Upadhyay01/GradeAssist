import React from 'react';
import { AlertCircle, CheckCircle, Info, X } from 'lucide-react';

export default function Toast({ type = 'info', message, onClose }) {
  if (!message) return null;

  const config = {
    success: { bg: '#ECFDF5', border: '#A7F3D0', text: '#065F46', icon: CheckCircle },
    error: { bg: '#FEF2F2', border: '#FECACA', text: '#991B1B', icon: AlertCircle },
    info: { bg: '#EFF6FF', border: '#BFDBFE', text: '#1E40AF', icon: Info }
  }[type] || { bg: '#EFF6FF', border: '#BFDBFE', text: '#1E40AF', icon: Info };

  const Icon = config.icon;

  return (
    <div style={{
      position: 'fixed',
      bottom: '24px',
      right: '24px',
      background: config.bg,
      border: `1px solid ${config.border}`,
      color: config.text,
      padding: '12px 18px',
      borderRadius: '8px',
      boxShadow: 'var(--shadow-md)',
      display: 'flex',
      alignItems: 'center',
      gap: '10px',
      zIndex: 1000,
      maxWidth: '420px',
      fontSize: '0.9rem',
      fontWeight: 500
    }}>
      <Icon size={18} />
      <span style={{ flex: 1 }}>{message}</span>
      {onClose && (
        <button
          onClick={onClose}
          style={{ background: 'none', border: 'none', color: 'inherit', cursor: 'pointer', padding: '2px' }}
        >
          <X size={16} />
        </button>
      )}
    </div>
  );
}
