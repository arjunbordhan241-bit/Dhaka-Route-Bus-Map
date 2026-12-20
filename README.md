# Dhaka Bus Route Map (ঢাকা বাস রুট ম্যাপ)

An open-source, bilingual (English & বাংলা) interactive web map for exploring major Dhaka city bus routes, hubs, and direct or 1-transfer connections. Built as a zero-backend static site ready for **GitHub Pages**.

## Features

- **Interactive Hub & Corridor Map**: Powered by [Leaflet](https://leafletjs.com/) with keyless ArcGIS MapServer basemaps (Street Map and Light Gray Canvas).
- **Trip Planner (Direct & 1-Transfer)**: Select an origin and destination hub to find direct city buses or single-transfer itineraries with exact transfer hubs.
- **Bilingual Search & Explorer**: Search routes and stops in English or বাংলা (Bengali) and inspect ordered stop lists on click.
- **Clickable Hub Markers**: View all routes serving any major Dhaka hub directly from the map popup.
- **Quick Commute Presets**: One-tap shortcuts for popular corridors like Mirpur 10 → Motijheel and Abdullahpur → Farmgate.
- **Full GitHub Setup**: Includes issue forms, PR template, `CODEOWNERS`, Dependabot, `CODE_OF_CONDUCT.md`, `SECURITY.md`, automated JSON validation, and GitHub Pages deployment.

## Project Structure

```text
dhaka-bus-route-map/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.yml          # Structured bug report form
│   │   ├── config.yml              # Issue chooser configuration
│   │   ├── feature_request.yml     # Feature request form
│   │   └── route_update.yml        # Submit new/updated bus routes
│   ├── workflows/
│   │   └── validate-and-deploy.yml # CI JSON validator + GitHub Pages deploy
│   ├── CODEOWNERS
│   ├── FUNDING.yml
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── dependabot.yml
├── data/
│   ├── routes.json                 # 15 Dhaka city bus routes referencing stop IDs
│   └── stops.json                  # 23 major Dhaka bus hubs with EN/BN names & lat/lng
├── scripts/
│   └── validate_data.py            # Referential integrity & bounds checker
├── .editorconfig
├── .gitignore
├── .nojekyll
├── CHANGELOG.md
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── LICENSE
├── README.md
├── SECURITY.md
├── index.html                      # Standalone interactive app (zero build step)
└── package.json                    # Convenience scripts (start, validate)
```

## Quick Start

Run locally with Python (zero dependencies to install):

```bash
git clone https://github.com/your-username/dhaka-bus-route-map.git
cd dhaka-bus-route-map
python3 scripts/validate_data.py
python3 -m http.server 8000
```

Then visit `http://localhost:8000`.

## Deploying to GitHub Pages

1. Replace `your-username` in `.github/CODEOWNERS`, `.github/ISSUE_TEMPLATE/config.yml`, `CODE_OF_CONDUCT.md`, and this README with your GitHub username.
2. Push this repository to a new GitHub repo named `dhaka-bus-route-map`.
3. In **Settings → Pages**, set **Source** to **GitHub Actions**.
4. Every push to `main` validates `data/*.json` and publishes the live map automatically.

## License

MIT — see [LICENSE](LICENSE).
