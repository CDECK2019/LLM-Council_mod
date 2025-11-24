import { useState, useEffect } from 'react';
import { X } from 'lucide-react';
import './Sidebar.css';

export default function Sidebar({
  conversations,
  currentConversationId,
  onSelectConversation,
  onNewConversation,
  isVisible,
  onClose,
}) {
  return (
    <>
      {isVisible && <div className="sidebar-overlay" onClick={onClose} />}
      <div className={`sidebar ${isVisible ? 'visible' : ''}`}>
        <div className="sidebar-header">
          <div className="sidebar-header-top">
            <h1>LLM Council</h1>
            <button className="close-sidebar-btn" onClick={onClose} aria-label="Close sidebar">
              <X size={20} />
            </button>
          </div>
          <button className="new-conversation-btn" onClick={onNewConversation}>
            + New Conversation
          </button>
        </div>

        <div className="conversation-list">
          {conversations.length === 0 ? (
            <div className="no-conversations">No conversations yet</div>
          ) : (
            conversations.map((conv) => (
              <div
                key={conv.id}
                className={`conversation-item ${conv.id === currentConversationId ? 'active' : ''}`}
                onClick={() => onSelectConversation(conv.id)}
              >
                <div className="conversation-title">
                  {conv.title || `Conversation ${conv.id.slice(0, 8)}`}
                </div>
                <div className="conversation-meta">
                  {conv.message_count || 0} messages
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </>
  );
}
