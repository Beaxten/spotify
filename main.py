import requests
from bs4 import BeautifulSoup
import spotipy
from spotipy.oauth2 import SpotifyOAuth

# Spotify API credentials
SPOTIFY_ID = "a968a33594ec483e9948bba4f4035833"
SPOTIFY_SECRET = "38bb836aed48410d8f5d6502c3c02a49"
REDIRECT_URL = "http://localhost:8080"  # Must match your Spotify dashboard

# Prompt user for a date in yyyy-mm-dd format
date = input("In which year you want to go? Write in this format yyyy-mm-dd: ")

# Ensure date is in the correct format
if len(date) != 10 or date[4] != '-' or date[7] != '-':
    print("Incorrect date format. Please use yyyy-mm-dd format.")
    exit()

# Make a request to the Billboard Hot 100 page for the given date with headers
url = f"https://www.billboard.com/charts/hot-100/{date}/"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}
response = requests.get(url, headers=headers)

# Check if the page was successfully fetched
if response.status_code != 200:
    print(f"Error: Unable to fetch the page. Status code: {response.status_code}")
    exit()

# Parse the HTML content
soup = BeautifulSoup(response.text, "html.parser")

# Extract song titles using the appropriate CSS selectors
# Update this selector according to how Billboard's HTML structure looks
songs = soup.select("li.o-chart-results-list__item h3.c-title")
song_names = [song.get_text(strip=True) for song in songs]

# If no songs are found
if not song_names:
    print("No songs were found on the page. Please check the date format or page structure.")
    exit()

# Print extracted songs
print("Extracted Songs:", song_names)

# Spotify authentication
sp = spotipy.Spotify(
    auth_manager=SpotifyOAuth(
        client_id=SPOTIFY_ID,
        client_secret=SPOTIFY_SECRET,
        redirect_uri=REDIRECT_URL,
        scope="playlist-modify-private",
        cache_path="token.txt",
    )
)

# User ID
user_id = sp.current_user()["id"]

# Create a new playlist in Spotify
playlist = sp.user_playlist_create(
    user=user_id, name=f"{date} Billboard 100", public=False
)
print(f"Created Playlist: {playlist['name']}")

# Search for songs on Spotify
song_uris = []
year = date.split("-")[0]
for song in song_names:
    print(f"Searching for: {song}")
    result = sp.search(q=f"track:{song} year:{year}", type="track", limit=1)
    if result["tracks"]["items"]:
        uri = result["tracks"]["items"][0]["uri"]
        song_uris.append(uri)
    else:
        print(f"{song} doesn't exist in Spotify. Skipped.")

# Add songs to the playlist
if song_uris:
    sp.playlist_add_items(playlist_id=playlist["id"], items=song_uris)
    print(f"Added {len(song_uris)} songs to the playlist.")
else:
    print("No songs were found on Spotify to add to the playlist.")