# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python tool for automating Garmin Connect activity privacy settings. It processes activities since a stored datetime and updates privacy settings based on configurable rules per activity type.

## Architecture

- **app/main.py**: Entry point with core logic for fetching activities and updating privacy settings
- **app/init_api.py**: Handles Garmin Connect authentication with token management and MFA support
- **app/garmin.py**: Extends the garminconnect library with additional privacy update functionality
- **app/conf.py**: Configuration management for credentials and token storage paths
- **since_datetime.txt**: Persistent storage for the last processed activity datetime

## Development Commands

```bash
# Run the sync tool (main command)
make sync

# Install dependencies and sync virtual environment
uv sync

# Format code with black
make black

# Run commands in the project environment
uv run <command>
```

## Authentication Flow

The tool uses OAuth tokens stored in `~/.garminconnect` directory for authentication. On first run or token expiration, it prompts for credentials and handles MFA if required. Tokens are persisted for future use.

## Configuration

- Environment variables: EMAIL, PASSWORD, GARMINTOKENS, GARMINTOKENS_BASE64
- Privacy rules are configured in `app/main.py` PRIVACY_RULES dictionary
- Default processing start date is set to 2025-01-01

## Key Dependencies

- garminconnect==0.2.28 (Garmin Connect API wrapper)
- black (code formatter)
- Python 3.13+ (managed by uv)