# Google Analytics 4

## Setup
1. Create a free GA4 property at https://analytics.google.com, then add a **Web data stream** for the site's URL.
2. Copy the **Measurement ID** (`G-XXXXXXXXXX`).
3. Put it in `.env` as `GA4_MEASUREMENT_ID=G-XXXXXXXXXX` and run `docker compose up -d`. Or enter it in WordPress: *Appearance → Customize → Hotel details*. If it's left empty, analytics is fully off and no cookie banner appears.

## Privacy by design
- **Nothing loads before consent.** No request goes to Google until the visitor clicks *Accept analytics*. *Decline* is the same size and in the same place.
- The choice is remembered for 6 months. *Cookie settings* in the footer reopens the banner. Switching to *Decline* deletes the `_ga` cookies.
- Consent Mode v2 is set with all **advertising features off**; Google signals and ad personalisation are disabled.
- **No personal data in events:** never names, emails, phone numbers, booking references or text typed by guests. An automated test fills in a booking and checks the analytics data for these values.

## Events
| Event | When | Parameters |
|---|---|---|
| `page_view` | Every page (automatic) | — |
| `view_item` | A room page is opened | `currency`, `value`, `items[{item_id, item_name, price}]` |
| `search_availability` | Live availability is shown on the rooms page | `nights`, `guests`, `rooms`, `days_ahead`, `room_types_available` |
| `begin_checkout` | The booking form is shown | `currency`, `value`, `items[...]` |
| `booking_request` | A reservation request succeeds | `currency`, `value`, `room_type`, `nights`, `guests`, `rooms` |
| `generate_lead` | The contact form is sent | `form` |

The code is in `kalanara-core/assets/js/analytics.js` (the `track()` helper) and `consent.js`.

## Inspecting traffic in GA4 (demonstration)
1. **See events live:** *Reports → Realtime*. Open the site in another window, accept cookies, browse a room and run a search. Events appear within seconds.
2. **Debug in detail:** install the *Google Analytics Debugger* Chrome extension, then *Admin → DebugView* shows each event with its parameters.
3. **Mark bookings as key events:** *Admin → Events* → turn on **Mark as key event** for `booking_request` and `generate_lead`.
4. **Make custom parameters reportable:** *Admin → Custom definitions → Create custom dimension*, then add `room_type`, `nights` and `days_ahead` (event scope).
5. **Useful reports** (after 24–48 hours of data):
   - *Reports → Engagement → Pages and screens*: which room pages are viewed most.
   - *Reports → Engagement → Events*: number of searches vs. booking requests.
   - *Explore → Funnel exploration*: `view_item` → `search_availability` → `begin_checkout` → `booking_request`, which shows where visitors drop off.
