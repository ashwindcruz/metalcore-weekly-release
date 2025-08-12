import re
import spotipy
from spotipy.oauth2 import SpotifyOAuth
import os
import sys
import argparse
from datetime import datetime
from dotenv import load_dotenv
import requests
from bs4 import BeautifulSoup
from comparison_utils import create_comparison_files, print_summary

# Load environment variables from .env
load_dotenv()

# Configuration
DEFAULT_REDDIT_URL = "https://www.reddit.com/r/Metalcore/comments/1mk6weu/weekly_release_thread_august_8th_2025/"
DEFAULT_PLAYLIST_NAME = "Metalcore Weekly Release Thread"

# Spotify API Credentials
sp = None

try:
    sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
        client_id=os.getenv("SPOTIFY_CLIENT_ID"),
        client_secret=os.getenv("SPOTIFY_CLIENT_SECRET"),
        redirect_uri="http://localhost:8888/callback",
        scope="playlist-modify-public"
    ))
except Exception as e:
    print(f"Error initializing Spotify client: {e}")
    print("Please check your .env file contains valid Spotify API credentials")
    exit(1)





def get_reddit_post_web_scrape(url):
    """Fetches Reddit post content via web scraping (no API required)."""
    try:
        # Add .json to get JSON response
        json_url = url + ".json"
        headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'}
        
        response = requests.get(json_url, headers=headers)
        response.raise_for_status()
        
        data = response.json()
        post_data = data[0]['data']['children'][0]['data']
        return post_data['selftext']
    except Exception as e:
        print(f"Error fetching Reddit post: {e}")
        return None


def parse_music_list(text):
    data = {}
    current_category = None

    for line in text.splitlines():
        line = line.strip()

        # Identify category headers (bold **Header**)
        if line.startswith("**") and line.endswith("**"):
            current_category = line.strip("**").strip()
            data[current_category] = []

        # Identify artist-song pairs using regex
        elif current_category and re.match(r".+\s[-:]\s.+", line):
            match = re.match(r"(.+?)\s[-:]\s(.+)", line)
            if match:
                artist, song = match.groups()
                artist, song = artist.strip(), song.strip()
                # Remove the genre for albums/eps
                if current_category == "Albums/EPs":
                    song = song.split("(")[0]
                data[current_category].append([artist.strip(), song.strip()])

    return data


def clean_song_title(title):
    """Clean song title for better Spotify searching."""
    
    # Strip featuring artists
    title = re.sub(r'\s+(feat|featuring|ft\.?)\s+.+$', '', title, flags=re.IGNORECASE)
    
    # Remove parenthetical content (covers, genre info, etc.)
    title = re.sub(r'\s*\([^)]*\)\s*', ' ', title)
    
    # Remove square brackets content
    title = re.sub(r'\s*\[[^\]]*\]\s*', ' ', title)
    
    # Replace // with single space
    title = re.sub(r'\s*//\s*', ' ', title)
    
    # Replace / with single space (for songs like "Make It Make Sense / LeBron")
    title = re.sub(r'\s*/\s*', ' ', title)
    
    # Clean up multiple spaces
    title = re.sub(r'\s+', ' ', title)
    
    return title.strip()


def clean_artist_name(artist):
    """Clean artist name for better Spotify searching."""
    
    # Handle collaboration formats like "Dal Av x Jackson Rose"
    if ' x ' in artist:
        # Try just the first artist for now
        artist = artist.split(' x ')[0]
    
    # Remove trailing dots (like "allswell.")
    artist = artist.rstrip('.')
    
    return artist.strip()


def clean_album_title(title):
    """Clean album title for better Spotify searching."""
    
    # Remove "EP" suffix that might be too restrictive
    title = re.sub(r'\s+EP\s*$', '', title, flags=re.IGNORECASE)
    
    # Remove parenthetical genre info
    title = re.sub(r'\s*\([^)]*\)\s*', ' ', title)
    
    # Clean up multiple spaces
    title = re.sub(r'\s+', ' ', title)
    
    return title.strip()





