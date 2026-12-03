const express = require('express');
const router = express.Router();
const supportController = require('../controllers/supportController');
const { authenticateToken } = require('../middleware/authMiddleware');
const { requireRole } = require('../middleware/roleGuard');

// All support routes require authentication
router.use(authenticateToken);

router.post('/tickets', supportController.createTicket);
router.get('/tickets/my', supportController.getMyTickets);
router.get('/tickets/:id', supportController.getTicketDetails);
router.put('/tickets/:id/status', requireRole('ADMIN'), supportController.updateTicketStatus);

module.exports = router;
