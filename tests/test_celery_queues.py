"""
Tests for how celery.conf shares the queues out among the workers

These read the file directly, so they run without supervisor or celery.
"""

import configparser
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONF = ROOT / 'omniport/core/kernel/supervisor.d/celery.conf'


class CeleryQueuesTestCase(unittest.TestCase):
    def setUp(self):
        conf = configparser.RawConfigParser()
        conf.read(CONF)
        self.commands = [conf[name]['command'] for name in conf.sections()]
        self.queues = [
            command.split(' -Q ')[1].split(',') for command in self.commands
        ]

    def test_only_one_worker_takes_each_queue(self):
        taken = sum(self.queues, [])
        self.assertEqual(sorted(taken), sorted(set(taken)))

    def test_pushes_do_not_share_a_worker(self):
        self.assertIn(['notifications'], self.queues)

    def test_every_pool_has_a_size(self):
        for command in self.commands:
            self.assertIn('--concurrency=', command)


if __name__ == '__main__':
    unittest.main()
