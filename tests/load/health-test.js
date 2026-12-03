import http from 'k6/http';
import { check } from 'k6';

export const options = {
  vus: 100,
  duration: '30s',

  thresholds: {
    http_req_failed: ['rate<0.01'],
  },
};

const BASE_URL = 'http://localhost:8080';

const LATITUDE = 28.6139;
const LONGITUDE = 77.2090;

export default function () {
  const response = http.get(
    `${BASE_URL}/api/parking/nearby` +
    `?latitude=${LATITUDE}` +
    `&longitude=${LONGITUDE}` +
    `&radiusKm=5`
  );

  check(response, {
    'status is 200': (r) => r.status === 200,
    'response is successful': (r) => {
      try {
        return r.json('success') === true;
      } catch {
        return false;
      }
    },
  });
}