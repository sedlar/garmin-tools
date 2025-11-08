# Garmin Connect Privacy Tool

A Python tool for automating Garmin Connect activity privacy settings. This tool processes activities since a stored datetime and updates privacy settings based on configurable rules per activity type.

## Features

- Automatically updates privacy settings for specified activity types
- Incremental processing - only handles new activities since last run
- Interactive confirmation for each privacy change
- Supports multiple activity types with individual privacy rules
- Persistent authentication with token management
- Multi-factor authentication (MFA) support

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd garmin-tools
```

2. Install [uv](https://docs.astral.sh/uv/) (if not already installed):
3. Install dependencies and create virtual environment:
```bash
uv sync
```

## Configuration

### Credentials

Update the credentials in `app/main.py`:
```python
USERNAME = "your@email.com"
PASSWORD = "your_password"
```

Alternatively, set environment variables:
- `EMAIL`: Your Garmin Connect email
- `PASSWORD`: Your Garmin Connect password
- `GARMINTOKENS`: Path to token storage directory
- `GARMINTOKENS_BASE64`: Base64 encoded tokens (for containerized environments)

### Privacy Rules

Configure privacy settings for different activity types in `app/main.py`:
```python
PRIVACY_RULES = {
    "cycling": "subscribers",
    "running": "subscribers",
    "hiking": "subscribers",
    "lap_swimming": "subscribers",
}
```

Available privacy levels:
- `"private"` - Only you can see the activity
- `"subscribers"` - Only your followers can see the activity
- `"public"` - Anyone can see the activity

## Usage

Run the privacy sync tool:
```bash
make sync
```

The tool will:
1. Authenticate with Garmin Connect (prompting for MFA if needed)
2. Fetch activities since the last processed datetime
3. Display activity information for each new activity
4. Prompt for confirmation before updating privacy settings
5. Update the stored datetime to prevent reprocessing

### First Run

On the first run, the tool processes activities from 2025-01-01. The starting date can be modified by changing `DEFAULT_DATETIME` in `app/main.py`.

### Subsequent Runs

The tool tracks the last processed activity datetime in `since_datetime.txt` and only processes newer activities.

## Authentication

The tool uses OAuth tokens stored in `~/.garminconnect` directory for authentication. On first run or token expiration:
- It prompts for your Garmin Connect credentials
- Handles MFA verification if enabled on your account
- Stores tokens for future use to avoid repeated authentication

## Project Structure

```
garmin-tools/
├── app/
│   ├── main.py          # Main application logic
│   ├── init_api.py      # Garmin Connect authentication
│   ├── garmin.py        # Extended API functionality
│   └── conf.py          # Configuration management
├── pyproject.toml       # Project metadata and dependencies
├── uv.lock              # Lock file for reproducible installs
├── Makefile            # Build commands
├── .python-version     # Python version specification
├── since_datetime.txt  # Last processed activity timestamp
└── CLAUDE.md          # Development instructions
```

## Development

### Code Formatting
```bash
make black
```

### Key Components

- **Authentication Flow**: Handles OAuth tokens and MFA in `app/init_api.py`
- **Privacy Updates**: Extended garminconnect library functionality in `app/garmin.py`
- **Activity Processing**: Incremental processing logic in `app/main.py`
- **Configuration**: Credential and token path management in `app/conf.py`

## Dependencies

- Python 3.13+
- [garminconnect](https://pypi.org/project/garminconnect/) 0.2.28 - Garmin Connect API wrapper
- black - Code formatting

## Safety Features

- Interactive confirmation before making any privacy changes
- Read-only activity fetching - never modifies activity data
- Incremental processing prevents duplicate updates
- Token-based authentication avoids storing plaintext passwords

## Troubleshooting

### Authentication Issues
- Ensure your Garmin Connect credentials are correct
- Check if MFA is enabled and follow the prompts
- Delete `~/.garminconnect` directory to reset tokens

### No Activities Found
- Check that activities exist in the specified date range
- Verify the `since_datetime.txt` file contains a reasonable date
- Ensure activities match the configured activity types in `PRIVACY_RULES`

### Privacy Update Failures
- Verify network connectivity to Garmin Connect
- Check that the activity ID is valid
- Ensure your account has permission to modify the activity

## License

This project is provided as-is for personal use with Garmin Connect accounts.
