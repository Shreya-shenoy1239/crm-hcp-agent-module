import React, { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { setActiveTab, setSelectedInteraction } from './store/crmSlice';
import HCPSidebar from './components/HCPSidebar';
import LogInteractionForm from './components/LogInteractionForm';
import ChatInterface from './components/ChatInterface';
import InteractionHistory from './components/InteractionHistory';
import {
  FileText, MessageSquare, Shield, Users,
  Heart, X, Info, HelpCircle
} from 'lucide-react';

function InteractionDetailModal({ interaction, onClose }) {
  if (!interaction) return null;

  return (
    <div style={{
      position: 'fixed',
      top: 0,
      left: 0,
      right: 0,
      bottom: 0,
      background: 'rgba(5, 8, 16, 0.85)',
      backdropFilter: 'blur(8px)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      zIndex: 1000,
      animation: 'fadeIn 0.25s ease',
    }}>
      <div className="card" style={{
        width: '90%',
        maxWidth: '600px',
        maxHeight: '90vh',
        overflowY: 'auto',
        border: '1px solid var(--border-light)',
        boxShadow: '0 10px 40px rgba(0, 0, 0, 0.6)',
        padding: '24px',
        position: 'relative',
      }}>
        <button
          className="btn-icon"
          onClick={onClose}
          style={{ position: 'absolute', top: 16, right: 16, border: 'none', background: 'none' }}
        >
          <X size={18} />
        </button>

        <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 20 }}>
          <div style={{
            padding: 8,
            background: 'rgba(59, 130, 246, 0.15)',
            color: 'var(--accent-blue-light)',
            borderRadius: 8
          }}>
            <FileText size={20} />
          </div>
          <div>
            <h3 style={{ fontSize: 16, fontWeight: 700 }}>Interaction Details</h3>
            <p style={{ fontSize: 11, color: 'var(--text-muted)' }}>ID: #{interaction.id} · Logged by {interaction.rep_name}</p>
          </div>
        </div>

        <div className="divider" style={{ margin: '0 0 16px 0' }} />

        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          {/* Summary */}
          <div>
            <label style={{ display: 'block', marginBottom: 4 }}>Professional Summary</label>
            <div style={{
              background: 'var(--bg-input)',
              border: '1px solid var(--border)',
              borderRadius: 8,
              padding: 12,
              fontSize: 13,
              lineHeight: 1.5
            }}>
              {interaction.discussion_summary || 'No professional summary recorded.'}
            </div>
          </div>

          {/* Details grid */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
            <div className="detail-item">
              <span className="detail-label">HCP Name</span>
              <span className="detail-value">{interaction.hcp_name || 'N/A'}</span>
            </div>
            <div className="detail-item">
              <span className="detail-label">Interaction Type</span>
              <span className="detail-value" style={{ textTransform: 'capitalize' }}>
                {interaction.interaction_type?.replace('_', ' ')}
              </span>
            </div>
            <div className="detail-item">
              <span className="detail-label">Location</span>
              <span className="detail-value">{interaction.location || 'N/A'}</span>
            </div>
            <div className="detail-item">
              <span className="detail-label">Duration</span>
              <span className="detail-value">{interaction.duration_minutes ? `${interaction.duration_minutes} minutes` : 'N/A'}</span>
            </div>
            <div className="detail-item">
              <span className="detail-label">Sentiment</span>
              <span className="detail-value" style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                <span className={`sentiment-dot ${interaction.sentiment}`} />
                {interaction.sentiment?.toUpperCase()}
              </span>
            </div>
            <div className="detail-item">
              <span className="detail-label">Follow-up Date</span>
              <span className="detail-value">{interaction.follow_up_date || 'N/A'}</span>
            </div>
          </div>

          {/* Products discussed */}
          <div>
            <label style={{ display: 'block', marginBottom: 4 }}>Products Discussed</label>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
              {interaction.products_discussed?.length > 0 ? (
                interaction.products_discussed.map((p, i) => (
                  <span key={i} className="tag">{p}</span>
                ))
              ) : (
                <span style={{ fontSize: 12, color: 'var(--text-muted)' }}>None</span>
              )}
            </div>
          </div>

          {/* Samples provided */}
          <div>
            <label style={{ display: 'block', marginBottom: 4 }}>Samples Provided</label>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
              {interaction.samples_provided?.length > 0 ? (
                interaction.samples_provided.map((s, i) => (
                  <span key={i} className="tag" style={{ background: 'rgba(20, 184, 166, 0.15)', color: '#2dd4bf', borderColor: 'rgba(20, 184, 166, 0.3)' }}>{s}</span>
                ))
              ) : (
                <span style={{ fontSize: 12, color: 'var(--text-muted)' }}>None</span>
              )}
            </div>
          </div>

          {/* Concerns raised */}
          {interaction.concerns_raised && (
            <div>
              <label style={{ display: 'block', marginBottom: 4 }}>Concerns / Objections</label>
              <div style={{
                background: 'rgba(239, 68, 68, 0.05)',
                border: '1px solid rgba(239, 68, 68, 0.2)',
                borderRadius: 8,
                padding: 12,
                fontSize: 13,
                color: '#f87171'
              }}>
                {interaction.concerns_raised}
              </div>
            </div>
          )}

          {/* Follow-up notes */}
          {interaction.follow_up_notes && (
            <div>
              <label style={{ display: 'block', marginBottom: 4 }}>Follow-up Action Notes</label>
              <div style={{
                background: 'rgba(20, 184, 166, 0.05)',
                border: '1px solid rgba(20, 184, 166, 0.2)',
                borderRadius: 8,
                padding: 12,
                fontSize: 13,
                color: '#2dd4bf'
              }}>
                {interaction.follow_up_notes}
              </div>
            </div>
          )}

          {/* Raw notes */}
          {interaction.raw_notes && (
            <div>
              <label style={{ display: 'block', marginBottom: 4 }}>Raw Input Notes</label>
              <div style={{
                background: 'var(--bg-input)',
                border: '1px solid var(--border)',
                borderRadius: 8,
                padding: 12,
                fontSize: 12,
                fontFamily: 'monospace',
                color: 'var(--text-secondary)',
                whiteSpace: 'pre-wrap'
              }}>
                {interaction.raw_notes}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default function App() {
  const dispatch = useDispatch();
  const { activeTab, selectedHCP, selectedInteraction } = useSelector(s => s.crm);

  return (
    <div className="app-layout">
      {/* Sidebar */}
      <aside className="sidebar">
        <div className="sidebar-header">
          <div className="brand-logo">
            <div className="brand-icon">🧬</div>
            <span className="brand-name">Aegis CRM</span>
          </div>
          <div className="brand-sub">AI-First HCP Interaction Hub</div>
        </div>

        <div className="sidebar-nav">
          <div className="nav-section-title">Navigation</div>
          <button
            className={`nav-item ${activeTab === 'form' ? 'active' : ''}`}
            onClick={() => dispatch(setActiveTab('form'))}
          >
            <FileText className="nav-item-icon" />
            Structured Log Form
          </button>
          <button
            className={`nav-item ${activeTab === 'chat' ? 'active' : ''}`}
            onClick={() => dispatch(setActiveTab('chat'))}
          >
            <MessageSquare className="nav-item-icon" />
            AI Chat Assistant
          </button>
        </div>

        <div className="divider" style={{ margin: '0' }} />

        {/* HCP Sidebar Selector */}
        <HCPSidebar />
      </aside>

      {/* Main Workspace */}
      <main className="main-content">
        <header className="top-header">
          <div>
            <h1 className="page-title">
              {activeTab === 'form' ? 'Log Interaction Form' : 'AI Interaction Assistant'}
            </h1>
            <p className="page-subtitle">
              {selectedHCP
                ? `Currently logging for: ${selectedHCP.name} (${selectedHCP.specialization})`
                : 'Please select an HCP from the sidebar to start logging details'}
            </p>
          </div>

          <div className="header-actions">
            <div className="mode-toggle">
              <button
                className={`mode-btn ${activeTab === 'form' ? 'active' : ''}`}
                onClick={() => dispatch(setActiveTab('form'))}
              >
                <FileText size={14} /> Form View
              </button>
              <button
                className={`mode-btn ${activeTab === 'chat' ? 'active' : ''}`}
                onClick={() => dispatch(setActiveTab('chat'))}
              >
                <MessageSquare size={14} /> AI Chat
              </button>
            </div>
          </div>
        </header>

        {/* Context panel if HCP selected */}
        {selectedHCP && (
          <div style={{ padding: '20px 24px 0 24px', flexShrink: 0 }}>
            <div className="hcp-profile-card">
              <div className="hcp-profile-header">
                <div
                  className="hcp-profile-avatar"
                  style={{
                    background: 'var(--gradient-primary)',
                    boxShadow: '0 4px 12px rgba(59,130,246,0.2)'
                  }}
                >
                  {selectedHCP.name.split(' ').map(w => w[0]).slice(0, 2).join('').toUpperCase()}
                </div>
                <div>
                  <h3 className="hcp-profile-name">{selectedHCP.name}</h3>
                  <p className="hcp-profile-spec">{selectedHCP.specialization} · {selectedHCP.hospital}</p>
                </div>
                <div style={{ marginLeft: 'auto' }}>
                  <span className={`prescribing-badge ${selectedHCP.prescribing_level || 'medium'}`}>
                    {selectedHCP.prescribing_level?.toUpperCase()} PRESCRIBER
                  </span>
                </div>
              </div>

              <div className="hcp-profile-details">
                <div className="detail-item">
                  <span className="detail-label">City</span>
                  <span className="detail-value">{selectedHCP.city || 'N/A'}</span>
                </div>
                <div className="detail-item">
                  <span className="detail-label">Contact</span>
                  <span className="detail-value">{selectedHCP.email || selectedHCP.phone || 'N/A'}</span>
                </div>
              </div>
            </div>
          </div>
        )}

        <div className="content-area">
          {activeTab === 'form' ? <LogInteractionForm /> : <ChatInterface />}
          <InteractionHistory />
        </div>
      </main>

      {/* Detail Modal */}
      {selectedInteraction && (
        <InteractionDetailModal
          interaction={selectedInteraction}
          onClose={() => dispatch(setSelectedInteraction(null))}
        />
      )}
    </div>
  );
}
