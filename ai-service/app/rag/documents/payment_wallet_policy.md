# SmartPark Payment & Digital Wallet Policies

## 1. Supported Payment Methods
* SmartPark supports payments via SmartPark Digital Wallet, Razorpay Gateway (UPI, Credit/Debit Cards, Net Banking).
* All transactions are encrypted with 256-bit SSL and comply with PCI-DSS standards.

## 2. Digital Wallet Operations
* Drivers and Owners can maintain a pre-funded SmartPark Digital Wallet balance.
* Wallet top-ups are instantaneous without transaction surcharges.
* Wallet balance can be used to pay for spot bookings, parking time extensions, and EV charging services.
* Promotional bonus credits or cashback rewards expire 90 days after issuance and are non-withdrawable to bank accounts.

## 3. Owner Payouts & Commission
* Platform commission fee is 10% on gross booking revenue.
* Spot owners receive 90% net revenue credited to their SmartPark Owner Balance upon successful completion of each booking.
* Owners can withdraw funds to their verified bank accounts via NEFT/IMPS. Payout requests are processed within 24 business hours.

## 4. Failed Transactions & Double Charges
* In the event of a network drop or payment gateway failure where funds are debited from the user's bank but the booking is not confirmed:
  - SmartPark's automated reconciliation engine verifies transaction status via webhook.
  - If captured without a corresponding booking, an automated instant wallet credit or gateway reversal is initiated within 15 minutes.
