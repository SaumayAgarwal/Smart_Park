const client = require('prom-client');

client.collectDefaultMetrics({
  prefix: 'smartpark_',
});

const httpRequestsTotal = new client.Counter({
  name: 'smartpark_http_requests_total',
  help: 'Total number of HTTP requests',
  labelNames: ['method', 'route', 'status_code'],
});

const httpRequestDuration = new client.Histogram({
  name: 'smartpark_http_request_duration_seconds',
  help: 'HTTP request duration in seconds',
  labelNames: ['method', 'route', 'status_code'],
  buckets: [
    0.005,
    0.01,
    0.025,
    0.05,
    0.1,
    0.25,
    0.5,
    1,
    2,
  ],
});

module.exports = {
  client,
  httpRequestsTotal,
  httpRequestDuration,
};