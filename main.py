import os
import pickle
import time
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from dotenv import load_dotenv

load_dotenv()
CHANNEL_ID = "UCQGiUFuvZdzCtr_-DwQCIRw "  # target channel
PLAYLIST_TITLE = "Nova Impact - Oldest to Newest"  # desired playlist title

# The file to store user's access and refresh tokens
TOKEN_PICKLE_FILE = 'token.pickle'

# Scopes required for YouTube operations
SCOPES = ['https://www.googleapis.com/auth/youtube.force-ssl']

def get_authenticated_service():
    """Authenticate and return YouTube service object."""
    creds = None
    
    # Load saved credentials if they exist
    if os.path.exists(TOKEN_PICKLE_FILE):
        with open(TOKEN_PICKLE_FILE, 'rb') as token:
            creds = pickle.load(token)
    
    # If no valid credentials, let user log in
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'client_secrets.json', SCOPES)
            try:
                # Try using a specific port with longer timeout
                creds = flow.run_local_server(
                    port=8080,
                    open_browser=True,
                    authorization_prompt_message='',
                    success_message='Authorization successful! You can close this window.',
                    timeout_seconds=120
                )
            except Exception as e:
                print(f"\nLocal server method failed: {e}")
                print("\nTrying console-based authentication...")
                # Fallback to console-based flow
                creds = flow.run_console()
        
        # Save credentials for future use
        with open(TOKEN_PICKLE_FILE, 'wb') as token:
            pickle.dump(creds, token)
    
    return build('youtube', 'v3', credentials=creds)

youtube = get_authenticated_service()

def get_uploads_playlist_id(channel_id):
    resp = youtube.channels().list(
        part="contentDetails",
        id=channel_id
    ).execute()
    return resp["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]

def get_all_video_ids(uploads_playlist_id):
    video_ids = []
    next_page = None

    while True:
        resp = youtube.playlistItems().list(
            part="contentDetails",
            playlistId=uploads_playlist_id,
            maxResults=50,
            pageToken=next_page
        ).execute()

        video_ids.extend(
            item["contentDetails"]["videoId"]
            for item in resp["items"]
        )

        next_page = resp.get("nextPageToken")
        if not next_page:
            break

    return video_ids

def sort_videos_oldest_first(video_ids):
    """Sort videos by publish date and filter out shorts (videos ≤60 seconds)"""
    videos = []
    print("Fetching video details and filtering out shorts...")
    
    for i in range(0, len(video_ids), 50):
        chunk = video_ids[i:i+50]
        resp = youtube.videos().list(
            part="snippet,contentDetails",
            id=",".join(chunk)
        ).execute()

        for item in resp["items"]:
            # Parse ISO 8601 duration (e.g., PT1M30S = 1 min 30 sec)
            duration_str = item["contentDetails"]["duration"]
            duration_seconds = parse_duration(duration_str)
            
            # Filter out shorts (videos 60 seconds or less)
            if duration_seconds > 60:
                videos.append({
                    "id": item["id"],
                    "published": item["snippet"]["publishedAt"],
                    "duration": duration_seconds
                })
        
        # Rate limiting for video details fetching
        time.sleep(0.3)
        print(f"Processed {min(i + 50, len(video_ids))}/{len(video_ids)} videos", end='\r')
    
    print(f"\nFiltered to {len(videos)} regular videos (excluded shorts)")
    videos.sort(key=lambda x: x["published"])
    return [v["id"] for v in videos]

def parse_duration(duration_str):
    """Convert ISO 8601 duration (PT#H#M#S) to seconds"""
    import re
    
    # Remove 'PT' prefix
    duration_str = duration_str.replace('PT', '')
    
    # Extract hours, minutes, seconds
    hours = re.search(r'(\d+)H', duration_str)
    minutes = re.search(r'(\d+)M', duration_str)
    seconds = re.search(r'(\d+)S', duration_str)
    
    total_seconds = 0
    if hours:
        total_seconds += int(hours.group(1)) * 3600
    if minutes:
        total_seconds += int(minutes.group(1)) * 60
    if seconds:
        total_seconds += int(seconds.group(1))
    
    return total_seconds

def create_playlist(title):
    resp = youtube.playlists().insert(
        part="snippet,status",
        body={
            "snippet": {"title": title},
            "status": {"privacyStatus": "private"}
        }
    ).execute()
    return resp["id"]

def add_to_playlist(playlist_id, video_ids):
    total = len(video_ids)
    print(f"\nAdding {total} videos to playlist...")
    print("Using conservative rate limiting to avoid quota issues.\n")
    
    for idx, vid in enumerate(video_ids, 1):
        retries = 3
        while retries > 0:
            try:
                youtube.playlistItems().insert(
                    part="snippet",
                    body={
                        "snippet": {
                            "playlistId": playlist_id,
                            "resourceId": {
                                "kind": "youtube#video",
                                "videoId": vid
                            }
                        }
                    }
                ).execute()
                print(f"Progress: {idx}/{total} videos added", end='\r')
                
                # Enhanced preventive rate limiting
                # Wait longer to avoid hitting per-minute quota limits
                time.sleep(1.5)  # 1.5s between requests = ~40 videos/min (safe rate)
                
                # Extra delay every 50 videos to be even safer
                if idx % 50 == 0:
                    print(f"\nReached {idx} videos, taking 30s cooldown break...")
                    time.sleep(30)
                
                break
            except HttpError as e:
                if e.resp.status in [403, 429]:  # Rate limit or quota exceeded
                    wait_time = 120 if retries == 3 else 180  # Increase wait on repeated failures
                    print(f"\nRate limit hit at video {idx}, waiting {wait_time} seconds...")
                    time.sleep(wait_time)
                    retries -= 1
                else:
                    print(f"\nError adding video {vid}: {e}")
                    break
            except Exception as e:
                print(f"\nUnexpected error adding video {vid}: {e}")
                retries -= 1
                if retries > 0:
                    time.sleep(10)
    
    print(f"\n✓ Successfully added videos to playlist!")

def main():
    try:
        print("Fetching channel uploads playlist...")
        uploads_id = get_uploads_playlist_id(CHANNEL_ID)
        
        print("Retrieving all videos from channel...")
        vids = get_all_video_ids(uploads_id)
        print(f"Found {len(vids)} videos")
        
        print("Sorting videos by publish date (oldest first)...")
        vids_sorted = sort_videos_oldest_first(vids)
        
        print(f"Creating playlist: '{PLAYLIST_TITLE}'")
        playlist_id = create_playlist(PLAYLIST_TITLE)
        print(f"Playlist created with ID: {playlist_id}")
        
        add_to_playlist(playlist_id, vids_sorted)
        
        print(f"\n✓ Done! Playlist URL: https://www.youtube.com/playlist?list={playlist_id}")
    
    except HttpError as e:
        print(f"\n✗ YouTube API Error: {e}")
    except Exception as e:
        print(f"\n✗ Error: {e}")

if __name__ == "__main__":
    main()