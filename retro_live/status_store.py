"""Private, persistent last-known status shared by both channel lists."""
import math
import os
import re
from pathlib import Path
from urllib.parse import urlparse
from .sources import validate_source
from .storage import read_json, write_json

STATES = {'online', 'offline', 'unknown'}
LIMIT = 1030


def status_key(url):
    try:
        validate_source(url)
        p = urlparse(url)
        if p.fragment or (p.query and not (p.hostname in ('youtube.com', 'www.youtube.com', 'm.youtube.com') and re.fullmatch(r'v=[A-Za-z0-9_-]{11}', p.query))):
            return None
        path = p.path.rstrip('/')
        if p.hostname in ('twitch.tv', 'www.twitch.tv') and re.fullmatch(r'/[\w]+', path):
            return 'https://www.twitch.tv' + path.lower()
        if p.hostname in ('youtube.com', 'www.youtube.com', 'm.youtube.com') and re.fullmatch(r'/@[\w.-]+(?:/live)?', path):
            return 'https://www.youtube.com/' + path.split('/')[1].casefold() + '/live'
        return url
    except (ValueError, TypeError, AttributeError):
        return None


class StatusStore:
    def __init__(self, path=None):
        self.path = Path(path or Path(os.environ.get('XDG_CONFIG_HOME', Path.home() / '.config')) / 'retrocast' / 'channel-status.json')

    def load(self):
        try:
            data = read_json(self.path, 8 * 1024 * 1024)
            if not isinstance(data, dict):
                return {}
            cache = {}
            for url, record in list(data.items())[-LIMIT:]:
                key = status_key(url)
                if isinstance(record, str):  # Legacy cache: age is unavailable.
                    record = {'state': record, 'updated_at': None}
                if not key or not isinstance(record, dict):
                    continue
                state = record.get('state')
                timestamp = record.get('updated_at')
                if not isinstance(state, str) or state not in STATES:
                    continue
                if type(timestamp) not in (int, float) or not math.isfinite(timestamp) or timestamp < 0:
                    timestamp = None
                cache[key] = {'state': state, 'updated_at': timestamp}
            return cache
        except (OSError, ValueError, TypeError):
            return {}

    def save(self, cache):
        write_json(self.path, cache)
