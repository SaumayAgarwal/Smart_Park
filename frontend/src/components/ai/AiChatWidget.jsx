import React, { useState, useEffect, useRef } from 'react';
import { aiService } from '../../services/aiService';
import { useAuth } from '../../context/AuthContext';

export default function AiChatWidget() {
  const { user, isAuthenticated } = useAuth();
  const [isOpen, setIsOpen] = useState(false);
  const [inputMessage, setInputMessage] = useState('');
  const [messages, setMessages] = useState([
    {
      id: 'welcome',
      role: 'assistant',
      content: `Hello ${user?.name || 'there'}! 👋 I am your SmartPark AI Operations & Support Agent. I can check policies, look up your bookings, check wallet balances, process cancellations, and connect you with support. How can I help you today?`,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    },
  ]);
  const [isLoading, setIsLoading] = useState(false);
  const [conversationId, setConversationId] = useState(null);
  const [pendingConfirmation, setPendingConfirmation] = useState(null);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    if (isOpen) {
      scrollToBottom();
    }
  }, [messages, isOpen]);

  useEffect(() => {
    const handleToggle = () => setIsOpen((prev) => !prev);
    window.addEventListener('toggle-ai-chat', handleToggle);
    return () => window.removeEventListener('toggle-ai-chat', handleToggle);
  }, []);

  const handleSendMessage = async (textToSend = null, confirmationAction = null) => {
    const text = textToSend || inputMessage.trim();
    if (!text && !confirmationAction) return;

    if (!confirmationAction) {
      setInputMessage('');
    }

    const userMsgId = `msg_${Date.now()}`;
    const newMsg = {
      id: userMsgId,
      role: 'user',
      content: confirmationAction ? `[${confirmationAction} Action]` : text,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    };

    setMessages((prev) => [...prev, newMsg]);
    setIsLoading(true);

    try {
      const response = await aiService.sendMessage(
        confirmationAction ? '' : text,
        conversationId,
        confirmationAction
      );

      if (response.conversationId) {
        setConversationId(response.conversationId);
      }

      const botMsg = {
        id: `msg_bot_${Date.now()}`,
        role: 'assistant',
        content: response.message,
        intent: response.intent,
        citations: response.citations || [],
        actionResult: response.actionResult,
        requiresConfirmation: response.requiresConfirmation,
        confirmationContext: response.confirmationContext,
        escalated: response.escalated,
        ticketId: response.ticketId,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };

      if (response.requiresConfirmation && response.confirmationContext) {
        setPendingConfirmation(response.confirmationContext);
      } else {
        setPendingConfirmation(null);
      }

      setMessages((prev) => [...prev, botMsg]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          id: `msg_err_${Date.now()}`,
          role: 'assistant',
          content: `⚠️ Error: ${err.message || 'Unable to reach SmartPark AI service. Please check your network or create a support ticket.'}`,
          isError: true,
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        },
      ]);
      setPendingConfirmation(null);
    } finally {
      setIsLoading(false);
    }
  };

  const handleQuickPrompt = (prompt) => {
    handleSendMessage(prompt);
  };

  const handleConfirmation = (action) => {
    handleSendMessage(null, action);
  };

  return (
    <div className="ai-widget-container">
      {/* ─── Floating Launcher Button ────────────────────────────────────── */}
      {!isOpen && (
        <button
          onClick={() => setIsOpen(true)}
          className="ai-launcher-btn"
          aria-label="Open AI Assistant"
        >
          <div className="ai-launcher-icon-wrap">
            <span>🤖</span>
            <span className="ai-pulse-dot"></span>
          </div>
          <span>SmartPark AI</span>
        </button>
      )}

      {/* ─── AI Chat Window ────────────────────────────────────────────── */}
      {isOpen && (
        <div className="ai-chat-window">
          {/* Header */}
          <div className="ai-chat-header">
            <div className="ai-header-info">
              <div className="ai-avatar">
                <span>🤖</span>
                <span className="ai-avatar-status"></span>
              </div>
              <div className="ai-header-text">
                <h3>
                  SmartPark AI Agent
                  <span className="ai-badge-rag">RAG Ops</span>
                </h3>
                <p>Deterministic Operations & Support</p>
              </div>
            </div>

            <button
              onClick={() => setIsOpen(false)}
              className="ai-close-btn"
              aria-label="Close Chat"
            >
              ✕
            </button>
          </div>

          {/* Quick Prompts Bar */}
          <div className="ai-quick-prompts">
            <button
              onClick={() => handleQuickPrompt('What is the cancellation & refund policy?')}
              className="ai-chip-btn"
            >
              📜 Refund Policy
            </button>
            <button
              onClick={() => handleQuickPrompt('Check my wallet balance')}
              className="ai-chip-btn"
            >
              💳 Wallet
            </button>
            <button
              onClick={() => handleQuickPrompt('List my bookings')}
              className="ai-chip-btn"
            >
              📋 My Bookings
            </button>
            <button
              onClick={() => handleQuickPrompt('I want to speak with human support')}
              className="ai-chip-btn"
            >
              🚨 Support
            </button>
          </div>

          {/* Message List */}
          <div className="ai-messages-area">
            {messages.map((m) => (
              <div
                key={m.id}
                className={`ai-msg-row ${m.role === 'user' ? 'user' : 'assistant'}`}
              >
                <div
                  className={`ai-bubble ${
                    m.role === 'user'
                      ? 'user'
                      : m.isError
                      ? 'error'
                      : 'assistant'
                  }`}
                >
                  <p>{m.content}</p>

                  {/* Policy Citation Badges */}
                  {m.citations && m.citations.length > 0 && (
                    <div className="ai-citations">
                      <span>📚 Sources:</span>
                      {m.citations.map((c, i) => (
                        <span key={i} className="ai-citation-tag">
                          {c}
                        </span>
                      ))}
                    </div>
                  )}

                  {/* Action Confirmation Banner */}
                  {m.requiresConfirmation && m.confirmationContext && (
                    <div className="ai-confirm-box">
                      <div className="ai-confirm-title">
                        <span>⚠️</span>
                        <span>Explicit Confirmation Required</span>
                      </div>
                      <p className="ai-confirm-detail">
                        Action: <strong>{m.confirmationContext.action}</strong> (ID: {m.confirmationContext.resourceId || 'N/A'})
                      </p>
                      <div className="ai-confirm-actions">
                        <button
                          onClick={() => handleConfirmation('CONFIRM')}
                          className="ai-confirm-btn yes"
                        >
                          ✓ Confirm & Execute
                        </button>
                        <button
                          onClick={() => handleConfirmation('CANCEL')}
                          className="ai-confirm-btn no"
                        >
                          ✕ Reject
                        </button>
                      </div>
                    </div>
                  )}
                </div>
                <span className="ai-timestamp">{m.timestamp}</span>
              </div>
            ))}

            {isLoading && (
              <div className="ai-loading-indicator">
                <div className="ai-dot-flashing">
                  <div className="ai-dot"></div>
                  <div className="ai-dot"></div>
                  <div className="ai-dot"></div>
                </div>
                <span>Reasoning with RAG & tool guardrails...</span>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Input Footer */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleSendMessage();
            }}
            className="ai-chat-input-form"
          >
            <input
              type="text"
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              placeholder="Ask about policies, bookings, wallet..."
              disabled={isLoading}
              className="ai-chat-input"
            />
            <button
              type="submit"
              disabled={isLoading || !inputMessage.trim()}
              className="ai-chat-submit"
            >
              ➤
            </button>
          </form>
        </div>
      )}
    </div>
  );
}

