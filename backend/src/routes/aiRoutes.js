const express = require('express');
const router = express.Router();
const aiController = require('../controllers/aiController');
const { optionalAuth } = require('../middleware/authMiddleware');

// AI Assistant supports both authenticated users and guest queries
router.use(optionalAuth);

router.post('/chat', aiController.chat);

module.exports = router;