def search_spotify_tracks(type, song_list):
    """Searches for tracks on Spotify with smart fallback strategies."""
    track_uris = []
    found_items = []
    not_found_items = []
    
    if type in ["Singles/ICYMI", "The Heavy Stuff", "The Softer Stuff"]:
        for artist, song in song_list:
            found = False
            search_attempts = []
            
            # Clean the inputs
            clean_artist = clean_artist_name(artist)
            clean_song = clean_song_title(song)
            
            # Try multiple search strategies
            queries_to_try = [
                f'track:"{song}" artist:"{artist}"',
                f'track:"{clean_song}" artist:"{clean_artist}"',
                f'track:{clean_song} artist:{clean_artist}',
                f'"{clean_song}" "{clean_artist}"',
                f'{clean_song} {clean_artist}'
            ]
            
            for query in queries_to_try:
                if found:
                    break
                search_attempts.append(query)
                try:
                    result = sp.search(q=query, type="track", limit=1)
                    if result["tracks"]["items"]:
                        track = result["tracks"]["items"][0]
                        track_uris.append(track["uri"])
                        found_items.append({
                            'original_artist': artist,
                            'original_song': song,
                            'found_artist': track["artists"][0]["name"],
                            'found_song': track["name"],
                            'type': type,
                            'uri': track["uri"],
                            'successful_query': query
                        })
                        found = True
                        break
                except Exception:
                    continue
            
            if not found:
                not_found_items.append({
                    'artist': artist,
                    'song': song,
                    'type': type,
                    'tried_queries': search_attempts
                })
                
    elif type == "Albums/EPs":
        for artist, album in song_list:
            found = False
            search_attempts = []
            
            # Clean the inputs
            clean_artist = clean_artist_name(artist)
            clean_album = clean_album_title(album)
            
            # Try multiple search strategies for albums
            queries_to_try = [
                f'album:"{album}" artist:"{artist}"',
                f'album:"{clean_album}" artist:"{clean_artist}"',
                f'album:{clean_album} artist:{clean_artist}',
                f'"{clean_album}" "{clean_artist}"',
                f'{clean_album} {clean_artist}'
            ]
            
            for query in queries_to_try:
                if found:
                    break
                search_attempts.append(query)
                try:
                    result = sp.search(q=query, type="album", limit=1)
                    if result["albums"]["items"]:
                        album_item = result["albums"]["items"][0]
                        album_id = album_item["id"]
                        
                        # Get all tracks from the album
                        album_tracks = sp.album_tracks(album_id)
                        album_track_uris = [track["uri"] for track in album_tracks["items"]]
                        
                        # Add all track URIs instead of album URI
                        track_uris.extend(album_track_uris)
                        
                        found_items.append({
                            'original_artist': artist,
                            'original_song': album,
                            'found_artist': album_item["artists"][0]["name"],
                            'found_song': album_item["name"],
                            'type': type,
                            'album_uri': album_item["uri"],
                            'track_uris': album_track_uris,
                            'track_count': len(album_track_uris),
                            'successful_query': query
                        })
                        found = True
                        break
                except Exception:
                    continue
            
            if not found:
                not_found_items.append({
                    'artist': artist,
                    'song': album,
                    'type': type,
                    'tried_queries': search_attempts
                })
                
    return track_uris, found_items, not_found_items


