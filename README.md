# Wiki Article App

A polished, cross-platform Kivy application for discovering the English Wikipedia **Featured Article of the Day**.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Kivy](https://img.shields.io/badge/Kivy-2.3.2-1596D2)
![License](https://img.shields.io/badge/License-MIT-green)

## Features
- Responsive Kivy interface with loading and error states.
- Retrieves the daily featured article from Wikimedia's public REST API.
- Displays article title, summary, date, and source attribution.
- Opens the full article in the system browser.
- Refresh action and graceful network/API error handling.
- Unit tests and GitHub Actions CI for automated checks.

## Requirements
- Python 3.10+
- Internet connection

## Quick start
```bash
git clone https://github.com/amitkrjha1996/wiki_article_app.git
cd wiki_article_app
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

## Tests
```bash
pip install -e ".[dev]"
pytest
ruff check app tests main.py
```

## Project structure
```text
app/services/wikipedia.py  # Wikimedia API client
main.py                    # Kivy UI and application entry point
tests/                     # Unit tests
.github/workflows/ci.yml   # Automated test and lint pipeline
```

## API and attribution
Uses Wikimedia's public REST API. Article content remains subject to the applicable Wikimedia licensing terms. This independent project is not affiliated with or endorsed by the Wikimedia Foundation. See the [Wikimedia REST API documentation](https://api.wikimedia.org/wiki/REST_API).

## Roadmap
- [ ] Article search and category browsing
- [ ] Bookmarks and reading history
- [ ] Dark/light theme toggle
- [ ] Android packaging and device testing
- [ ] Screenshots and release builds

## License
MIT. See [LICENSE](LICENSE).
