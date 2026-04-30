# Wikipedia / Wikimedia

Sources: Wikimedia full-history dumps (~30 GB compressed monthly), Pageviews API,
Wikimedia Statistics API (pre-aggregated editor counts and edit volumes by topic).

License: CC BY-SA 4.0. Attribution + share-alike honored.

For the lean v1 build we use Wikimedia Statistics' pre-aggregated outputs
and skip the full XML stream. See `lean-keo-shortcuts.md` in the repo root.

Bot-edit filter: standard `bot=true` flag plus Wikimedia's bot-account denylist.
