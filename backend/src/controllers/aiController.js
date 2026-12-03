const http = require('http');
const https = require('https');

const AI_SERVICE_URL = (process.env.AI_SERVICE_URL || 'http://localhost:8000').replace(/\/+$/, '');

class AiController {
  // POST /api/ai/chat
  async chat(req, res, next) {
    try {
      const { message, conversationId, confirmationAction } = req.body;

      if (!message && !confirmationAction) {
        return res.status(400).json({
          success: false,
          message: 'Message or confirmationAction is required',
        });
      }

      // Build trusted user context from authenticated JWT
      const userContext = {
        id: Number(req.user.id),
        email: req.user.email,
        name: req.user.name,
        role: req.user.role,
        walletBalance: Number(req.user.walletBalance || 0),
      };

      const payload = JSON.stringify({
        message: message || '',
        conversationId: conversationId || null,
        confirmationAction: confirmationAction || null,
        user: userContext,
      });

      const parsedUrl = new URL(`${AI_SERVICE_URL}/api/chat`);
      const authHeader = req.headers['authorization'] || '';
      const isHttps = parsedUrl.protocol === 'https:';
      const transport = isHttps ? https : http;

      const options = {
        hostname: parsedUrl.hostname,
        port: parsedUrl.port || (isHttps ? 443 : 80),
        path: parsedUrl.pathname + (parsedUrl.search || ''),
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Content-Length': Buffer.byteLength(payload),
          'Authorization': authHeader,
          'X-User-Id': String(userContext.id),
          'X-User-Role': userContext.role,
        },
        timeout: 60000,
      };

      const aiReq = transport.request(options, (aiRes) => {
        let responseBody = '';
        aiRes.on('data', (chunk) => {
          responseBody += chunk;
        });

        aiRes.on('end', () => {
          try {
            const data = JSON.parse(responseBody);
            res.status(aiRes.statusCode || 200).json(data);
          } catch (e) {
            res.status(aiRes.statusCode || 500).json({
              success: false,
              message: 'Invalid response from AI Service',
              raw: responseBody,
            });
          }
        });
      });

      aiReq.on('error', (err) => {
        console.warn('⚠️ AI Service unreachable:', err.message);
        res.status(503).json({
          success: false,
          message: 'AI Service is currently offline or unreachable. Please try again or create a support ticket directly.',
          error: err.message,
        });
      });

      aiReq.on('timeout', () => {
        aiReq.destroy();
        res.status(504).json({
          success: false,
          message: 'AI Service request timed out. Please try again in a few moments.',
        });
      });

      aiReq.write(payload);
      aiReq.end();
    } catch (err) {
      next(err);
    }
  }
}

module.exports = new AiController();
