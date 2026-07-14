import React, { useRef, useEffect, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import {
  sendChatMessage,
  addChatMessage,
  clearChatMessages,
  fetchInteractions,
} from '../store/crmSlice';
import { Send, Bot, User, Trash2, Zap, Wrench } from 'lucide-react';

const SUGGESTIONS = [
  "Log my visit with Dr. Sharma today at Apollo. Discussed Cardivex, she was very interested.",
  "Search for Dr. Patel's profile",
  "Summarize these notes: met doc, showed brochure, seemed interested, wants more data",
  "What should I do next for Dr. Anita Menon?",
  "Edit interaction #1 - change follow up date to next Monday",
];

const TOOL_COLORS = {
  log_interaction: '#22c55e',
  edit_interaction: '#f97316',
  search_hcp_profile: '#3b82f6',
  summarize_notes: '#8b5cf6',
  suggest_next_action: '#14b8a6',
  none: '#6b7280',
};

const TOOL_LABELS = {
  log_interaction: '🔧 log_interaction',
  edit_interaction: '✏️ edit_interaction',
  search_hcp_profile: '🔍 search_hcp_profile',
  summarize_notes: '📝 summarize_notes',
  suggest_next_action: '🎯 suggest_next_action',
  none: '💬 general',
};

function formatTime(iso) {
  if (!iso) return '';
  const d = new Date(iso);
  return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

function TypingIndicator() {
  return (
    <div className="message-row" style={{ alignItems: 'flex-end' }}>
      <div className="message-avatar ai">
        <Bot size={16} color="white" />
      </div>
      <div className="typing-indicator">
        <div className="typing-dot" />
        <div className="typing-dot" />
        <div className="typing-dot" />
      </div>
    </div>
  );
}

function MessageBubble({ msg }) {
  const isAI = msg.role === 'assistant';
  return (
    <div className={`message-row ${isAI ? '' : 'user'}`}>
      <div className={`message-avatar ${isAI ? 'ai' : 'user'}`}>
        {isAI ? <Bot size={16} color="white" /> : <User size={14} color="white" />}
      </div>
      <div>
        <div className={`message-bubble ${isAI ? 'ai' : 'user'}`}>
          {msg.content}
        </div>
        <div className="message-meta" style={{ flexDirection: isAI ? 'row' : 'row-reverse' }}>
          {isAI && msg.tool_used && msg.tool_used !== 'none' && (
            <span
              className="tool-badge"
              style={{
                borderColor: `${TOOL_COLORS[msg.tool_used]}40`,
                background: `${TOOL_COLORS[msg.tool_used]}15`,
                color: TOOL_COLORS[msg.tool_used],
              }}
            >
              <Wrench size={9} />
              {TOOL_LABELS[msg.tool_used] || msg.tool_used}
            </span>
          )}
          <span className="message-time">{formatTime(msg.timestamp)}</span>
        </div>
      </div>
    </div>
  );
}

export default function ChatInterface() {
  const dispatch = useDispatch();
  const { chatMessages, isChatLoading, selectedHCP, sessionId } = useSelector(s => s.crm);
  const [inputText, setInputText] = useState('');
  const messagesEndRef = useRef(null);
  const textareaRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chatMessages, isChatLoading]);

  const handleSend = async () => {
    const text = inputText.trim();
    if (!text || isChatLoading) return;

    dispatch(addChatMessage({
      role: 'user',
      content: text,
      timestamp: new Date().toISOString(),
    }));

    setInputText('');

    await dispatch(sendChatMessage({
      message: text,
      sessionId,
      hcpId: selectedHCP?.id || null,
    }));

    // Refresh interactions after logging
    dispatch(fetchInteractions(selectedHCP?.id || null));
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleSuggestion = (text) => {
    setInputText(text);
    textareaRef.current?.focus();
  };

  const handleClear = () => {
    dispatch(clearChatMessages());
  };

  return (
    <div className="chat-panel">
      {/* Messages */}
      <div className="chat-messages">
        {chatMessages.length === 0 ? (
          <div className="chat-welcome">
            <div className="chat-welcome-icon">
              <Bot size={30} color="white" />
            </div>
            <div>
              <h2>AI CRM Assistant</h2>
              <p style={{ marginTop: 8 }}>
                I can help you log interactions, search HCP profiles, summarize notes,
                and recommend next best actions. Just type naturally!
              </p>
            </div>
            {selectedHCP && (
              <div style={{
                padding: '8px 16px',
                background: 'rgba(59,130,246,0.1)',
                border: '1px solid rgba(59,130,246,0.2)',
                borderRadius: 8,
                fontSize: 12,
                color: '#60a5fa',
              }}>
                <Zap size={12} style={{ display: 'inline', marginRight: 4 }} />
                Context: <strong>{selectedHCP.name}</strong> selected
              </div>
            )}
            <div className="chat-suggestions">
              {SUGGESTIONS.map((s, i) => (
                <button key={i} className="chat-suggestion" onClick={() => handleSuggestion(s)}>
                  {s.length > 55 ? s.slice(0, 52) + '…' : s}
                </button>
              ))}
            </div>
          </div>
        ) : (
          <>
            {chatMessages.map((msg, i) => (
              <MessageBubble key={i} msg={msg} />
            ))}
            {isChatLoading && <TypingIndicator />}
          </>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="chat-input-area">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
          <span style={{ fontSize: 11, color: 'var(--text-muted)' }}>
            {selectedHCP
              ? `🩺 Talking about: ${selectedHCP.name}`
              : 'Select an HCP from sidebar for context'}
          </span>
          {chatMessages.length > 0 && (
            <button className="btn btn-sm btn-secondary" onClick={handleClear}>
              <Trash2 size={11} /> Clear
            </button>
          )}
        </div>
        <div className="chat-input-box">
          <textarea
            ref={textareaRef}
            className="chat-textarea"
            placeholder="Type your message... (Enter to send, Shift+Enter for new line)"
            value={inputText}
            onChange={e => setInputText(e.target.value)}
            onKeyDown={handleKeyDown}
            rows={1}
            style={{ minHeight: 24 }}
          />
          <button
            className="chat-send-btn"
            onClick={handleSend}
            disabled={!inputText.trim() || isChatLoading}
            title="Send message"
          >
            <Send size={16} />
          </button>
        </div>
        <div style={{ marginTop: 8, display: 'flex', gap: 6, flexWrap: 'wrap' }}>
          {Object.entries(TOOL_LABELS).filter(([k]) => k !== 'none').map(([key, label]) => (
            <span
              key={key}
              style={{
                fontSize: 10,
                padding: '2px 6px',
                borderRadius: 4,
                background: `${TOOL_COLORS[key]}15`,
                color: TOOL_COLORS[key],
                border: `1px solid ${TOOL_COLORS[key]}30`,
              }}
            >
              {label}
            </span>
          ))}
        </div>
      </div>
    </div>
  );
}
