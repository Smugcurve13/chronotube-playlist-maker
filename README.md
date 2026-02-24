# ChronoTube Playlist Builder

A Python script that automatically creates a chronologically-ordered YouTube playlist from any channel's uploads, filtering out Shorts and handling rate limits intelligently.

## 🎯 What Does This Do?

This script solves a simple problem: **creating a playlist of a YouTube channel's videos sorted from oldest to newest**, while:
- ✅ Excluding YouTube Shorts (videos ≤60 seconds)
- ✅ Handling API rate limits gracefully
- ✅ Automatically authenticating with YouTube
- ✅ Creating a private playlist you can share later

Perfect for binge-watching a creator's entire catalog or archiving content in chronological order.

---

## 🚀 Quick Start

### Prerequisites

1. **Python 3.7+** installed on your system
2. **Google Cloud Project** with YouTube Data API v3 enabled
3. **OAuth 2.0 credentials** (client_secrets.json file)

### Installation

1. **Clone or download this repository**

2. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```
   
   Or install manually:
   ```powershell
   pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client python-dotenv
   ```

3. **Set up your credentials:**
   - Place your `client_secrets.json` file in the project root
   - This file contains your OAuth 2.0 client credentials from Google Cloud Console

4. **Configure the channel ID:**
   - Open `main.py`
   - Replace the `CHANNEL_ID` value with your target channel's ID
   - Optionally, change the `PLAYLIST_TITLE`

5. **Run the script:**
   ```powershell
   py main.py
   ```

---

## ⚙️ Configuration

Edit these variables in `main.py`:

```python
CHANNEL_ID = "UCQGiUFuvZdzCtr_-DwQCIRw"  # Target YouTube channel ID
PLAYLIST_TITLE = "Nova Impact - Oldest to Newest"  # Your playlist name
```

### How to Find a Channel ID

**Method 1: From Channel URL**
- Go to the channel page
- Look at the URL: `youtube.com/channel/UC...` → Everything after `/channel/` is the ID

**Method 2: From Custom URL**
- If the channel has a custom URL (@username), view page source
- Search for `"channelId"` or `"externalId"`

**Method 3: Use a tool**
- Visit: https://commentpicker.com/youtube-channel-id.php
- Paste the channel URL

---

## 📋 How It Works

### Step-by-Step Process

1. **Authentication** (`get_authenticated_service()`)
   - Looks for saved credentials in `token.pickle`
   - If not found, opens browser for OAuth login
   - Saves credentials for future runs (no re-login needed)

2. **Fetch Uploads Playlist** (`get_uploads_playlist_id()`)
   - Every YouTube channel has a hidden "Uploads" playlist
   - Gets this playlist ID from the channel's metadata

3. **Retrieve All Video IDs** (`get_all_video_ids()`)
   - Fetches all video IDs from the uploads playlist
   - Handles pagination (API returns max 50 items per request)
   - Returns complete list of all video IDs

4. **Filter & Sort Videos** (`sort_videos_oldest_first()`)
   - Fetches detailed metadata for each video (in batches of 50)
   - **Filters out Shorts**: Excludes videos ≤60 seconds duration
   - Parses ISO 8601 duration format (e.g., `PT1M30S` = 90 seconds)
   - Sorts by publish date (oldest first)

5. **Create Playlist** (`create_playlist()`)
   - Creates a new private playlist with your specified title
   - Returns the playlist ID

6. **Add Videos** (`add_to_playlist()`)
   - Adds filtered videos one-by-one to the playlist
   - **Implements aggressive rate limiting** (see below)
   - Shows progress as it works
   - Retries on errors with exponential backoff

---

## 🛡️ Rate Limiting Strategy

### Why Rate Limiting Matters

YouTube API has strict quota limits:
- **Daily quota**: 10,000 units per day
- **Playlist insert cost**: 50 units per video
- **Result**: ~200 videos max per day

The script also respects per-minute rate limits to avoid being temporarily blocked.

### Our Approach

#### **Preventive Measures**
- **1.5-second delay** between each video insert (~40 videos/minute)
- **30-second cooldown** every 50 videos
- **0.3-second delay** when fetching video details

#### **Error Handling**
- Catches rate limit errors (403, 429)
- **First retry**: Waits 120 seconds
- **Subsequent retries**: Waits 180 seconds
- **Max retries**: 3 attempts per video

#### **Why These Numbers?**

At 128 videos, you were hitting the rate limit because:
- 0.5s delay = ~120 videos/min → too fast
- No cooldown periods = sustained high rate

New strategy:
- 1.5s delay = ~40 videos/min → safe rate
- Regular breaks = avoids sustained load
- Longer backoff = respects API throttling

---

## 🎬 Shorts Filtering Explained

### What Are YouTube Shorts?

Videos **60 seconds or less** designed for mobile vertical viewing. They're treated differently by YouTube's algorithm.

### How We Filter Them

1. **Fetch `contentDetails`**: Request includes video duration
2. **Parse ISO 8601 duration**: Format like `PT1M30S` (1 min 30 sec)
   - `PT` = Period Time prefix
   - `#H` = hours
   - `#M` = minutes  
   - `#S` = seconds
