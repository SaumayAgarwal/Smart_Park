import { request } from './apiClient';

export const supportService = {
  async createTicket(ticketData) {
    return request('/support/tickets', {
      method: 'POST',
      body: JSON.stringify(ticketData),
    });
  },

  async getMyTickets() {
    return request('/support/tickets/my', {
      method: 'GET',
    });
  },

  async getTicketDetails(ticketId) {
    return request(`/support/tickets/${ticketId}`, {
      method: 'GET',
    });
  },
};
