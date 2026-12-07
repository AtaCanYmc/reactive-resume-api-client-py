# mypy: disable-error-code="misc"
"""Edge case tests for core clients, JSON Resume utilities, mock clients, and CLI helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import httpx
import pytest
import respx

from reactive_resume import (
    AsyncRxResumeClient,
    AuthenticationError,
    NotFoundError,
    ReactiveResumeAPIError,
    ReactiveResumeError,
    RxResumeClient,
)
from reactive_resume.cli import config as cli_config
from reactive_resume.cli.formatters import format_json, print_table
from reactive_resume.cli.main import main as cli_main
from reactive_resume.models import CoverLetterCreate, ResumeImportData
from reactive_resume.testing import AsyncMockRxResumeClient, MockRxResumeClient
from reactive_resume.utils.json_resume import (
    from_json_resume,
    to_json_resume,
    validate_json_resume,
)

BASE_URL = "https://rxresu.me"


# ---------------------------------------------------------------------------
# Core Client & AsyncClient Edge Cases
# ---------------------------------------------------------------------------


class TestClientEdgeCases:
    @respx.mock
    @pytest.mark.parametrize("status_code", [401, 403])
    def test_sync_auth_errors(self, status_code: int) -> None:
        respx.get(f"{BASE_URL}/api/openapi/resumes").mock(
            return_value=httpx.Response(status_code, json={"message": "Unauthorized"})
        )
        with (
            RxResumeClient(base_url=BASE_URL, api_key="bad-key") as client,
            pytest.raises(AuthenticationError) as exc_info,
        ):
            client.resumes.list()
        assert exc_info.value.status_code == status_code

    @respx.mock
    @pytest.mark.asyncio
    @pytest.mark.parametrize("status_code", [401, 403])
    async def test_async_auth_errors(self, status_code: int) -> None:
        respx.get(f"{BASE_URL}/api/openapi/resumes").mock(
            return_value=httpx.Response(status_code, json={"message": "Forbidden"})
        )
        async with AsyncRxResumeClient(base_url=BASE_URL, api_key="bad-key") as client:
            with pytest.raises(AuthenticationError) as exc_info:
                await client.resumes.list()
        assert exc_info.value.status_code == status_code

    @respx.mock
    def test_sync_not_found(self) -> None:
        respx.get(f"{BASE_URL}/api/openapi/resumes/missing").mock(
            return_value=httpx.Response(404, json={"message": "Not found"})
        )
        with (
            RxResumeClient(base_url=BASE_URL, api_key="key") as client,
            pytest.raises(NotFoundError) as exc_info,
        ):
            client.resumes.get("missing")
        assert exc_info.value.status_code == 404

    @respx.mock
    @pytest.mark.parametrize("status_code", [429, 500, 502])
    def test_sync_api_errors_plain_text_body(self, status_code: int) -> None:
        respx.get(f"{BASE_URL}/api/openapi/resumes").mock(
            return_value=httpx.Response(status_code, text="Upstream gateway error")
        )
        with (
            RxResumeClient(base_url=BASE_URL, api_key="key") as client,
            pytest.raises(ReactiveResumeAPIError) as exc_info,
        ):
            client.resumes.list()
        assert exc_info.value.status_code == status_code

    @respx.mock
    @pytest.mark.asyncio
    async def test_async_api_error_plain_text_body(self) -> None:
        respx.get(f"{BASE_URL}/api/openapi/resumes").mock(
            return_value=httpx.Response(503, text="Service unavailable")
        )
        async with AsyncRxResumeClient(base_url=BASE_URL, api_key="key") as client:
            with pytest.raises(ReactiveResumeAPIError) as exc_info:
                await client.resumes.list()
        assert exc_info.value.status_code == 503

    @respx.mock
    def test_sync_204_no_content(self) -> None:
        respx.delete(f"{BASE_URL}/api/openapi/resumes/res-1").mock(return_value=httpx.Response(204))
        with RxResumeClient(base_url=BASE_URL, api_key="key") as client:
            client.resumes.delete("res-1")

    @respx.mock
    @pytest.mark.parametrize(
        "exc",
        [httpx.ConnectError("Connection refused"), httpx.ReadTimeout("Timed out")],
    )
    def test_sync_network_errors(self, exc: Exception) -> None:
        respx.get(f"{BASE_URL}/api/openapi/resumes").mock(side_effect=exc)
        with (
            RxResumeClient(base_url=BASE_URL, api_key="key") as client,
            pytest.raises(ReactiveResumeError),
        ):
            client.resumes.list()

    @respx.mock
    @pytest.mark.asyncio
    async def test_async_network_timeout(self) -> None:
        respx.get(f"{BASE_URL}/api/openapi/resumes").mock(
            side_effect=httpx.ReadTimeout("Timed out")
        )
        async with AsyncRxResumeClient(base_url=BASE_URL, api_key="key") as client:
            with pytest.raises(ReactiveResumeError):
                await client.resumes.list()


# ---------------------------------------------------------------------------
# JSON Resume Utility Edge Cases
# ---------------------------------------------------------------------------


class TestJsonResumeEdgeCases:
    def test_validate_empty_dict(self) -> None:
        is_valid, errors = validate_json_resume({})
        assert is_valid is True
        assert errors == []

    def test_validate_invalid_field_types(self) -> None:
        bad_payload: dict[str, Any] = {
            "basics": "not-a-dict",
            "work": "not-a-list",
            "education": 123,
            "skills": {"name": "Python"},
        }
        is_valid, errors = validate_json_resume(bad_payload)
        assert is_valid is False
        assert len(errors) >= 3

    def test_from_json_resume_minimal_and_unicode(self) -> None:
        data = from_json_resume(
            {
                "basics": {
                    "name": "Ata Can Yaymacı",
                    "label": "Software Engineer",
                    "location": {"city": "İstanbul", "countryCode": "TR"},
                }
            }
        )
        assert data.basics.name == "Ata Can Yaymacı"
        assert "İstanbul" in data.basics.location

    def test_to_json_resume_roundtrip_minimal(self) -> None:
        resume_data = from_json_resume({"basics": {"name": "Ada Lovelace", "email": "ada@ex.com"}})
        exported = to_json_resume(resume_data)
        assert exported["basics"]["name"] == "Ada Lovelace"
        assert exported["basics"]["email"] == "ada@ex.com"


# ---------------------------------------------------------------------------
# Offline Mock Client Edge Cases
# ---------------------------------------------------------------------------


class TestMockClientEdgeCases:
    def test_sync_mock_missing_ids_raise_key_error(self) -> None:
        with MockRxResumeClient() as client:
            with pytest.raises(KeyError):
                client.resumes.get("nonexistent")
            with pytest.raises(KeyError):
                client.resumes.update("nonexistent", {"name": "x"})
            with pytest.raises(KeyError):
                client.resumes.delete("nonexistent")
            with pytest.raises(KeyError):
                client.cover_letters.get("nonexistent")

    @pytest.mark.asyncio
    async def test_async_mock_missing_id_raises_key_error(self) -> None:
        async with AsyncMockRxResumeClient() as client:
            with pytest.raises(KeyError):
                await client.resumes.get("nonexistent")

    @pytest.mark.parametrize("fmt", ["pdf", "docx", "md", "json"])
    def test_mock_resume_export_formats(self, fmt: str) -> None:
        with MockRxResumeClient() as client:
            created = client.resumes.create(
                ResumeImportData(title="Edge CV", slug=f"edge-cv-{fmt}")
            )
            output = client.resumes.export(created.id, format=fmt)
            assert isinstance(output, bytes)
            assert len(output) > 0

    def test_mock_document_trash_restore_purge_lifecycle(self) -> None:
        with MockRxResumeClient() as client:
            created = client.resumes.create(ResumeImportData(title="Trash CV", slug="trash-cv"))
            client.documents.trash("resume", created.id)
            counts = client.documents.get_counts()
            assert isinstance(counts, dict)

            client.documents.restore(created.id, doc_type="resume")
            restored = client.resumes.get(created.id)
            assert restored.id == created.id

            client.documents.purge(created.id, doc_type="resume")

    def test_mock_cover_letters_crud(self) -> None:
        with MockRxResumeClient() as client:
            letter = client.cover_letters.create(
                CoverLetterCreate(title="Backend Role", slug="backend-role", content="Hello")
            )
            fetched = client.cover_letters.get(letter.id)
            assert fetched.name == "Backend Role"
            assert any(item.id == letter.id for item in client.cover_letters.list())
            client.cover_letters.delete(letter.id)
            with pytest.raises(KeyError):
                client.cover_letters.get(letter.id)


# ---------------------------------------------------------------------------
# CLI Config, Formatters, and Setup Edge Cases
# ---------------------------------------------------------------------------


class TestCliEdgeCases:
    def test_load_config_missing_and_corrupted(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        missing_file = tmp_path / "missing.json"
        monkeypatch.setattr(cli_config, "CONFIG_DIR", tmp_path)
        monkeypatch.setattr(cli_config, "CONFIG_FILE", missing_file)

        cfg = cli_config.load_config()
        assert cfg["current_profile"] == "default"

        corrupted_file = tmp_path / "corrupted.json"
        corrupted_file.write_text("{not valid json", encoding="utf-8")
        monkeypatch.setattr(cli_config, "CONFIG_FILE", corrupted_file)

        cfg_corrupted = cli_config.load_config()
        assert cfg_corrupted["current_profile"] == "default"

    def test_formatters_empty_and_none_fields(self, capsys: pytest.CaptureFixture[str]) -> None:
        assert format_json([]) == "[]"
        print_table(["ID", "Name", "Notes"], [["1", None, "ok"], []])
        captured = capsys.readouterr()
        assert "ID" in captured.out

    def test_cli_setup_non_interactive_skip_verify(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        config_file = tmp_path / "config.json"
        monkeypatch.setattr(cli_config, "CONFIG_DIR", tmp_path)
        monkeypatch.setattr(cli_config, "CONFIG_FILE", config_file)
        monkeypatch.setenv("RX_RESUME_URL", "https://rxresu.me")
        monkeypatch.setenv("RX_RESUME_API_KEY", "test-key-123")

        exit_code = cli_main(["setup", "--non-interactive", "--skip-verify"])
        assert exit_code == 0
        assert config_file.is_file()
