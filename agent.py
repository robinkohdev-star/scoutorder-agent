#!/usr/bin/env python3
"""
ScoutOrder Agent - Morning AI News Scanner
Powered by Minimax m2.5 via OpenCode
"""

import os
import json
import asyncio
from datetime import datetime
from typing import List, Dict, Any
import aiohttp
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class ScoutOrder:
    def __init__(self, config_path: str = "config.json"):
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        self.opencode_api_key = os.getenv("OPENCODE_API_KEY")
        self.discord_webhook = os.getenv("DISCORD_WEBHOOK_SCOUT") or self.config['output']['discord_webhook']
        
    async def fetch_reddit(self) -> List[Dict[str, Any]]:
        """Fetch trending posts from configured subreddits"""
        # Implementation: Use Reddit API or RSS feeds
        posts = []
        # TODO: Implement Reddit API integration
        return posts
    
    async def fetch_hackernews(self) -> List[Dict[str, Any]]:
        """Fetch top stories from HackerNews"""
        async with aiohttp.ClientSession() as session:
            async with session.get("https://hacker-news.firebaseio.com/v0/topstories.json") as resp:
                story_ids = await resp.json()
                stories = []
                for story_id in story_ids[:self.config['sources']['hackernews']['top_stories_limit']]:
                    async with session.get(f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json") as story_resp:
                        story = await story_resp.json()
                        if story:
                            stories.append({
                                'title': story.get('title'),
                                'url': story.get('url'),
                                'score': story.get('score'),
                                'source': 'hackernews'
                            })
                return stories
    
    async def fetch_github_trending(self) -> List[Dict[str, Any]]:
        """Fetch trending repositories from GitHub"""
        repos = []
        # TODO: Implement GitHub API integration
        return repos
    
    async def score_content(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Use Minimax m2.5 to score and categorize content"""
        scored_items = []
        
        for item in items:
            prompt = f"""Score this content for AI/engineering relevance:
Title: {item.get('title', '')}
URL: {item.get('url', '')}

Return JSON: {{"score": 0.0-1.0, "category": "ai_breakthrough|tooling|research|industry", "summary": "brief summary"}}"""
            
            # Call OpenCode API with Minimax m2.5
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.post(
                        "https://api.opencode.ai/v1/chat/completions",
                        headers={"Authorization": f"Bearer {self.opencode_api_key}"},
                        json={
                            "model": self.config['model']['model'],
                            "messages": [{"role": "user", "content": prompt}],
                            "temperature": self.config['model']['temperature']
                        }
                    ) as resp:
                        result = await resp.json()
                        # Parse response and add scoring
                        item['ai_score'] = 0.7  # Placeholder
                        item['category'] = 'ai_breakthrough'  # Placeholder
                        scored_items.append(item)
            except Exception as e:
                print(f"Error scoring item: {e}")
                item['ai_score'] = 0.5
                item['category'] = 'uncategorized'
                scored_items.append(item)
        
        return scored_items
    
    async def generate_digest(self, items: List[Dict[str, Any]]) -> str:
        """Generate daily digest using Minimax m2.5"""
        content_text = "\n".join([f"- {item['title']} ({item['source']})" for item in items[:20]])
        
        prompt = f"""Create a morning AI news digest based on these items:
{content_text}

Format as a Discord-friendly markdown post with:
- Brief intro
- Categorized sections (AI Breakthroughs, New Tools, Research, Industry)
- Relevant emojis
- Keep it concise but informative"""
        
        async with aiohttp.ClientSession() as session:
            async with session.post(
                "https://api.opencode.ai/v1/chat/completions",
                headers={"Authorization": f"Bearer {self.opencode_api_key}"},
                json={
                    "model": self.config['model']['model'],
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.8,
                    "max_tokens": 2000
                }
            ) as resp:
                result = await resp.json()
                return result['choices'][0]['message']['content']
    
    async def post_to_discord(self, content: str):
        """Post digest to Discord webhook"""
        if not self.discord_webhook:
            print("No Discord webhook configured")
            return
        
        async with aiohttp.ClientSession() as session:
            await session.post(
                self.discord_webhook,
                json={"content": content[:2000]}  # Discord limit
            )
    
    async def run(self):
        """Main agent loop"""
        print(f"[{datetime.now()}] ScoutOrder starting scan...")
        
        # Fetch all sources
        hn_items = await self.fetch_hackernews()
        reddit_items = await self.fetch_reddit()
        github_items = await self.fetch_github_trending()
        
        all_items = hn_items + reddit_items + github_items
        print(f"Fetched {len(all_items)} items")
        
        # Score with Minimax m2.5
        scored_items = await self.score_content(all_items)
        
        # Filter by threshold
        relevant_items = [item for item in scored_items 
                         if item.get('ai_score', 0) >= self.config['scoring']['relevance_threshold']]
        
        print(f"{len(relevant_items)} items passed relevance threshold")
        
        # Generate and post digest
        if relevant_items:
            digest = await self.generate_digest(relevant_items)
            await self.post_to_discord(digest)
            print("Digest posted to Discord")
        
        print(f"[{datetime.now()}] ScoutOrder scan complete")

if __name__ == "__main__":
    agent = ScoutOrder()
    asyncio.run(agent.run())
