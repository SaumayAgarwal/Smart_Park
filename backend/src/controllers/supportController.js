const { prisma } = require('../config/db');

class SupportController {
  // POST /api/support/tickets
  async createTicket(req, res, next) {
    try {
      const userId = req.user.id;
      const { bookingId, category, priority, description, aiSummary, aiConfidence } = req.body;

      if (!description || description.trim().length === 0) {
        return res.status(400).json({ success: false, message: 'Ticket description is required' });
      }

      let validBookingId = null;
      if (bookingId) {
        const parsedBookingId = BigInt(bookingId);
        const booking = await prisma.booking.findUnique({
          where: { id: parsedBookingId },
        });
        if (booking && (booking.userId === userId || req.user.role === 'ADMIN')) {
          validBookingId = parsedBookingId;
        }
      }

      const validCategories = ['BOOKING', 'PAYMENT', 'REFUND', 'PARKING', 'TECHNICAL', 'OTHER'];
      const validPriorities = ['LOW', 'MEDIUM', 'HIGH', 'URGENT'];

      const finalCategory = validCategories.includes(category) ? category : 'OTHER';
      const finalPriority = validPriorities.includes(priority) ? priority : 'MEDIUM';

      const ticket = await prisma.supportTicket.create({
        data: {
          userId,
          bookingId: validBookingId,
          category: finalCategory,
          priority: finalPriority,
          description: description.trim(),
          aiSummary: aiSummary ? String(aiSummary).trim() : null,
          aiConfidence: typeof aiConfidence === 'number' ? aiConfidence : null,
          status: 'OPEN',
        },
        include: {
          user: {
            select: { id: true, name: true, email: true },
          },
          booking: {
            select: { id: true, bookingReference: true, status: true },
          },
        },
      });

      res.status(201).json({
        success: true,
        message: 'Support ticket created successfully',
        data: {
          id: Number(ticket.id),
          userId: Number(ticket.userId),
          userName: ticket.user.name,
          userEmail: ticket.user.email,
          bookingId: ticket.bookingId ? Number(ticket.bookingId) : null,
          bookingReference: ticket.booking?.bookingReference || null,
          category: ticket.category,
          priority: ticket.priority,
          description: ticket.description,
          aiSummary: ticket.aiSummary,
          aiConfidence: ticket.aiConfidence,
          status: ticket.status,
          createdAt: ticket.createdAt,
          updatedAt: ticket.updatedAt,
        },
      });
    } catch (err) {
      next(err);
    }
  }

  // GET /api/support/tickets/my
  async getMyTickets(req, res, next) {
    try {
      const userId = req.user.id;

      const tickets = await prisma.supportTicket.findMany({
        where: { userId },
        include: {
          booking: {
            select: { id: true, bookingReference: true, status: true },
          },
        },
        orderBy: { createdAt: 'desc' },
      });

      const data = tickets.map((t) => ({
        id: Number(t.id),
        userId: Number(t.userId),
        bookingId: t.bookingId ? Number(t.bookingId) : null,
        bookingReference: t.booking?.bookingReference || null,
        category: t.category,
        priority: t.priority,
        description: t.description,
        aiSummary: t.aiSummary,
        aiConfidence: t.aiConfidence,
        status: t.status,
        createdAt: t.createdAt,
        updatedAt: t.updatedAt,
        resolvedAt: t.resolvedAt,
      }));

      res.json({
        success: true,
        message: 'Fetched support tickets successfully',
        data,
      });
    } catch (err) {
      next(err);
    }
  }

  // GET /api/support/tickets/:id
  async getTicketDetails(req, res, next) {
    try {
      const id = BigInt(req.params.id);
      const userId = req.user.id;

      const ticket = await prisma.supportTicket.findUnique({
        where: { id },
        include: {
          user: {
            select: { id: true, name: true, email: true, phone: true },
          },
          booking: {
            select: { id: true, bookingReference: true, status: true, amount: true, startTime: true, endTime: true },
          },
        },
      });

      if (!ticket) {
        return res.status(404).json({ success: false, message: 'Support ticket not found' });
      }

      if (ticket.userId !== userId && req.user.role !== 'ADMIN') {
        return res.status(403).json({ success: false, message: 'Unauthorized to view this ticket' });
      }

      res.json({
        success: true,
        message: 'Fetched ticket details successfully',
        data: {
          id: Number(ticket.id),
          userId: Number(ticket.userId),
          userName: ticket.user.name,
          userEmail: ticket.user.email,
          userPhone: ticket.user.phone,
          bookingId: ticket.bookingId ? Number(ticket.bookingId) : null,
          bookingReference: ticket.booking?.bookingReference || null,
          bookingStatus: ticket.booking?.status || null,
          category: ticket.category,
          priority: ticket.priority,
          description: ticket.description,
          aiSummary: ticket.aiSummary,
          aiConfidence: ticket.aiConfidence,
          status: ticket.status,
          createdAt: ticket.createdAt,
          updatedAt: ticket.updatedAt,
          resolvedAt: ticket.resolvedAt,
        },
      });
    } catch (err) {
      next(err);
    }
  }

  // PUT /api/support/tickets/:id/status
  async updateTicketStatus(req, res, next) {
    try {
      const id = BigInt(req.params.id);
      const { status } = req.body;

      const validStatuses = ['OPEN', 'IN_PROGRESS', 'RESOLVED', 'ESCALATED'];
      if (!validStatuses.includes(status)) {
        return res.status(400).json({ success: false, message: 'Invalid ticket status' });
      }

      const ticket = await prisma.supportTicket.findUnique({ where: { id } });
      if (!ticket) {
        return res.status(404).json({ success: false, message: 'Support ticket not found' });
      }

      const updated = await prisma.supportTicket.update({
        where: { id },
        data: {
          status,
          resolvedAt: status === 'RESOLVED' ? new Date() : null,
        },
      });

      res.json({
        success: true,
        message: `Support ticket marked as ${status}`,
        data: {
          id: Number(updated.id),
          status: updated.status,
          resolvedAt: updated.resolvedAt,
        },
      });
    } catch (err) {
      next(err);
    }
  }
}

module.exports = new SupportController();
