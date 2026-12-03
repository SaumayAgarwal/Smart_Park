import { request } from './apiClient';

export const aiService = {
  /**
   * Sends a message or confirmation response to the AI Operations & Support Agent.
   * @param {string} message - User message text
   * @param {string|null} conversationId - Session ID
   * @param {string|null} confirmationAction - "CONFIRM" or "CANCEL" if responding to a prompt
   */
  async sendMessage(message, conversationId = null, confirmationAction = null) {
    return request('/ai/chat', {
      method: 'POST',
      body: JSON.stringify({
        message,
        conversationId,
        confirmationAction,
      }),
    });
  },
};