3. **Filter logic**: Only include videos with `duration > 60` seconds
4. **Result**: Playlist contains only regular videos

### Why Filter Shorts?

- Different content style/purpose
- Often reposts or highlights
- May not fit chronological viewing
- Can clutter a binge-watch playlist

---

## 📁 File Structure

```
chronotube-playlist-builder/
│
├── main.py                 # Main script
├── requirements.txt        # Python dependencies
├── client_secrets.json     # OAuth credentials (from Google Cloud)
├── token.pickle           # Saved authentication (auto-generated)
├── .env                   # Environment variables (optional)
├── .gitignore            # Git ignore file
└── README.md             # This file
```

### File Descriptions

| File | Purpose | Git Tracked? |
|------|---------|--------------|
| `main.py` | Core script logic | ✅ Yes || `requirements.txt` | Python package dependencies | ✅ Yes || `client_secrets.json` | OAuth 2.0 credentials | ❌ No (secret) |
| `token.pickle` | Saved login tokens | ❌ No (secret) |
| `.env` | Environment variables | ❌ No (optional) |
| `README.md` | Documentation | ✅ Yes |

### Dependencies

The `requirements.txt` file contains all Python package dependencies with pinned versions. This ensures consistent behavior across different environments.

**Key dependencies:**
- `google-api-python-client` - YouTube Data API client
- `google-auth` - Google authentication library
- `google-auth-oauthlib` - OAuth 2.0 flow for authentication
- `google-auth-httplib2` - HTTP client for Google Auth
- `python-dotenv` - Environment variable management

**To update dependencies:**
```powershell
pip install --upgrade -r requirements.txt
```

**To regenerate requirements:**
```powershell
pip freeze > requirements.txt
```

**Note:** Your `requirements.txt` may include additional packages from your development environment. Only the Google API packages and python-dotenv are strictly required for this script.

**If you get import errors,** ensure you have the core Google packages:
```powershell
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client python-dotenv
```

---

## 🔑 Getting Google API Credentials

### Step 1: Create Google Cloud Project

1. Go to: https://console.cloud.google.com/
2. Click "Select a project" → "New Project"
3. Name it (e.g., "YouTube Playlist Builder")
4. Click "Create"

### Step 2: Enable YouTube Data API v3

1. In your project, go to "APIs & Services" → "Library"
2. Search for "YouTube Data API v3"
3. Click it, then click "Enable"

### Step 3: Create OAuth 2.0 Credentials

1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth client ID"
3. Configure consent screen (if prompted):
   - Select "External"
   - Fill required fields (app name, email)
   - Add scope: `https://www.googleapis.com/auth/youtube.force-ssl`
   - Add yourself as test user
4. Back to "Create Credentials":
   - Application type: **Desktop app**
   - Name it (e.g., "Playlist Builder Desktop")
5. Download the JSON file
6. **Rename it to `client_secrets.json`**
7. Place it in the project root directory

### Step 4: First Run Authentication

1. Run `py main.py`
2. Browser opens automatically
3. Login to your Google account
4. Grant permissions
5. Token saved to `token.pickle` for future runs

---

## 📊 API Quota Information

### Understanding YouTube API Quotas

Every API operation costs "quota units". You get **10,000 units per day** (resets at midnight PT).

#### Operation Costs

| Operation | Quota Cost | Used In |
|-----------|------------|---------|
| `channels.list` | 1 unit | Getting uploads playlist ID |
| `playlistItems.list` | 1 unit | Fetching video IDs |
| `videos.list` | 1 unit | Getting video details/duration |
| `playlists.insert` | 50 units | Creating playlist |
| `playlistItems.insert` | 50 units | Adding each video |

#### Example Calculation

For 200 videos:
- Get channel info: 1 unit
- Fetch all IDs (4 pages): 4 units
- Get video details (4 batches): 4 units
- Create playlist: 50 units
- Add 200 videos: 200 × 50 = **10,000 units**

**Total**: ~10,059 units → Slightly over daily limit!

#### To Process More Videos