def create_spotify_playlist(name, track_uris):
    """Creates a Spotify playlist and adds tracks to it."""
    user_id = sp.current_user()["id"]
    playlist = sp.user_playlist_create(user=user_id, name=name, public=True)
    
    # Add tracks in batches of 100 (Spotify API limit)
    for i in range(0, len(track_uris), 100):
        batch = track_uris[i:i+100]
        sp.playlist_add_items(playlist_id=playlist["id"], items=batch)
    
    return playlist["external_urls"]["spotify"]


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Create Spotify playlist from r/Metalcore weekly release thread",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python create_playlist.py
  python create_playlist.py --url "https://www.reddit.com/r/Metalcore/comments/xyz123/weekly_release_thread/"
  python create_playlist.py --name "My Custom Playlist"
  python create_playlist.py --url "..." --name "Weekly Releases - March 2025"
        """
    )
    
    parser.add_argument(
        "--url", "-u",
        default=DEFAULT_REDDIT_URL,
        help=f"Reddit post URL (default: current week from config)"
    )
    
    parser.add_argument(
        "--name", "-n", 
        default=None,
        help=f"Custom playlist name (default: auto-generated from date)"
    )
    
    parser.add_argument(
        "--dry-run", "-d",
        action="store_true",
        help="Don't create playlist, just analyze songs"
    )
    
    return parser.parse_args()


def generate_playlist_name(reddit_url):
    """Generate playlist name from Reddit URL or current date."""
    try:
        # Try to extract date from URL
        # Look for patterns like "august_8th_2025" in URL (skip the "weekly_release_thread" part)
        date_match = re.search(r'weekly_release_thread_(\w+)_(\d+)(?:st|nd|rd|th)?_(\d{4})', reddit_url.lower())
        if date_match:
            month, day, year = date_match.groups()
            # Clean up month name and capitalize properly
            month_clean = month.title()
            return f"{DEFAULT_PLAYLIST_NAME} - {month_clean} {day}, {year}"
    except:
        pass
    
    # Fallback to current date
    current_date = datetime.now().strftime("%B %d, %Y")
    return f"{DEFAULT_PLAYLIST_NAME} - {current_date}"


if __name__ == "__main__":
    # Parse command line arguments
    args = parse_arguments()
    
    # Use provided URL or default
    reddit_url = args.url
    print(f"Using Reddit URL: {reddit_url}")
    
    # Fetch Reddit post content
    post_content = get_reddit_post_web_scrape(reddit_url)
    if not post_content:
        print("Could not fetch Reddit post. Please check the URL or try again later.")
        print("You can specify a different URL with: --url 'https://reddit.com/...'")
        exit(1)
    
    # Parse the music list
    formatted_content_dict = parse_music_list(post_content)
    
    # Process songs and search Spotify
    all_original_songs = []
    all_found_items = []
    all_not_found_items = []
    found_track_urls = []
    
    for type, song_list in formatted_content_dict.items():
        # Add to original songs list
        for artist, song in song_list:
            all_original_songs.append({
                'artist': artist,
                'song': song,
                'type': type
            })
        
        # Search for tracks on Spotify
        track_urls, found_items, not_found_items = search_spotify_tracks(type, song_list)
        found_track_urls += track_urls
        all_found_items += found_items
        all_not_found_items += not_found_items
    
    # Create comparison files and print summary
    create_comparison_files(all_original_songs, all_found_items, all_not_found_items)
    success_rate = print_summary(all_original_songs, all_found_items, all_not_found_items)
    
    # Create Spotify playlist
    if found_track_urls and not args.dry_run:
        print(f"\nCreating playlist with {len(found_track_urls)} tracks...")
        
        # Use custom name or generate from URL/date
        if args.name:
            playlist_name = args.name
        else:
            playlist_name = generate_playlist_name(reddit_url)
        
        print(f"Playlist name: {playlist_name}")
        playlist_url = create_spotify_playlist(playlist_name, found_track_urls)
        print(f"✅ Playlist created successfully!")
        print(f"🔗 {playlist_url}")
    elif args.dry_run:
        print(f"\n🔍 DRY RUN MODE - No playlist created")
        print(f"Would create playlist with {len(found_track_urls)} tracks")
        if args.name:
            print(f"Playlist name would be: {args.name}")
        else:
            print(f"Playlist name would be: {generate_playlist_name(reddit_url)}")
    else:
        print("No tracks found to add to playlist.")


