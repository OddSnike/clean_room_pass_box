from unittest import TestCase
from unittest.mock import patch, MagicMock
import mock.GPIO as GPIO
from cleanroom_pass_box import CleanroomPassBox
from cleanroom_pass_box_error import CleanroomPassBoxError


class TestCleanroomPassBox(TestCase):

    def setUp(self):
        GPIO.cleanup()
        self.pass_box = CleanroomPassBox()

    def tearDown(self):
        self.pass_box.cleanup()
