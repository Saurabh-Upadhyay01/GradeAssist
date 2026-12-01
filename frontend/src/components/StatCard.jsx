import React from 'react';

export default function StatCard({ title, value, subtitle, icon: Icon, color = '#2563EB', trend }) {
  return (
    <div className="card" style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between' }}>
      <div>
        <div style={{ fontSize: '0.825rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
          {title}
        </div>
        <div style={{ fontSize: '1.9rem', fontWeight: 800, color: 'var(--text-main)', margin: '4px 0 2px' }}>
          {value}
        </div>
        {subtitle && (
          <div style={{ fontSize: '0.825rem', color: 'var(--text-muted)' }}>
            {subtitle}
          </div>
        )}
        {trend && (
          <div style={{ fontSize: '0.8rem', fontWeight: 600, color: trend.color || '#16A34A', marginTop: '4px' }}>
            {trend.text}
          </div>
        )}
      </div>

      {Icon && (
        <div style={{
          width: '44px',
          height: '44px',
          borderRadius: '10px',
          background: `${color}15`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: color
        }}>
          <Icon size={22} />
        </div>
      )}
    </div>
  );
}
