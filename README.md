# Agentic PR Review Bot

AI-powered code review agent that automatically reviews GitHub pull requests using LangChain and GitHub Actions.

## How It Works

1. PR is opened → GitHub Actions triggers
2. Bot fetches the PR diff
3. Code is chunked and sent to Gemini 2.5 Flash
4. AI reviews for bugs, security, performance, edge cases
5. Structured review comment is posted on the PR
6. Slack notification sent with summary

## Setup

1. Fork this repo
2. Add these secrets in Settings → Secrets → Actions:
   - `GEMINI_API_KEY` — Your Gemini API key
   - `SLACK_WEBHOOK_URL` — Optional Slack webhook
3. Open a PR — the bot reviews it automatically

## Tech Stack

Python | Gemini 2.5 Flash | GitHub Actions | GitHub REST API | Slack API | LangChain

## Author

Abdulgeni — github.com/Abdulgeni