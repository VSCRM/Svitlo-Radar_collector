<div align="center">

# Svitlo-Radar Collector

**Power outage schedules of Ukrainian grid operators as a simple static JSON API**

[![Publish schedules](https://github.com/VSCRM/Svitlo-Radar_collector/actions/workflows/publish.yml/badge.svg)](https://github.com/VSCRM/Svitlo-Radar_collector/actions/workflows/publish.yml)
![Python 3.13+](https://img.shields.io/badge/python-3.13%2B-blue)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[Overview](#overview) · [API](#api) · [Regions](#supported-regions) · [Getting started](#getting-started) · [Deployment](#deployment) · [License](#license)

</div>

---

## Overview

Every operator publishes its schedules differently: web pages, images or Telegram channels. Svitlo-Radar Collector reads these sources and converts them into one JSON format. It is the data source for the [Svitlo-Radar](#related-project) backend.

A GitHub Actions workflow runs on a 5-minute schedule and deploys the result to GitHub Pages, so no server or database is needed. GitHub may delay or skip scheduled runs.

```mermaid
flowchart LR
    A[Operator sources] --> B["GitHub Actions<br>publish.py"]
    B --> C["GitHub Pages<br>static JSON"]
    C --> D[Svitlo-Radar backend]
```

### Features

- One JSON format for 15 regions
- No server, database or API keys
- A failing source does not stop the other regions
- Emergency outages are reported in a `notice` field
- Optional local HTTP server for development

## API

Base URL: `https://vscrm.github.io/Svitlo-Radar_collector`

```bash
curl https://vscrm.github.io/Svitlo-Radar_collector/lviv
```

| Path        | Response                                         |
| ----------- | ------------------------------------------------ |
| `/{region}` | Schedule of the region (JSON, no file extension) |
| `/health`   | `ok`                                             |

Example response:

```json
{
	"updatedAt": "2026-12-30T07:15:00+02:00",
	"notice": null,
	"days": {
		"2026-12-30": {
			"1.1": [
				{
					"start": "2026-12-30T08:00:00+02:00",
					"end": "2026-12-30T10:00:00+02:00",
					"possible": false
				}
			]
		}
	}
}
```

- `updatedAt`: when the operator last updated the schedule, or `null`
- `notice`: set when emergency outages override the schedule
- `days`: date → queue → outage periods
- `possible`: the outage may happen but is not certain

A region that could not be read is left out of that deployment and returns 404. If no region can be read, the previous deployment stays online.

## Supported regions

| Code           | Region       |
| -------------- | ------------ |
| `cherkasy`     | Cherkasy     |
| `chernihiv`    | Chernihiv    |
| `chernivtsi`   | Chernivtsi   |
| `kharkiv`      | Kharkiv      |
| `khmelnytskyi` | Khmelnytskyi |
| `kirovohrad`   | Kirovohrad   |
| `lviv`         | Lviv         |
| `odessa`       | Odesa        |
| `poltava`      | Poltava      |
| `rivne`        | Rivne        |
| `sumy`         | Sumy         |
| `volyn`        | Volyn        |
| `zakarpattia`  | Zakarpattia  |
| `zaporizhia`   | Zaporizhzhia |
| `zhytomyr`     | Zhytomyr     |

## Project structure

```
Svitlo-Radar_collector/
├── .github/
│   └── workflows/
│       └── publish.yml     # scheduled build and deploy to GitHub Pages
├── .gitattributes          # LF line endings
├── .gitignore
├── collector.py            # regions, source reading, JSON conversion, optional HTTP server
├── publish.py              # writes static files to site/
├── test_collector.py       # tests
├── requirements.txt        # pinned dependency
├── LICENSE
└── README.md
```

## Getting started

Requires Python 3.13 or newer.

```bash
git clone https://github.com/VSCRM/Svitlo-Radar_collector.git
cd Svitlo-Radar_collector

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python publish.py                # generate static files in site/
python collector.py              # or serve locally on http://localhost:8090
```

The local server reads the port from the `PORT` environment variable.

Run the tests:

```bash
pip install pytest
pytest
```

## Deployment

1. Push the code to the `main` branch (the repository must be public for free hosting).
2. Open **Settings → Pages → Source** and select **GitHub Actions**.
3. Open **Actions → Publish schedules → Run workflow**.

GitHub disables scheduled workflows in public repositories after 60 days without repository activity. Re-enable the workflow on the **Actions** tab.

## Built with

- [ukraine-energy-monitor](https://github.com/fastiuk/ukraine-energy-monitor) (`ua_outages`): operator sources and parsers
- [aiohttp](https://github.com/aio-libs/aiohttp): asynchronous HTTP client and server
- [Pillow](https://github.com/python-pillow/Pillow): reading schedule images
- [certifi](https://github.com/certifi/python-certifi): CA certificates
- [tzdata](https://github.com/python/tzdata): time zone data
- [pytest](https://github.com/pytest-dev/pytest): testing (development only)

## Related project

**Svitlo-Radar** is an application that shows outage schedules and air alerts and sends notifications. Its backend reads this collector through the `COLLECTOR_URL` setting.

## Disclaimer

This is an unofficial project, not affiliated with any grid operator. Schedules can be delayed or inaccurate. Check the operator's official channels before relying on them.

## License

Released under the [MIT License](LICENSE), © 2026 VSCRM. The schedule data belongs to its respective publishers and is not covered by this license.
