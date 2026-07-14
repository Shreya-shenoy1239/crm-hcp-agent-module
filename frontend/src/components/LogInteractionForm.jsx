import React, { useState, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { createInteraction, fetchInteractions, fetchProducts } from '../store/crmSlice';
import {
  ClipboardList, MapPin, Clock, Calendar, Pill,
  MessageSquare, AlertCircle, Package, CheckCircle, Loader
} from 'lucide-react';
import toast from 'react-hot-toast';

const INTERACTION_TYPES = [
  { value: 'in_person', label: '🤝 In-Person Visit' },
  { value: 'phone', label: '📞 Phone Call' },
  { value: 'email', label: '📧 Email' },
  { value: 'virtual', label: '💻 Virtual Meeting' },
];

function TagInput({ value, onChange, placeholder, suggestions = [] }) {
  const [input, setInput] = useState('');
  const [showSugg, setShowSugg] = useState(false);

  const addTag = (tag) => {
    const trimmed = tag.trim();
    if (trimmed && !value.includes(trimmed)) {
      onChange([...value, trimmed]);
    }
    setInput('');
    setShowSugg(false);
  };

  const removeTag = (idx) => {
    onChange(value.filter((_, i) => i !== idx));
  };

  const filtered = suggestions.filter(s =>
    s.toLowerCase().includes(input.toLowerCase()) && !value.includes(s)
  );

  return (
    <div style={{ position: 'relative' }}>
      <div className="tags-input" onClick={() => document.getElementById('tag-inp')?.focus()}>
        {value.map((tag, i) => (
          <span key={i} className="tag">
            {tag}
            <span className="tag-remove" onClick={() => removeTag(i)}>×</span>
          </span>
        ))}
        <input
          id="tag-inp"
          className="tags-text-input"
          placeholder={value.length === 0 ? placeholder : ''}
          value={input}
          onChange={e => { setInput(e.target.value); setShowSugg(true); }}
          onKeyDown={e => {
            if ((e.key === 'Enter' || e.key === ',') && input) {
              e.preventDefault();
              addTag(input);
            }
            if (e.key === 'Backspace' && !input && value.length > 0) {
              onChange(value.slice(0, -1));
            }
          }}
          onFocus={() => setShowSugg(true)}
          onBlur={() => setTimeout(() => setShowSugg(false), 150)}
        />
      </div>
      {showSugg && filtered.length > 0 && (
        <div style={{
          position: 'absolute',
          top: '100%',
          left: 0,
          right: 0,
          background: 'var(--bg-card)',
          border: '1px solid var(--border)',
          borderRadius: 8,
          zIndex: 10,
          boxShadow: 'var(--shadow-card)',
          maxHeight: 160,
          overflowY: 'auto',
        }}>
          {filtered.map((s, i) => (
            <div
              key={i}
              style={{ padding: '7px 12px', cursor: 'pointer', fontSize: 12, transition: 'background 0.15s' }}
              onMouseDown={() => addTag(s)}
              onMouseEnter={e => e.currentTarget.style.background = 'var(--bg-card-hover)'}
              onMouseLeave={e => e.currentTarget.style.background = 'transparent'}
            >
              {s}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

const defaultForm = {
  interaction_type: 'in_person',
  products_discussed: [],
  discussion_summary: '',
  sentiment: 'neutral',
  concerns_raised: '',
  samples_provided: [],
  follow_up_date: '',
  follow_up_notes: '',
  raw_notes: '',
  location: '',
  duration_minutes: '',
  rep_name: 'Field Rep',
};

export default function LogInteractionForm() {
  const dispatch = useDispatch();
  const { selectedHCP, products, isLoading } = useSelector(s => s.crm);
  const [form, setForm] = useState(defaultForm);
  const [submitting, setSubmitting] = useState(false);
  const [submitted, setSubmitted] = useState(false);

  const productNames = products.map(p => p.name);

  useEffect(() => {
    dispatch(fetchProducts());
  }, [dispatch]);

  const set = (field, value) => setForm(f => ({ ...f, [field]: value }));

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!selectedHCP) {
      toast.error('Please select an HCP from the sidebar first!');
      return;
    }

    setSubmitting(true);
    try {
      const payload = {
        ...form,
        hcp_id: selectedHCP.id,
        duration_minutes: form.duration_minutes ? parseInt(form.duration_minutes) : null,
      };

      await dispatch(createInteraction(payload)).unwrap();
      await dispatch(fetchInteractions(selectedHCP.id));

      toast.success(`✅ Interaction with ${selectedHCP.name} logged successfully!`);
      setForm(defaultForm);
      setSubmitted(true);
      setTimeout(() => setSubmitted(false), 3000);
    } catch (err) {
      toast.error('Failed to log interaction. Please try again.');
    } finally {
      setSubmitting(false);
    }
  };

  if (!selectedHCP) {
    return (
      <div className="form-panel">
        <div className="empty-state" style={{ marginTop: 80 }}>
          <div className="empty-state-icon">👈</div>
          <h3>Select an HCP to Begin</h3>
          <p>Choose a Healthcare Professional from the sidebar to log an interaction</p>
        </div>
      </div>
    );
  }

  return (
    <div className="form-panel">
      <form onSubmit={handleSubmit}>
        {/* Interaction Type */}
        <div className="card">
          <div className="card-title">
            <ClipboardList size={16} className="card-title-icon" />
            Interaction Details
          </div>

          <div className="form-grid" style={{ marginBottom: 14 }}>
            <div className="form-group">
              <label>Interaction Type</label>
              <div className="select-wrapper">
                <select value={form.interaction_type} onChange={e => set('interaction_type', e.target.value)}>
                  {INTERACTION_TYPES.map(t => (
                    <option key={t.value} value={t.value}>{t.label}</option>
                  ))}
                </select>
              </div>
            </div>
            <div className="form-group">
              <label>Representative Name</label>
              <input
                type="text"
                value={form.rep_name}
                onChange={e => set('rep_name', e.target.value)}
                placeholder="Your name"
              />
            </div>
          </div>

          <div className="form-grid">
            <div className="form-group">
              <label><MapPin size={11} style={{ display:'inline', marginRight:3 }} />Location</label>
              <input
                type="text"
                value={form.location}
                onChange={e => set('location', e.target.value)}
                placeholder="e.g. Apollo Hospitals, Room 302"
              />
            </div>
            <div className="form-group">
              <label><Clock size={11} style={{ display:'inline', marginRight:3 }} />Duration (minutes)</label>
              <input
                type="number"
                value={form.duration_minutes}
                onChange={e => set('duration_minutes', e.target.value)}
                placeholder="e.g. 30"
                min="1"
              />
            </div>
          </div>
        </div>

        {/* Products & Samples */}
        <div className="card">
          <div className="card-title">
            <Pill size={16} className="card-title-icon" />
            Products & Samples
          </div>

          <div className="form-group" style={{ marginBottom: 14 }}>
            <label>Products Discussed</label>
            <TagInput
              value={form.products_discussed}
              onChange={v => set('products_discussed', v)}
              placeholder="Type product name and press Enter..."
              suggestions={productNames}
            />
          </div>

          <div className="form-group">
            <label><Package size={11} style={{ display:'inline', marginRight:3 }} />Samples Provided</label>
            <TagInput
              value={form.samples_provided}
              onChange={v => set('samples_provided', v)}
              placeholder="e.g. Cardivex 5mg x10..."
              suggestions={productNames.map(p => `${p} - Sample Pack`)}
            />
          </div>
        </div>

        {/* Discussion */}
        <div className="card">
          <div className="card-title">
            <MessageSquare size={16} className="card-title-icon" />
            Discussion Summary
          </div>

          <div className="form-group" style={{ marginBottom: 14 }}>
            <label>Professional Summary</label>
            <textarea
              value={form.discussion_summary}
              onChange={e => set('discussion_summary', e.target.value)}
              placeholder="Describe the key discussion points and outcomes..."
              rows={3}
            />
          </div>

          <div className="form-group" style={{ marginBottom: 14 }}>
            <label>HCP Sentiment</label>
            <div className="sentiment-group">
              {['positive', 'neutral', 'negative'].map(s => (
                <button
                  key={s}
                  type="button"
                  className={`sentiment-btn ${s} ${form.sentiment === s ? 'active' : ''}`}
                  onClick={() => set('sentiment', s)}
                >
                  {s === 'positive' ? '😊 Positive' : s === 'neutral' ? '😐 Neutral' : '😞 Negative'}
                </button>
              ))}
            </div>
          </div>

          <div className="form-group">
            <label><AlertCircle size={11} style={{ display:'inline', marginRight:3 }} />Concerns / Objections Raised</label>
            <textarea
              value={form.concerns_raised}
              onChange={e => set('concerns_raised', e.target.value)}
              placeholder="Note any concerns, objections, or questions raised by the HCP..."
              rows={2}
            />
          </div>
        </div>

        {/* Follow-up */}
        <div className="card">
          <div className="card-title">
            <Calendar size={16} className="card-title-icon" />
            Follow-up Planning
          </div>

          <div className="form-grid" style={{ marginBottom: 14 }}>
            <div className="form-group">
              <label>Follow-up Date</label>
              <input
                type="date"
                value={form.follow_up_date}
                onChange={e => set('follow_up_date', e.target.value)}
              />
            </div>
            <div className="form-group">
              <label>Follow-up Notes</label>
              <input
                type="text"
                value={form.follow_up_notes}
                onChange={e => set('follow_up_notes', e.target.value)}
                placeholder="e.g. Send clinical trial data PDF"
              />
            </div>
          </div>

          <div className="form-group">
            <label>Raw Notes (Optional)</label>
            <textarea
              value={form.raw_notes}
              onChange={e => set('raw_notes', e.target.value)}
              placeholder="Dump your raw notes here — the AI will summarize them for you..."
              rows={2}
            />
          </div>
        </div>

        {/* Submit */}
        <div style={{ display: 'flex', gap: 10, paddingBottom: 24 }}>
          <button
            type="submit"
            className="btn btn-primary w-full"
            disabled={submitting}
            style={{ padding: '12px' }}
          >
            {submitting ? (
              <><div className="spinner" /> Logging Interaction...</>
            ) : submitted ? (
              <><CheckCircle size={16} /> Logged Successfully!</>
            ) : (
              <><ClipboardList size={16} /> Log Interaction with {selectedHCP.name}</>
            )}
          </button>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => setForm(defaultForm)}
            style={{ minWidth: 100 }}
          >
            Reset
          </button>
        </div>
      </form>
    </div>
  );
}
