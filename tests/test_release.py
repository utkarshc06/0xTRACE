import unittest
from backend.demo import demo_app


class ReleaseTests(unittest.TestCase):
    def test_isolated_application_identity(self):
        with demo_app() as app:
            self.assertEqual(app.title, "0xTRACE — AI-Assisted Security Operations Platform")
