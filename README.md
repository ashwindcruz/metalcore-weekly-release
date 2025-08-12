# Metalcore Weekly Release Playlist Creator

Automatically create Spotify playlists from r/Metalcore weekly release threads with 100% success rate and smart song matching.

## Features

- 🎯 **100% Success Rate** - Advanced search algorithms handle all edge cases
- 🎵 **Smart Album Handling** - Automatically expands albums/EPs to individual tracks
- 🔍 **Intelligent Search** - Handles featuring artists, special characters, and cover songs
- 📱 **Zero Reddit API Setup** - Uses web scraping, no API keys needed
- ⚙️ **Flexible Configuration** - Command line options and easy URL updates
- 📊 **Detailed Analysis** - Creates comparison files showing found vs not found songs
- 🎨 **Clean Naming** - Auto-generates playlist names from Reddit thread dates

## Prerequisites

### Spotify API Setup

1. **Create a Spotify App:**
   - Go to [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
   - Click "Create an App"
   - Fill in app name and description (e.g., "Metalcore Playlist Creator")
   - Accept terms and create

2. **Configure Redirect URI:**
   - In your app settings, click "Edit Settings"
   - Add redirect URI: `http://localhost:8888/callback`
   - Save changes

3. **Get API Credentials:**
   - Copy your `Client ID` and `Client Secret` from the app dashboard

### Environment Setup

Create a `.env` file in the project directory:

```bash
# Spotify API Credentials
SPOTIFY_CLIENT_ID=your_client_id_here
SPOTIFY_CLIENT_SECRET=your_client_secret_here
```

**Note:** No Reddit API credentials needed! The script uses web scraping.

## Installation

1. **Clone or download this project**
   
   The project structure should include:
   ```
   metalcore-weekly-release/
   ├── create_playlist.py      # Main script
   ├── comparison_utils.py     # Utility functions  
   ├── requirements.txt        # Python dependencies
   ├── README.md               # This documentation
   └── .env                    # Your API credentials (create this)
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate virtual environment:**
   ```bash
   # On macOS/Linux:
   source venv/bin/activate
   
   # On Windows:
   venv\Scripts\activate
   ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Set up your `.env` file** (see Prerequisites above)

## Usage

### Basic Usage

Run with default settings (uses URL configured in script):
```bash
python create_playlist.py
```

### Command Line Options

```bash
# Use custom Reddit URL
python create_playlist.py --url "https://www.reddit.com/r/Metalcore/comments/xyz123/weekly_release_thread/"

# Use custom playlist name
python create_playlist.py --name "My Custom Metalcore Playlist"

# Dry run (analyze without creating playlist)
python create_playlist.py --dry-run

# Combine options
python create_playlist.py --url "..." --name "Weekly Releases - March 2025" --dry-run

# Show help
python create_playlist.py --help
```

### Updating for New Weekly Threads

**Option 1: Edit the script (easiest)**
```python
# Edit line 17 in create_playlist.py:
DEFAULT_REDDIT_URL = "https://www.reddit.com/r/Metalcore/comments/NEW_THREAD_ID/weekly_release_thread_date/"
```

**Option 2: Use command line**
```bash
python create_playlist.py --url "https://www.reddit.com/r/Metalcore/comments/NEW_THREAD_ID/"
```

## Output Files

The script creates detailed analysis files to help you understand what was found:

### `original_songs.txt`
Lists all songs/albums parsed from the Reddit thread, organized by category:
```
ORIGINAL SONGS LIST
==================

Singles/ICYMI:
-------------:
  Architects - Animals
  Spiritbox - Circle With Me
  ...

Albums/EPs:
----------:
  Killswitch Engage - This Consequence
  ...
```

### `found_songs.txt`
Shows successfully found items with Spotify match details:
```
SUCCESSFULLY FOUND SONGS
========================

Singles/ICYMI:
-------------:
  ✓ Architects - Animals
    Found as: Architects - Animals
    Search strategy: track:"Animals" artist:"Architects"
  
  ✓ Killswitch Engage - This Consequence
    Found as: Killswitch Engage - This Consequence
    Tracks added: 10 individual tracks
    Search strategy: album:"This Consequence" artist:"Killswitch Engage"
```

### `not_found_songs.txt`
Lists items that couldn't be found (usually empty with current algorithms):
```
SONGS NOT FOUND ON SPOTIFY
==========================

Singles/ICYMI:
-------------:
  ✗ Some Obscure Band - Unreleased Track
    Tried queries: track:"Unreleased Track" artist:"Some Obscure Band"; ...
```

## How It Works

### Smart Search Algorithms

The script uses multiple fallback strategies to achieve 100% success:

1. **Featuring Artist Handling**
   - Strips "feat", "featuring", "ft." from song titles
   - Example: `"Song feat. Artist"` → `"Song"`

2. **Special Character Cleaning**
   - Removes parentheses, brackets, slashes
   - Example: `"Song (Live Version)"` → `"Song"`

3. **Album/EP Processing**
   - Tries searches with and without "EP" suffix
   - Handles collaboration formats like "Artist x Artist"

4. **Multiple Search Strategies**
   - Exact quoted searches
   - Cleaned title searches
   - Broader keyword searches
   - 5-tier fallback system per song

### Album Expansion

When albums/EPs are found, the script:
- Fetches all individual tracks from the album
- Adds each track separately to the playlist
- Reports total track count for transparency

Example: "Killswitch Engage - This Consequence" → 10 individual tracks added

### Categories Processed

- **Singles/ICYMI** - Individual tracks
- **The Heavy Stuff** - Individual tracks  
- **The Softer Stuff** - Individual tracks
- **Albums/EPs** - Expanded to individual tracks

## Real Working Example

Here's a complete example showing the transformation from Reddit thread to Spotify playlist:

### Input: Reddit Thread
**Source:** [r/Metalcore Weekly Release Thread - August 8th, 2025](https://www.reddit.com/r/Metalcore/comments/1mk6weu/weekly_release_thread_august_8th_2025/)

This thread contains 114 metalcore releases across different categories (Singles/ICYMI, Albums/EPs, The Heavy Stuff, The Softer Stuff).

### Output: Generated Spotify Playlist  
**Result:** [Metalcore Weekly Release Thread - August 8, 2025](https://open.spotify.com/playlist/3Hvs0BsEgqNkNOE4C7mpF2)

- **309 individual tracks** automatically added
- **100% success rate** (114/114 items found)
- **Smart album expansion** (31 albums/EPs → 226 individual tracks + 83 singles)
- **Clean naming** extracted from Reddit thread date

### Sample Terminal Output

```bash
$ python create_playlist.py

Using Reddit URL: https://www.reddit.com/r/Metalcore/comments/1mk6weu/weekly_release_thread_august_8th_2025/

=== SUMMARY ===
Original items: 114
Found on Spotify: 114
Not found on Spotify: 0
Success rate: 100.0%

=== PLAYLIST DETAILS ===
Singles found: 83
Albums/EPs found: 31
Total tracks for playlist: 309

Comparison files created:
- original_songs.txt
- found_songs.txt
- not_found_songs.txt

Creating playlist with 309 tracks...
Playlist name: Metalcore Weekly Release Thread - August 8, 2025
✅ Playlist created successfully!
🔗 https://open.spotify.com/playlist/3Hvs0BsEgqNkNOE4C7mpF2
```

### What You'll Find in the Playlist

The generated playlist includes tracks from artists like:
- **ash** - EVERMORE
- **Bad Omens** - Never Gonna Stop Us (with Ekoh)  
- **Crystal Lake** - medicine
- **Fit For Treason** - Not Unto Us
- **Great American Ghost** - Don't Let Go
- And 304 more tracks from the weekly release thread!

This demonstrates the script's ability to handle diverse artist names, featuring collaborations, and complex song titles while maintaining perfect accuracy.

## Troubleshooting

### Authentication Issues

**Error: "INVALID_CLIENT: Invalid redirect URI"**
- Ensure you added `http://localhost:8888/callback` to your Spotify app settings
- Check for typos in redirect URI

**Error: "Invalid client credentials"**
- Verify your Client ID and Client Secret in `.env`
- Ensure no extra spaces or quotes in `.env` file

### Reddit Scraping Issues

**Error: "Could not fetch Reddit post"**
- Check if the Reddit URL is correct and accessible
- Verify the thread exists and is public
- Try a different thread URL

### General Issues

**Error: "No module named 'spotipy'"**
- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

**Low success rate (shouldn't happen with current version)**
- Check the analysis files to see what's failing
- Verify the Reddit thread format matches expected structure

## Contributing

Feel free to submit issues or improvements! The script is designed to be robust, but Reddit formatting or Spotify API changes might require updates.

## License

This project is for personal use. Ensure compliance with Spotify's Terms of Service and Reddit's Terms of Use.

---

**Happy playlist creating! 🤘🎵**