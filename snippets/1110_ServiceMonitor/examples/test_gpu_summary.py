import unittest
from gpu_summary import summarize


class GPUSummaryTests(unittest.TestCase):
    def test_zero_is_a_valid_idle_reading(self):
        result = summarize({'utilization_percent': 0, 'memory_used': 0,
                            'memory_total': 1024**3, 'power_watts': 0})
        self.assertEqual(result['load'], '0%')
        self.assertEqual(result['power'], '0 W')
        self.assertEqual(result['memory'], '0.0 / 1.0 GiB')

    def test_temperature_only_does_not_invent_other_readings(self):
        result = summarize({'temperature_c': 33})
        self.assertEqual(result['temperature'], '33 °C')
        for field in ('load', 'memory', 'power'):
            self.assertEqual(result[field], '—')

    def test_null_is_not_zero(self):
        self.assertEqual(summarize({'utilization_percent': None})['load'], '—')

    def test_invalid_counters_and_memory_ranges_are_unavailable(self):
        for value in (-1, 101, True, '0', float('nan'), float('inf')):
            self.assertEqual(summarize({'utilization_percent': value})['load'], '—')
        for used, total in ((2, 1), (0, 0), (1, None)):
            self.assertEqual(summarize({'memory_used': used,
                                        'memory_total': total})['memory'], '—')


if __name__ == '__main__':
    unittest.main()
