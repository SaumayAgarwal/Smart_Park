const { prisma } = require('../config/db');

const HOLD_MINUTES = Number(process.env.BOOKING_HOLD_MINUTES || 5);
const HOLD_MS = HOLD_MINUTES * 60 * 1000;

/**
 * Computes the hold expiration ISO timestamp from a booking's creation time.
 */
function getLockExpiresAt(createdAt) {
  const base = createdAt ? new Date(createdAt).getTime() : Date.now();
  return new Date(base + HOLD_MS).toISOString();
}

/**
 * Marks stale PENDING / PAYMENT_PENDING bookings older than HOLD_MINUTES as EXPIRED
 * so abandoned holds release capacity for other drivers.
 */
async function expireStalePendingBookings(spotId = null) {
  try {
    const cutoff = new Date(Date.now() - HOLD_MS);
    const where = {
      status: { in: ['PENDING', 'PAYMENT_PENDING'] },
      createdAt: { lt: cutoff },
    };
    if (spotId !== null && spotId !== undefined) {
      where.parkingSpotId = BigInt(spotId);
    }

    const result = await prisma.booking.updateMany({
      where,
      data: { status: 'EXPIRED' },
    });

    if (result.count > 0) {
      console.log(`[EXPIRY] Auto-expired ${result.count} stale pending booking(s) older than ${HOLD_MINUTES}m`);
    }
    return result.count;
  } catch (err) {
    console.warn('[EXPIRY] Failed to auto-expire stale bookings:', err.message);
    return 0;
  }
}

/**
 * Starts a periodic background sweep that expires unpaid bookings.
 */
function startBookingExpiryScheduler(intervalMs = 30000) {
  const timer = setInterval(() => {
    expireStalePendingBookings();
  }, intervalMs);
  if (typeof timer.unref === 'function') {
    timer.unref();
  }
  return timer;
}

module.exports = {
  HOLD_MINUTES,
  getLockExpiresAt,
  expireStalePendingBookings,
  startBookingExpiryScheduler,
};
