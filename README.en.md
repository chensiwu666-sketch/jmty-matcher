# jmty-matcher

A small tool that matches "wanted" posts against the cheapest "for sale" posts on [jmty.jp](https://jmty.jp), the Japanese second-hand marketplace.

Give it a city name + radius, and it:

1. Scrapes recent "wanted" posts in that area,
2. Extracts item name / model / search keywords with DeepSeek,
3. Searches the site for matching sale posts and filters out pickup-only, broken, and scam-looking listings,
4. Emits a single self-contained `report.html` with the 3 cheapest (shipping-included) options per item.

Runs keep a local SQLite history, so the report also marks price drops/rises and newly-appeared items across rounds.

## Run

Double-click `启动面板.bat` (or `py -3 app.py`) — the control panel opens in your browser, click "开始搜索". Edit `config.json` (`center` + `radius_km`) to target your own city. Requires Python 3 + Flask, and a DeepSeek API key in `~/.hermes/.env` (one run costs roughly ¥0.1).

Almost all code was written by AI with the author's direction.
