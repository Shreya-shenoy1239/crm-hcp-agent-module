import React, { useEffect, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchHCPs, setSelectedHCP } from '../store/crmSlice';
import { Search, Stethoscope, Activity, Users } from 'lucide-react';

const AVATAR_COLORS = ['#3b82f6', '#8b5cf6', '#14b8a6', '#f97316', '#22c55e', '#ec4899', '#06b6d4', '#f59e0b'];

function getAvatarColor(name = '') {
  let hash = 0;
  for (let c of name) hash += c.charCodeAt(0);
  return AVATAR_COLORS[hash % AVATAR_COLORS.length];
}

function getInitials(name = '') {
  return name.split(' ').map(w => w[0]).slice(0, 2).join('').toUpperCase();
}

export default function HCPSidebar() {
  const dispatch = useDispatch();
  const { hcps, selectedHCP } = useSelector(s => s.crm);
  const [search, setSearch] = useState('');

  useEffect(() => {
    dispatch(fetchHCPs());
  }, [dispatch]);

  useEffect(() => {
    const timer = setTimeout(() => {
      dispatch(fetchHCPs(search));
    }, 300);
    return () => clearTimeout(timer);
  }, [search, dispatch]);

  return (
    <>
      <div className="hcp-search-box">
        <Search className="search-icon" />
        <input
          className="hcp-search-input"
          placeholder="Search HCPs..."
          value={search}
          onChange={e => setSearch(e.target.value)}
        />
      </div>

      <div style={{ padding: '0 16px 8px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <span style={{ fontSize: 10, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.1em', fontWeight: 600 }}>
          HCPs ({hcps.length})
        </span>
        {selectedHCP && (
          <button
            style={{ fontSize: 10, color: 'var(--text-muted)', background: 'none', border: 'none', cursor: 'pointer' }}
            onClick={() => dispatch(setSelectedHCP(null))}
          >
            Clear
          </button>
        )}
      </div>

      <div className="hcp-list">
        {hcps.length === 0 ? (
          <div className="empty-state" style={{ padding: 20 }}>
            <Users size={24} color="var(--text-muted)" />
            <p style={{ fontSize: 11, marginTop: 8 }}>No HCPs found</p>
          </div>
        ) : (
          hcps.map(hcp => (
            <div
              key={hcp.id}
              className={`hcp-item ${selectedHCP?.id === hcp.id ? 'selected' : ''}`}
              onClick={() => dispatch(setSelectedHCP(hcp))}
            >
              <div
                className="hcp-avatar"
                style={{ background: getAvatarColor(hcp.name) }}
              >
                {getInitials(hcp.name)}
              </div>
              <div className="hcp-info">
                <div className="hcp-name">{hcp.name}</div>
                <div className="hcp-spec">
                  <Stethoscope size={9} style={{ display: 'inline', marginRight: 2 }} />
                  {hcp.specialization || 'General'}
                  {hcp.city && ` · ${hcp.city}`}
                </div>
              </div>
              {hcp.prescribing_level && (
                <div
                  style={{
                    width: 6,
                    height: 6,
                    borderRadius: '50%',
                    background: hcp.prescribing_level === 'high' ? '#22c55e' : hcp.prescribing_level === 'medium' ? '#eab308' : '#ef4444',
                    flexShrink: 0,
                    boxShadow: `0 0 6px ${hcp.prescribing_level === 'high' ? '#22c55e' : hcp.prescribing_level === 'medium' ? '#eab308' : '#ef4444'}`,
                  }}
                  title={`${hcp.prescribing_level} prescriber`}
                />
              )}
            </div>
          ))
        )}
      </div>
    </>
  );
}
