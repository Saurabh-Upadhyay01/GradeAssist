import React from 'react';
import { NavLink } from 'react-router-dom';
import { 
  LayoutDashboard, 
  FilePlus, 
  FileCheck2, 
  UserCheck, 
  History, 
  FileText,
  GraduationCap,
  Sparkles,
  Bot
} from 'lucide-react';

export default function Sidebar({ health }) {
  const isGroqLive = health?.groq_configured;

  const navItems = [
    { to: '/', label: 'Dashboard', icon: LayoutDashboard },
    { to: '/evaluate', label: 'New Evaluation', icon: FilePlus },
    { to: '/results', label: 'Evaluation Results', icon: FileCheck2 },
    { to: '/review', label: 'Teacher Review', icon: UserCheck },
    { to: '/history', label: 'History & Archive', icon: History },
    { to: '/reports', label: 'Official Reports', icon: FileText },
  ];

  return (
    <aside style={{
      width: '260px',
      background: 'var(--bg-sidebar)',
      position: 'fixed',
      top: 0,
      bottom: 0,
      left: 0,
      display: 'flex',
      flexDirection: 'column',
      borderRight: '1px solid #1E293B',
      zIndex: 50,
      padding: '24px 16px'
    }}>
      {/* Brand */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '8px', padding: '0 8px' }}>
        <div style={{
          width: '38px',
          height: '38px',
          borderRadius: '10px',
          background: 'linear-gradient(135deg, #2563EB, #1D4ED8)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: '#FFFFFF'
        }}>
          <GraduationCap size={22} />
        </div>
        <div>
          <div style={{ fontSize: '1.2rem', fontWeight: 800, color: '#F8FAFC', letterSpacing: '-0.02em' }}>
            GradeAssist
          </div>
          <div style={{ fontSize: '0.725rem', color: '#64748B', fontWeight: 500 }}>
            AI Grading Co-Pilot
          </div>
        </div>
      </div>

      {/* Mode Badge */}
      <div style={{ margin: '14px 8px 24px' }}>
        <div style={{
          display: 'inline-flex',
          alignItems: 'center',
          gap: '6px',
          padding: '4px 10px',
          borderRadius: '9999px',
          fontSize: '0.725rem',
          fontWeight: 600,
          background: isGroqLive ? 'rgba(16, 185, 129, 0.15)' : 'rgba(245, 158, 11, 0.15)',
          color: isGroqLive ? '#34D399' : '#FBBF24',
          border: `1px solid ${isGroqLive ? 'rgba(52, 211, 153, 0.3)' : 'rgba(251, 191, 36, 0.3)'}`
        }}>
          <span style={{
            width: '6px',
            height: '6px',
            borderRadius: '50%',
            background: isGroqLive ? '#10B981' : '#F59E0B'
          }}></span>
          {isGroqLive ? 'Live Groq AI Engine' : 'Demo Mode Active'}
        </div>
      </div>

      {/* Navigation */}
      <nav style={{ display: 'flex', flexDirection: 'column', gap: '4px', flex: 1 }}>
        <div style={{ fontSize: '0.7rem', fontWeight: 700, textTransform: 'uppercase', color: '#475569', letterSpacing: '0.05em', padding: '0 10px 6px' }}>
          Menu
        </div>
        {navItems.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === '/'}
              style={({ isActive }) => ({
                display: 'flex',
                alignItems: 'center',
                gap: '12px',
                padding: '10px 14px',
                borderRadius: '8px',
                fontSize: '0.9rem',
                fontWeight: isActive ? 600 : 500,
                color: isActive ? '#FFFFFF' : '#94A3B8',
                background: isActive ? '#1E293B' : 'transparent',
                borderLeft: isActive ? '3px solid #2563EB' : '3px solid transparent',
                textDecoration: 'none',
                transition: 'all 0.15s ease'
              })}
            >
              <Icon size={18} />
              {item.label}
            </NavLink>
          );
        })}
      </nav>

      {/* Multi-Agent Architecture Footer Card */}
      <div style={{
        background: '#1E293B',
        borderRadius: '10px',
        padding: '14px',
        border: '1px solid #334155'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: '#60A5FA', fontSize: '0.8rem', fontWeight: 700, marginBottom: '4px' }}>
          <Bot size={14} />
          <span>7 LangGraph Agents</span>
        </div>
        <p style={{ fontSize: '0.75rem', color: '#94A3B8', margin: 0, lineHeight: 1.4 }}>
          Audited by Consistency, Integrity, and Verifier agents with teacher final authority.
        </p>
      </div>
    </aside>
  );
}
