"""Local channel subscriptions; no account credentials or remote account sync."""
import os
import re
from pathlib import Path
from .storage import read_json, write_json

PLATFORMS = ('twitch', 'youtube')
LIMIT = 500


def channel_url(platform, nick):
    nick = nick.strip(); nick = nick[1:] if nick.startswith('@') else nick
    pattern = r'[a-zA-Z0-9_]{1,25}' if platform == 'twitch' else r'[\w.-]{3,30}'
    if platform not in PLATFORMS or not re.fullmatch(pattern, nick) or nick in ('.', '..'):
        raise ValueError('Invalid channel')
    if platform == 'twitch':
        return 'https://www.twitch.tv/' + nick.lower()
    return 'https://www.youtube.com/@' + nick + '/live'


class Subscriptions:
    def __init__(self, path=None):
        self.path = Path(path or Path(os.environ.get('XDG_CONFIG_HOME', Path.home() / '.config')) / 'retrocast' / 'subscriptions.json')
        self._items = {p: {} for p in PLATFORMS}
        self._rows = {p: () for p in PLATFORMS}
        try:
            data = read_json(self.path)
            for p in PLATFORMS:
                for nick in data.get(p, [])[:LIMIT]:
                    try:
                        url = channel_url(p, nick)
                        self._items[p][url.casefold()] = url
                    except (ValueError, AttributeError, TypeError):
                        continue
                self._rows[p] = tuple(self._items[p].values())
        except (OSError, ValueError, TypeError, AttributeError):
            pass

    def rows(self, platform):
        return self._rows[platform]

    def contains(self, url):
        return any(url.casefold() in self._items[p] for p in PLATFORMS)

    def _commit(self, platform, items):
        data = {}
        for p in PLATFORMS:
            values = items if p == platform else self._items[p]
            data[p] = [self.nick(p, url) for url in values.values()]
        write_json(self.path, data)
        self._items[platform] = items
        self._rows[platform] = tuple(items.values())

    @staticmethod
    def nick(platform, url):
        return url.split('/')[-1] if platform == 'twitch' else url.split('/')[-2]

    def add(self, platform, nick):
        url = channel_url(platform, nick)
        items = self._items[platform]
        if url.casefold() in items:
            return False
        if len(items) >= LIMIT:
            raise ValueError('Subscription limit')
        self._commit(platform, {**items, url.casefold(): url})
        return True

    def remove(self, platform, url):
        items = self._items[platform].copy()
        if items.pop(url.casefold(), None) is None:
            return False
        self._commit(platform, items)
        return True
