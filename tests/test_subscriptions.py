import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from retro_live.subscriptions import Subscriptions, channel_url
from retro_live.history_status import HistoryStatus
from retro_live.status_store import StatusStore


class SubscriptionTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / 'subscriptions.json'
        self.store = Subscriptions(self.path)

    def test_persistence_and_duplicates(self):
        self.assertTrue(self.store.add('twitch', '@Example'))
        self.assertFalse(self.store.add('twitch', 'example'))
        self.assertTrue(self.store.add('youtube', '@Example'))
        other = Subscriptions(self.path)
        self.assertEqual(other.rows('twitch'), ('https://www.twitch.tv/example',))
        self.assertEqual(other.rows('youtube'), ('https://www.youtube.com/@Example/live',))
        self.assertTrue(other.remove('youtube', other.rows('youtube')[0]))
        self.assertEqual(Subscriptions(self.path).rows('youtube'), ())

    def test_validation(self):
        for value in ('', '../abc', 'abc?token=x', 'https://evil.test', 'a/b', 'a b'):
            for platform in ('twitch', 'youtube'):
                with self.assertRaises(ValueError):
                    channel_url(platform, value)

    def test_write_failure_is_transactional(self):
        with patch('retro_live.subscriptions.write_json', side_effect=OSError):
            with self.assertRaises(OSError):
                self.store.add('twitch', 'example')
        self.assertEqual(self.store.rows('twitch'), ())

    def test_shared_status_membership(self):
        self.store.add('twitch', 'example')
        url = self.store.rows('twitch')[0]
        status = HistoryStatus(store=StatusStore(self.path.with_name("status.json")))
        self.addCleanup(status.close)
        status.results.put_nowait((url, 'online'))
        self.assertTrue(status.poll(self.store.contains))
        self.assertEqual(status.state(url), 'online')
        self.store.remove('twitch', url)
        status.prune(self.store.contains)
        self.assertEqual(status.state(url), 'online')

    def test_snapshot_reused_and_limit(self):
        self.store.add('twitch', 'example')
        self.assertIs(self.store.rows('twitch'), self.store.rows('twitch'))
        with patch('retro_live.subscriptions.LIMIT', 1):
            with self.assertRaises(ValueError):
                self.store.add('twitch', 'another')

    def test_corrupt_file(self):
        self.path.write_text('{broken')
        self.assertEqual(Subscriptions(self.path).rows('youtube'), ())
