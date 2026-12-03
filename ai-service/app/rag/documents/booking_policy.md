# SmartPark Booking Policy & Lifecycle Rules

## 1. Booking Creation
* Drivers can reserve parking spots in advance or for immediate parking.
* Bookings require a valid start time and end time.
* Minimum booking duration is 30 minutes; maximum duration is 7 consecutive days.
* Spots are locked in real-time using distributed Redis mutex locks during checkout to prevent double-booking.
* Once payment or wallet deduction succeeds, a booking enters `CONFIRMED` status.

## 2. Check-in & Check-out Flow
* Each confirmed booking generates a secure, tamper-proof QR code in the SmartPark mobile and web application.
* Drivers check in by scanning the QR code at the parking gate or with the lot operator upon arrival.
* Check-in is allowed up to 15 minutes prior to the scheduled start time.
* Once scanned and verified, booking status transitions to `ACTIVE`.
* Check-out is performed by re-scanning the QR code upon departure, which completes the booking and marks it `COMPLETED`.

## 3. Booking Extensions
* Active bookings can be extended if the spot does not have an immediate subsequent reservation.
* Extension fee is calculated at the standard hourly spot rate.
* Extensions must be requested prior to the original end time.
* Late departures without an authorized extension incur an overstay penalty fee equivalent to 1.5x the hourly rate for every hour or fraction of an hour exceeded.
