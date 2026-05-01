# ScoutOrder Agent

**Morning AI News Scanner** powered by Minimax m2.5 via OpenCode.

## Mission
Scans Reddit, HackerNews, and GitHub, scores content against AI/engineering relevance, and posts a daily digest to Discord.

## Model
- **Provider**: OpenCode
- **Model**: Minimax m2.5
- **Use case**: Content scoring, categorization, and digest generation

## Setup

1. Copy `.env.example` to `.env` and fill in your API keys:
   ```bash
   cp .env.example .env
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run manually:
   ```bash
   python agent.py
   ```

4. Or schedule via cron (runs at 8 AM Singapore time):
   ```bash
   crontab -e
   # Add: 0 8 * * * cd /path/to/scoutorder-agent && python agent.py
   ```

## Configuration
Edit `config.json` to customize:
- Subreddits to monitor
- HackerNews story limit
- GitHub trending languages
- Scoring thresholds
- Discord webhook URL

## Output
Posts categorized digest to Discord with sections:
- 🤖 AI Breakthroughs
- 🛠️ New Tools
- 📄 Research Papers
- 🏢 Industry News
