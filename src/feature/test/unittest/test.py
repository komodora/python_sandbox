import unittest
from unittest.mock import MagicMock, patch

import utils


class MyTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        print(">>> setUpClass")

    @classmethod
    def tearDownClass(cls) -> None:
        print(">>> tearDownClass")

    def setUp(self) -> None:
        print(">> setUp")

    def tearDown(self) -> None:
        print(">> tearDown")

    def test_a_and_b(self) -> None:
        print("> test_a_and_b")
        a = 1
        b = 1
        self.assertEqual(a, b, "aとbが等しい")  # noqa: PT009

    def test_is_instance(self) -> None:
        print("> test_is_instance")
        self.assertIsInstance(1, int, "1がintのインスタンスか")  # noqa: PT009

    @patch("utils.fetch_data")
    def test_mock(self, mock_fetch: MagicMock) -> None:
        print("> test_mock")

        mock_fetch.return_value = "retval"
        result: str = utils.fetch_data()

        self.assertEqual(result, "retval")  # noqa: PT009

    @unittest.skip("常にスキップ")
    def test_skip(self) -> None:
        self.fail("shouldn't happen")

    @unittest.skipIf(True, "conditionがTrueのときスキップ")  # noqa: FBT003
    def test_skipif(self) -> None:
        self.fail("shouldn't happen")


if __name__ == "__main__":
    unittest.main()
