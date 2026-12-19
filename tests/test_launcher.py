import os
import tempfile
import unittest
from unittest import mock

import run


class ModelPreparationTests(unittest.TestCase):
    def test_incomplete_existing_malware_model_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            model_dir = os.path.join(
                directory, "ai_engine", "saved_models"
            )
            os.makedirs(model_dir)
            for name in ("ids_model.pkl", "ids_scaler.pkl"):
                with open(os.path.join(model_dir, name), "wb") as model_file:
                    model_file.write(b"ids")

            malware_model = os.path.join(model_dir, "malware_model.pkl")
            with open(malware_model, "wb") as model_file:
                model_file.write(b"preserve these weights")

            with mock.patch.object(run, "ROOT", directory):
                with mock.patch.dict(
                    os.environ, {"OT_SECUREX_RETRAIN_MODELS": ""}
                ):
                    with self.assertRaises(RuntimeError):
                        run.prepare_models()

            with open(malware_model, "rb") as model_file:
                self.assertEqual(model_file.read(), b"preserve these weights")


if __name__ == "__main__":
    unittest.main()
