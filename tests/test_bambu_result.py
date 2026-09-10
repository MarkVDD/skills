import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/printable-design/scripts'))
from bambu_project import check_slice


class SliceEvidence(unittest.TestCase):
    def setUp(self):
        self.result = {'return_code': 0, 'sliced_plates': [{
            'objects': [{'id': 1}], 'filaments': [{'id': 1}],
            'warning_message': '', 'feature_type_times': {'Outer wall': 12.0},
        }]}

    def test_success(self):
        check_slice(self.result, support_free=True)

    def test_no_plate_is_not_success(self):
        self.result['sliced_plates'] = []
        with self.assertRaises(ValueError):
            check_slice(self.result)

    def test_warning_requires_review(self):
        self.result['sliced_plates'][0]['warning_message'] = 'Floating regions'
        with self.assertRaises(ValueError):
            check_slice(self.result)

    def test_support_paths_rejected(self):
        self.result['sliced_plates'][0]['feature_type_times']['Support'] = 3.0
        with self.assertRaises(ValueError):
            check_slice(self.result, support_free=True)

    def test_missing_evidence_is_not_support_free(self):
        del self.result['sliced_plates'][0]['feature_type_times']
        with self.assertRaises(ValueError):
            check_slice(self.result, support_free=True)

    def test_failure_on_later_plate_is_checked(self):
        second = copy.deepcopy(self.result['sliced_plates'][0])
        second['warning_message'] = 'Outside bed'
        self.result['sliced_plates'].append(second)
        with self.assertRaises(ValueError):
            check_slice(self.result)


if __name__ == '__main__':
    unittest.main()