1. **Split into multiple days**: Add 180 videos/day
2. **Request quota increase**: In Google Cloud Console
3. **Use multiple projects**: Each gets 10k quota (not recommended)

---

## 🐛 Troubleshooting

### "Rate limit exceeded" error

**Cause**: Hitting per-minute or daily quota limits

**Solution**:
- Script automatically waits and retries
- If persistent, stop script and resume tomorrow
- Daily quotas reset at midnight Pacific Time

### "Invalid client_secrets.json"

**Cause**: Credentials file missing or incorrectly formatted

**Solution**:
- Re-download from Google Cloud Console
- Ensure filename is exactly `client_secrets.json`
- Check file is valid JSON (open in text editor)

### Browser doesn't open for authentication

**Cause**: Firewall or browser issues

**Solution**:
- Check console for URL, open manually
- Script tries console-based flow as fallback
- Ensure port 8080 isn't blocked

### "Quota exceeded" on first video

**Cause**: Already used daily quota in another app

**Solution**:
- Check quota usage: Google Cloud Console → APIs & Services → Quotas
- Wait for daily reset (midnight PT)
- Request quota increase if needed regularly

### Videos still missing after filtering

**Cause**: Videos might be unlisted, private, or deleted

**Solution**:
- Script only processes videos you can access
- Check if videos are still available on the channel
- Unlisted videos are included if in uploads playlist

### Script hangs during execution

**Cause**: Network issues or API timeout

**Solution**:
- Check internet connection
- Press Ctrl+C to cancel
- Re-run script (safe to restart, creates new playlist)

---

## 🔒 Privacy & Security

### What Data Is Accessed?

- **Read**: Channel info, video metadata (titles, IDs, durations)
- **Write**: Create playlists, add videos to your playlists

### Where Are Credentials Stored?

- `client_secrets.json`: OAuth client ID/secret (not your password)
- `token.pickle`: Access/refresh tokens for your account
- Both files stay **local** on your computer
- **Never share these files!**

### Can This Script Delete Videos?

**No.** The script only:
- Reads public channel data
- Creates new playlists in your account
- Adds videos to those playlists

It **cannot**:
- Delete videos
- Modify channel content
- Access private information beyond what you authorize

### Revoking Access

To remove script's access to your account:
1. Go to: https://myaccount.google.com/permissions
2. Find your app name (e.g., "Playlist Builder Desktop")
3. Click "Remove Access"
4. Delete `token.pickle` from project folder

---

## 🛠️ Advanced Usage

### Running Without Browser (Headless)

If running on a server or via SSH:

1. Authenticate once on local machine (generates `token.pickle`)
2. Copy `token.pickle` to server
3. Script reuses token (no browser needed)

### Batch Processing Multiple Channels

Create a list of channels:

```python
CHANNELS = [
    ("UCxxxxx", "Channel 1 Playlist"),
    ("UCyyyyy", "Channel 2 Playlist"),
    ("UCzzzzz", "Channel 3 Playlist"),
]

for channel_id, playlist_title in CHANNELS:
    CHANNEL_ID = channel_id
    PLAYLIST_TITLE = playlist_title
    main()
    time.sleep(60)  # Cooldown between channels
```

### Changing Playlist Privacy

In `create_playlist()`, change:

```python
"status": {"privacyStatus": "private"}
```

Options:
- `"private"` - Only you can see it
- `"unlisted"` - Anyone with link can see it
- `"public"` - Visible to everyone

### Adjusting Rate Limits

If you have increased quota or want faster processing:

In `add_to_playlist()`, modify:
```python
time.sleep(1.5)  # Reduce to 0.5 for faster (but riskier) processing
```

In the cooldown section:
```python
if idx % 50 == 0:  # Change 50 to 100 for less frequent breaks
    time.sleep(30)  # Reduce to 10 for shorter breaks
```

⚠️ **Warning**: Reducing delays increases rate limit risk!

---

## 📝 Code Functions Reference

### `get_authenticated_service()`
**Returns**: Authenticated YouTube API service object  
**Caches**: Credentials in `token.pickle`  
**Triggers**: Browser OAuth flow if no valid credentials

### `get_uploads_playlist_id(channel_id)`
**Parameters**: Channel ID string  
**Returns**: Uploads playlist ID  
**API Call**: `channels.list` (1 quota unit)

### `get_all_video_ids(uploads_playlist_id)`
**Parameters**: Playlist ID string  
**Returns**: List of all video IDs  
**API Call**: `playlistItems.list` (1 unit per 50 videos)  
**Handles**: Pagination automatically

