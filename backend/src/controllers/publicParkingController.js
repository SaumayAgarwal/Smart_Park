const { prisma } = require('../config/db');
const { performance } = require('node:perf_hooks');
const { expireStalePendingBookings } = require('../services/bookingExpiryService');

const EARTH_RADIUS_KM = 6371.0;

function calculateHaversineDistance(lat1, lon1, lat2, lon2) {
  const dLat = ((lat2 - lat1) * Math.PI) / 180;
  const dLon = ((lon2 - lon1) * Math.PI) / 180;

  const a =
    Math.sin(dLat / 2) * Math.sin(dLat / 2) +
    Math.cos((lat1 * Math.PI) / 180) *
      Math.cos((lat2 * Math.PI) / 180) *
      Math.sin(dLon / 2) *
      Math.sin(dLon / 2);

  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  return EARTH_RADIUS_KM * c;
}

class PublicParkingController {
  // GET /api/parking/nearby
  // GET /api/parking/nearby
async searchNearbyParking(req, res, next) {
  try {
    const requestStart = process.hrtime.bigint();

    const lat = parseFloat(req.query.latitude);
    const lon = parseFloat(req.query.longitude);
    const radiusKm = parseFloat(req.query.radiusKm || '10.0');
    const searchTerm = req.query.query || req.query.search || req.query.city || '';

    const maxPrice = req.query.maxPrice
      ? parseFloat(req.query.maxPrice)
      : null;

    const covered =
      req.query.covered === 'true'
        ? true
        : req.query.covered === 'false'
          ? false
          : null;

    const security =
      req.query.security === 'true'
        ? true
        : req.query.security === 'false'
          ? false
          : null;

    const evCharging =
      req.query.evCharging === 'true'
        ? true
        : req.query.evCharging === 'false'
          ? false
          : null;

    const hasCoords = !isNaN(lat) && !isNaN(lon);

    let whereClause = {
      status: 'AVAILABLE',
      ...(maxPrice !== null && {
        pricePerHour: { lte: maxPrice },
      }),
      ...(covered !== null && { covered }),
      ...(security !== null && { securityAvailable: security }),
      ...(evCharging !== null && { evChargingAvailable: evCharging }),
    };

    if (hasCoords) {
      const latDelta = radiusKm / 111.0;
      const lonDelta = radiusKm / (111.0 * Math.cos((lat * Math.PI) / 180));
      whereClause.latitude = { gte: lat - latDelta, lte: lat + latDelta };
      whereClause.longitude = { gte: lon - lonDelta, lte: lon + lonDelta };
    } else if (searchTerm) {
      whereClause.OR = [
        { title: { contains: searchTerm } },
        { address: { contains: searchTerm } },
        { city: { contains: searchTerm } },
        { description: { contains: searchTerm } },
      ];
    }

    const parkingQueryStart = process.hrtime.bigint();
    const spots = await prisma.parkingSpot.findMany({
      where: whereClause,
      take: 20,
    });

    const parkingQueryTime =
      Number(process.hrtime.bigint() - parkingQueryStart) / 1e6;

    // Calculate distance if coordinates were provided
    const nearbySpots = [];
    for (const spot of spots) {
      const exactDistance = hasCoords
        ? calculateHaversineDistance(lat, lon, spot.latitude, spot.longitude)
        : 0.0;

      if (!hasCoords || exactDistance <= radiusKm) {
        nearbySpots.push({
          spot,
          distance: exactDistance,
        });
      }
    }

    // If no nearby spots, return immediately.
    if (nearbySpots.length === 0) {
      return res.json({
        success: true,
        message: 'Found 0 parking spots nearby',
        data: [],
      });
    }

    // --------------------------------------------------
    // 4. Get booking counts for ALL spots in ONE query
    // --------------------------------------------------

    const now = new Date();
    await expireStalePendingBookings();

    const activeStatuses = [
      'PENDING',
      'PAYMENT_PENDING',
      'CONFIRMED',
      'ACTIVE',
    ];

    const spotIds = nearbySpots.map(({ spot }) => spot.id);

    const bookingQueryStart = process.hrtime.bigint();

    const bookingCounts = await prisma.booking.groupBy({
      by: ['parkingSpotId'],

      where: {
        parkingSpotId: {
          in: spotIds,
        },

        status: {
          in: activeStatuses,
        },

        startTime: {
          lte: now,
        },

        endTime: {
          gte: now,
        },
      },

      _count: {
        _all: true,
      },
    });

    const bookingQueryTime =
      Number(process.hrtime.bigint() - bookingQueryStart) / 1e6;

    // --------------------------------------------------
    // 5. Convert booking counts into a Map
    // --------------------------------------------------

    const bookingCountMap = new Map();

    for (const item of bookingCounts) {
      bookingCountMap.set(
        String(item.parkingSpotId),
        item._count._all
      );
    }

    // --------------------------------------------------
    // 6. Build final response
    // --------------------------------------------------

    const results = [];

    for (const { spot, distance } of nearbySpots) {
      const activeBookingsCount =
        bookingCountMap.get(String(spot.id)) || 0;

      const totalCapacity = spot.capacity || 1;

      const available = Math.max(
        0,
        totalCapacity - activeBookingsCount
      );

      if (available <= 0) {
        continue;
      }

      results.push({
        id: Number(spot.id),
        title: spot.title,
        address: spot.address,
        city: spot.city,

        latitude: spot.latitude,
        longitude: spot.longitude,

        pricePerHour: Number(spot.pricePerHour),

        peakPricePerHour: spot.peakPricePerHour
          ? Number(spot.peakPricePerHour)
          : null,

        capacity: spot.capacity,
        availableSpots: available,

        covered: spot.covered,
        securityAvailable: spot.securityAvailable,
        evChargingAvailable: spot.evChargingAvailable,

        imageUrl: spot.imageUrl,
        operatingHours: spot.operatingHours,

        distanceKm:
          Math.round(distance * 10) / 10,
      });
    }

    // Closest parking first
    results.sort(
      (a, b) => a.distanceKm - b.distanceKm
    );

    const totalTime =
      Number(process.hrtime.bigint() - requestStart) / 1e6;

    console.log(
      `[PERF] nearby ` +
      `spots=${spots.length} ` +
      `nearby=${nearbySpots.length} ` +
      `parkingQuery=${parkingQueryTime.toFixed(2)}ms ` +
      `bookingQuery=${bookingQueryTime.toFixed(2)}ms ` +
      `total=${totalTime.toFixed(2)}ms`
    );

    res.json({
      success: true,
      message: `Found ${results.length} parking spots nearby`,
      data: results,
    });

  } catch (err) {
    next(err);
  }
}


