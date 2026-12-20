# Contributing to Dhaka Bus Route Map

Contributions that improve stop accuracy, add missing bus routes, or refine Bengali spellings are welcome!

## Adding a Stop or Route

1. Edit `data/stops.json` to add any missing hub with:
   - `id`: unique lowercase slug (e.g. `"banani"`)
   - `name`: English name
   - `bnName`: Bengali name
   - `lat` / `lng`: decimal WGS84 coordinates inside Dhaka bounds
   - `zone`: `"North"`, `"South"`, `"East"`, `"West"`, or `"Central"`
2. Edit `data/routes.json` to add or update a route using only stop `id` values present in `data/stops.json`.
3. Mirror the updated arrays inside `index.html` (so the standalone GitHub Pages build stays zero-dependency).
4. Run the validator before opening a pull request:

```bash
python3 scripts/validate_data.py
```
