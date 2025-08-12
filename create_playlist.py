import re
import praw
import spotipy
from spotipy.oauth2 import SpotifyOAuth
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Reddit API Credentials
reddit = praw.Reddit(
    client_id=os.getenv("REDDIT_CLIENT_ID"),
    client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
    user_agent=os.getenv("REDDIT_USER_AGENT")
)

# Spotify API Credentials
sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
    client_id=os.getenv("SPOTIFY_CLIENT_ID"),
    client_secret=os.getenv("SPOTIFY_CLIENT_SECRET"),
    redirect_uri=os.getenv("SPOTIFY_REDIRECT_URI"),
    scope="playlist-modify-public"
))


def extract_songs(text):
    """
    Extract artist-song pairs using regex from the Reddit post.
    Supports formats like 'Artist - Song' or 'Artist: Song'.
    """
    pattern = re.compile(r"(.+?)\s*[-:]\s*(.+)")
    matches = pattern.findall(text)
    return [(artist.strip(), song.strip()) for artist, song in matches]


def get_reddit_post(url):
    """Fetches the text content of a Reddit post."""
    submission = reddit.submission(url=url)
    return submission.selftext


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


def search_spotify_tracks(type, song_list):
    """Searches for tracks on Spotify and returns a list of track URIs."""
    track_uris = []
    if type in ["Singles/ICYMI", "The Heavy Stuff", "The Softer Stuff"]:
        print(f"Processing type {type}")
        for artist, song in song_list:
                query = f"track:{song} artist:{artist}"
                result = sp.search(q=query, type="track", limit=1)
                if result["tracks"]["items"]:
                    track_uris.append(result["tracks"]["items"][0]["uri"])
                else:
                    pass
                    # print(f"Couldn't find song {song} by {artist}")
    elif type == "Albums/EPs":
        for artist, album in song_list:
            query = f"album:{album} artist:{artist}"
            result = sp.search(q=query, type="album", limit=1)
            if result["albums"]["items"]:
                track_uris.append(result["albums"]["items"][0]["uri"])
            else:
                pass
                # print(f"Couldn't find album {album} by {artist}")
    return track_uris


def create_spotify_playlist(name, track_uris):
    """Creates a Spotify playlist and adds tracks to it."""
    user_id = sp.current_user()["id"]
    playlist = sp.user_playlist_create(user=user_id, name=name, public=True)
    for i, track_uri in enumerate(track_uris):
        response = sp.playlist_add_items(playlist_id=playlist["id"], position=i, items=[track_uri])
        print(response)
    return playlist["external_urls"]["spotify"]


if __name__ == "__main__":
    # reddit_post_url = input("Enter the Reddit post URL: ")
    post_content = get_reddit_post("https://www.reddit.com/r/Metalcore/comments/1iu2hbt/weekly_release_thread_february_21st_2025/")
    post_content = post_content[0:10]
    formatted_content_dict = parse_music_list(post_content)
    found_track_urls = []
    for type, song_list in formatted_content_dict.items():
        found_track_urls += search_spotify_tracks(type, song_list)
    # print(found_track_urls)
    playlist_url = create_spotify_playlist("Metalcore Weekly Release Thread 21/02/2025", found_track_urls)
    print(playlist_url)