 // GET /api/parking/:id
async getParkingDetails(req, res, next) {
  try {
    const id = BigInt(req.params.id);
    const userLat = req.query.userLat ? parseFloat(req.query.userLat) : null;
    const userLon = req.query.userLon ? parseFloat(req.query.userLon) : null;

    // Start performance measurement
    const requestStart = performance.now();

    // Query 1: Fetch parking spot
    const parkingQueryStart = performance.now();

    const spot = await prisma.parkingSpot.findUnique({
      where: { id },
    });

    const parkingQueryEnd = performance.now();

    if (!spot) {
      return res.status(404).json({
        success: false,
        message: 'Parking spot not found'
      });
    }

    let distance = 0.0;
    if (userLat !== null && userLon !== null) {
      distance = calculateHaversineDistance(
        userLat,
        userLon,
        spot.latitude,
        spot.longitude
      );
    }

    const now = new Date();
    const activeStatuses = [
      'PENDING',
      'PAYMENT_PENDING',
      'CONFIRMED',
      'ACTIVE'
    ];

    // Query 2: Count active bookings
    const bookingQueryStart = performance.now();

    const activeBookingsCount = await prisma.booking.count({
      where: {
        parkingSpotId: spot.id,
        status: { in: activeStatuses },
        startTime: { lte: now },
        endTime: { gte: now },
      },
    });

    const bookingQueryEnd = performance.now();

    const requestEnd = performance.now();

    const totalCapacity = spot.capacity || 1;
    const available = Math.max(0, totalCapacity - activeBookingsCount);

    res.json({
      success: true,
      message: 'Fetched parking details successfully',
      data: {
        id: Number(spot.id),
        title: spot.title,
        description: spot.description,
        address: spot.address,
        city: spot.city,
        latitude: spot.latitude,
        longitude: spot.longitude,
        pricePerHour: Number(spot.pricePerHour),
        peakPricePerHour: spot.peakPricePerHour
          ? Number(spot.peakPricePerHour)
          : null,
        capacity: spot.capacity,
        availableSpots: available,
        covered: spot.covered,
        securityAvailable: spot.securityAvailable,
        evChargingAvailable: spot.evChargingAvailable,
        imageUrl: spot.imageUrl,
        operatingHours: spot.operatingHours,
        distanceKm: Math.round(distance * 10) / 10,
      },
    });
  } catch (err) {
    next(err);
  }
}

  // GET /api/parking/:id/availability
  async getSpotAvailability(req, res, next) {
    try {
      const id = BigInt(req.params.id);
      await expireStalePendingBookings(id);
      const now = new Date();
      const activeStatuses = ['PENDING', 'PAYMENT_PENDING', 'CONFIRMED', 'ACTIVE', 'EXTENSION_REQUESTED'];

      const upcomingBookings = await prisma.booking.findMany({
        where: {
          parkingSpotId: id,
          status: { in: activeStatuses },
          endTime: { gt: now },
        },
        orderBy: { startTime: 'asc' },
      });

      const slots = upcomingBookings.map((b) => ({
        startTime: b.startTime,
        endTime: b.endTime,
        status: b.status,
      }));

      res.json({
        success: true,
        message: 'Fetched spot availability',
        data: slots,
      });
    } catch (err) {
      next(err);
    }
  }
}

module.exports = new PublicParkingController();
