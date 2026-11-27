"""Fixtures sintéticas herméticas com permissões herdadas no Windows."""

from pathlib import Path
import shutil
import sys
import unittest
from uuid import uuid4


BASE = Path(__file__).resolve().parents[1]
sys.path.append(str(BASE / "scripts"))
from workflowlib.storage import initialize, session


class LocalCase(unittest.TestCase):
    def setUp(self):
        self.base = BASE / (".foundation-test-" + uuid4().hex[:16])
        self.base.mkdir()
        self.addCleanup(self.clean_fixture)
        self.space = "synthetic"

    def clean_fixture(self):
        if self.base.resolve(strict=True) != self.base or self.base.parent != BASE:
            raise RuntimeError("invalid_fixture")
        shutil.rmtree(self.base)

    def init(self, capacity=2, attempts=2):
        with session(self.space, create=True, base=self.base) as db:
            initialize(db, capacity, attempts)

    def move(self, operation, *args):
        with session(self.space, base=self.base) as db:
            return operation(db, *args)
