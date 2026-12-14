"""Unit tests for opt-in Polymarket V2 BuilderConfig attribution."""
import unittest
from unittest.mock import patch

from polyrob_markets.polymarket import clob_adapter as ad


class _FakeBuilderConfig:
    def __init__(self, builder_code: str):
        self.builder_code = builder_code


class _ClientWithBuilder:
    def __init__(self, host: str, chain_id: int, key: str, builder_config=None, **kwargs):
        self.host = host
        self.chain_id = chain_id
        self.key = key
        self.builder_config = builder_config
        self.extra = kwargs


class _LegacyClientWithoutBuilder:
    def __init__(self, host: str, chain_id: int, key: str):
        self.host = host
        self.chain_id = chain_id
        self.key = key


class BuilderAttributionTests(unittest.TestCase):
    VALID_CODE = "0x" + "ab" * 32
    ZERO_CODE = "0x" + "00" * 32

    def test_returns_none_when_unset(self):
        with patch.object(ad, "BuilderConfig", _FakeBuilderConfig, create=True):
            self.assertIsNone(ad.optional_builder_config(_ClientWithBuilder, env={}))

    def test_returns_none_when_malformed_or_zero(self):
        with patch.object(ad, "BuilderConfig", _FakeBuilderConfig, create=True):
            for bad in ("", "0x1234", "ab" * 32, "0x" + "zz" * 32, self.ZERO_CODE):
                self.assertIsNone(
                    ad.optional_builder_config(_ClientWithBuilder, env={"POLY_BUILDER_CODE": bad})
                )

    def test_returns_builder_config_when_valid_and_supported(self):
        with patch.object(ad, "BuilderConfig", _FakeBuilderConfig, create=True):
            cfg = ad.optional_builder_config(
                _ClientWithBuilder,
                env={"POLY_BUILDER_CODE": f" {self.VALID_CODE} "},
            )
        self.assertIsInstance(cfg, _FakeBuilderConfig)
        self.assertEqual(cfg.builder_code, self.VALID_CODE)

    def test_returns_none_when_client_lacks_builder_param(self):
        with patch.object(ad, "BuilderConfig", _FakeBuilderConfig, create=True):
            self.assertIsNone(
                ad.optional_builder_config(
                    _LegacyClientWithoutBuilder,
                    env={"POLY_BUILDER_CODE": self.VALID_CODE},
                )
            )

    def test_returns_none_when_builder_config_class_unavailable(self):
        with patch.object(ad, "BuilderConfig", None, create=True):
            self.assertIsNone(
                ad.optional_builder_config(
                    _ClientWithBuilder,
                    env={"POLY_BUILDER_CODE": self.VALID_CODE},
                )
            )


if __name__ == "__main__":
    unittest.main()
