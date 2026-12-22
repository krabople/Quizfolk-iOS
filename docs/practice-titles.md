# Practice titles

Topic titles use online duel XP plus completed practice XP, including existing
seven-question practice games in local history. Clients import old results after
connecting and sync new practice games at completion or on the next connection.
The player can then select any earned topic title on their public card.

`practice-titles` accepts batches of at most 100 small result summaries, derives XP
from bounded scores, and inserts each `(player_id, run_id)` only once. Conflicting
retries are rejected atomically. Client receipts are scoped to endpoint/account,
saved after confirmation, and offline failures retry without removing history.
Remote practice totals preserve title progress after local history is unavailable.

Practice is client-reported and awards cosmetic titles only. It does not change
online topic totals, rankings, coins, online achievements or competitive results.
Player deletion cascades to the practice ledger. Deploy the backend before the
new clients. Older clients remain compatible but cannot upload their old practice
history until updated. Do not invent an XP adjustment for a player: their exact
saved practice history is imported from their device.