### `parse_duration(duration_str)`
**Parameters**: ISO 8601 duration string (e.g., "PT1M30S")  
**Returns**: Integer seconds  
**Example**: `"PT15M20S"` → `920`

### `sort_videos_oldest_first(video_ids)`
**Parameters**: List of video IDs  
**Returns**: List of video IDs (filtered and sorted)  
**Filters**: Removes videos ≤60 seconds  
**Sorts**: By publish date (oldest first)  
**API Call**: `videos.list` (1 unit per 50 videos)

### `create_playlist(title)`
**Parameters**: Playlist title string  
**Returns**: New playlist ID  
**API Call**: `playlists.insert` (50 quota units)  
**Creates**: Private playlist by default

### `add_to_playlist(playlist_id, video_ids)`
**Parameters**: Playlist ID, list of video IDs  
**Returns**: None (prints progress)  
**API Call**: `playlistItems.insert` (50 units per video)  
**Features**: 
- Progress tracking
- Automatic retries
- Rate limit handling
- Cooldown periods

### `main()`
**Orchestrates**: Entire workflow  
**Error Handling**: Catches and displays API errors  
**Output**: Playlist URL on success

---

## 💡 Tips & Best Practices

### For Large Channels (1000+ videos)

1. **Check quota first**: 200 videos ≈ 10,000 units (daily limit)
2. **Split across days**: Process 180 videos per day
3. **Request quota increase**: If you need regular processing

### For Automation

1. **Save token.pickle**: Reuse authentication without browser
2. **Add logging**: Track progress for unattended runs
3. **Email notifications**: Alert on completion or errors

### For Multiple Playlists

1. **Name systematically**: Include date or version in title
2. **Test with small channel first**: Validate setup before big runs
3. **Check quota dashboard**: Monitor usage in Google Cloud Console

### For Maintenance

1. **Token refresh**: `token.pickle` expires eventually (auto-refreshes)
2. **Update dependencies**: Run `pip install --upgrade ...` periodically
3. **Check API changes**: YouTube API evolves, watch for deprecations

---

## 🤝 Contributing

Found a bug or want to add features? 

### Common Enhancements

- [ ] Resume interrupted runs (checkpoint system)
- [ ] Filter by upload date range
- [ ] Export video list to CSV
- [ ] Progress bar with ETA
- [ ] Dry-run mode (preview without creating)
- [ ] Duplicate playlist checking
- [ ] Custom duration threshold for shorts
- [ ] Multi-threading for faster fetching

---

## 📜 License

This project is for personal use. Respect YouTube's Terms of Service and API usage policies.

### YouTube API Terms

- Don't abuse quota limits
- Don't scrape at high rates
- Respect user privacy
- Follow content policies

Read full terms: https://developers.google.com/youtube/terms/api-services-terms-of-service

---

## ❓ FAQ

**Q: Can I make the playlist public?**  
A: Yes, change `"privacyStatus": "private"` to `"public"` in `create_playlist()`

**Q: Why is it so slow?**  
A: Rate limiting prevents API blocks. Processing 200 videos takes ~10-15 minutes.

**Q: Can I add videos from multiple channels?**  
A: Not directly, but you can run the script multiple times and manually merge playlists.

**Q: What if a video is deleted mid-process?**  
A: Script will skip it and continue with remaining videos.

**Q: Does this consume my YouTube Premium?**  
A: No, this uses YouTube Data API (separate from viewing content).

**Q: Can I run this on a schedule?**  
A: Yes, use Windows Task Scheduler or cron (Linux). Just handle authentication carefully.

**Q: How do I update an existing playlist?**  
A: Script creates new playlists. To update existing, modify `create_playlist()` to accept playlist ID parameter.

---

## 🆘 Support

If you encounter issues:

1. **Check this README** - Most answers are here
2. **Review error messages** - Often self-explanatory
3. **Check Google Cloud Console** - Verify API enabled and quota available
4. **Test with small channel** - Isolate issues with <10 videos

---

## 🎉 Success Checklist

Before running:
- [ ] Python 3.7+ installed
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `client_secrets.json` in project root
- [ ] Channel ID configured in `main.py`
- [ ] YouTube Data API v3 enabled in Google Cloud
- [ ] Sufficient quota available (check console)

After running:
- [ ] Authentication successful (browser opened)
- [ ] Videos fetched (count displayed)
- [ ] Shorts filtered (count reduced)
- [ ] Playlist created (ID shown)
- [ ] Videos added (progress reached 100%)
- [ ] Playlist URL provided

---

**Made with ☕ for chronological YouTube binging**

*Last updated: February 24, 2026*
