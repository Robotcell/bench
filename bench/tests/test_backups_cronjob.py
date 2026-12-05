import unittest
from unittest import mock

from bench.bench import BenchSetup


class TestBackupsCronjob(unittest.TestCase):
	def _setup(self):
		bench = mock.MagicMock()
		bench.name = "frappe-bench"
		bench.conf = {}
		setup = BenchSetup.__new__(BenchSetup)
		setup.bench = bench
		return setup

	def _run_backups(self, write_side_effect=None):
		fake_job = mock.MagicMock()
		fake_job.__str__.return_value = "0 */6 * * * backup-command"
		fake_crontab = mock.MagicMock()
		fake_crontab.__str__.return_value = ""
		fake_crontab.new.return_value = fake_job
		fake_crontab.write.side_effect = write_side_effect

		with mock.patch("crontab.CronTab", return_value=fake_crontab), mock.patch(
			"bench.bench.logger"
		), mock.patch("bench.bench.log") as log:
			self._setup().backups()
		return fake_crontab, log

	def test_backups_cronjob_is_written(self):
		fake_crontab, log = self._run_backups()

		fake_crontab.write.assert_called_once()
		self.assertFalse(any(call.kwargs.get("level") == 3 for call in log.call_args_list))

	def test_backups_cronjob_failure_does_not_abort_setup(self):
		error = OSError("crontab: tmp/tmp.1: Operation not permitted")

		fake_crontab, log = self._run_backups(write_side_effect=error)

		fake_crontab.write.assert_called_once()
		warning = log.call_args_list[0]
		self.assertEqual(warning.kwargs.get("level"), 3)
		self.assertIn("Operation not permitted", warning.args[0])
		self.assertIn("0 */6 * * * backup-command", warning.args[0])


if __name__ == "__main__":
	unittest.main()
