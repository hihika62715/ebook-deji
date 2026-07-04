"""
Configuration for Gemini Image Generator
Centralized settings for browser automation and data storage
"""

from pathlib import Path

# Paths
SKILL_ROOT = Path(__file__).parent.parent
DATA_DIR = SKILL_ROOT / "data"
# Use ASCII-safe temp path for browser profile (Japanese paths crash Chrome)
import tempfile
BROWSER_PROFILE_DIR = Path(tempfile.gettempdir()) / "nanobanana_profile"

# System Chrome profile (for reusing existing login)
import sys
if sys.platform == 'win32':
    CHROME_USER_DATA_DIR = Path.home() / "AppData" / "Local" / "Google" / "Chrome" / "User Data"
else:
    CHROME_USER_DATA_DIR = Path.home() / ".config" / "google-chrome"
STATE_FILE = DATA_DIR / "state.json"
AUTH_INFO_FILE = DATA_DIR / "auth_info.json"
OUTPUT_DIR = SKILL_ROOT / "output"

# Browser settings
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)

BROWSER_ARGS = [
    "--disable-blink-features=AutomationControlled",
]

# URLs
GEMINI_URL = "https://gemini.google.com/"
NANOBANANA_URL = "https://aistudio.google.com/generate-images"  # Image generation URL

# Timeouts (in seconds)
DEFAULT_TIMEOUT = 180
AUTH_TIMEOUT = 600  # 10 minutes for authentication

# Stealth settings
TYPING_WPM_MIN = 160
TYPING_WPM_MAX = 240
