import React, { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchInteractions, setSelectedInteraction, deleteInteraction } from '../store/crmSlice';
import { Trash2, ChevronRight, Clock, RefreshCw } from 'lucide-react';
import toast from 'react-hot-toast';

const SENTIMENT_EMOJI = { positive: '😊', neutral: '😐', negative: '😞' };
const TYPE_LABEL = { in_person: '🤝 In-Person', phone: '📞 Phone', email: '📧 Email', virtual: '💻 Virtual' };
const AVATAR_COLORS = ['#3b82f6', '#8b5cf6', '#14b8a6', '#f97316', '#22c55e', '#ec4899'];

function getAvatarColor(name = '') {
  let hash = 0;
  for (let c of name) hash += c.charCodeAt(0);
  return AVATAR_COLORS[hash % AVATAR_COLORS.length];
}

function formatDate(dateStr) {
  if (!dateStr) return null;
  try {
    const d = new Date(dateStr);
    return d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
  } catch { return dateStr; }
}

export default function InteractionHistory() {
  const dispatch = useDispatch();
  const { interactions, selectedHCP, selectedInteraction } = useSelector(s => s.crm);

  useEffect(() => {
    dispatch(fetchInteractions(selectedHCP?.id || null));
  }, [dispatch, selectedHCP]);

  const handleDelete = async (e, id) => {
    e.stopPropagation();
    if (!window.confirm('Delete this interaction?')) return;
    try {
      await dispatch(deleteInteraction(id)).unwrap();
      toast.success('Interaction deleted');
    } catch {
      toast.error('Failed to delete');
    }
  };

  const refresh = () => dispatch(fetchInteractions(selectedHCP?.id || null));

  return (
    <div className="history-panel">
      <div className="panel-header">
        <span className="panel-title">
          Interaction History
          {interactions.length > 0 && (
            <span style={{
              marginLeft: 8,
              padding: '1px 7px',
              background: 'rgba(59,130,246,0.15)',
              color: '#60a5fa',
              borderRadius: 20,
              fontSize: 10,
              fontWeight: 700,
            }}>
              {interactions.length}
            </span>
          )}
        </span>
        <button className="btn-icon" onClick={refresh} title="Refresh">
          <RefreshCw size={13} />
        </button>
      </div>

      <div className="interaction-list">
        {interactions.length === 0 ? (
          <div className="empty-state">
            <div className="empty-state-icon">📋</div>
            <h3>No Interactions Yet</h3>
            <p>Log your first interaction using the form or AI chat</p>
          </div>
        ) : (
          interactions.map(inter => (
            <div
              key={inter.id}
              className={`interaction-card ${selectedInteraction?.id === inter.id ? 'selected' : ''}`}
              onClick={() => dispatch(setSelectedInteraction(inter))}
            >
              <div className="interaction-card-header">
                <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                  <div
                    className="hcp-avatar"
                    style={{
                      background: getAvatarColor(inter.hcp_name || ''),
                      width: 28,
                      height: 28,
                      borderRadius: 8,
                      fontSize: 11,
                    }}
                  >
                    {(inter.hcp_name || 'U').split(' ').map(w => w[0]).slice(0, 2).join('')}
                  </div>
                  <div>
                    <div className="interaction-hcp-name">{inter.hcp_name || 'Unknown HCP'}</div>
                    <div style={{ fontSize: 10, color: 'var(--text-muted)' }}>#{inter.id}</div>
                  </div>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                  <div className={`sentiment-dot ${inter.sentiment || 'neutral'}`} title={inter.sentiment} />
                  <button
                    className="btn-icon"
                    style={{ padding: 4, width: 24, height: 24 }}
                    onClick={e => handleDelete(e, inter.id)}
                    title="Delete"
                  >
                    <Trash2 size={11} />
                  </button>
                </div>
              </div>

              <div className="interaction-summary">
                {inter.discussion_summary || inter.raw_notes || 'No summary available'}
              </div>

              <div className="interaction-tags">
                <span className="interaction-tag tag-type">
                  {TYPE_LABEL[inter.interaction_type] || inter.interaction_type}
                </span>
                {(inter.products_discussed || []).slice(0, 2).map((p, i) => (
                  <span key={i} className="interaction-tag tag-product">{p}</span>
                ))}
                {inter.created_at && (
                  <span className="interaction-tag tag-date">
                    <Clock size={8} style={{ display: 'inline', marginRight: 2 }} />
                    {formatDate(inter.created_at)}
                  </span>
                )}
              </div>

              {inter.follow_up_date && (
                <div style={{
                  marginTop: 8,
                  padding: '4px 8px',
                  background: 'rgba(20,184,166,0.1)',
                  border: '1px solid rgba(20,184,166,0.2)',
                  borderRadius: 6,
                  fontSize: 10,
                  color: '#2dd4bf',
                  display: 'flex',
                  alignItems: 'center',
                  gap: 4,
                }}>
                  📅 Follow-up: {formatDate(inter.follow_up_date)}
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
}
