# Python SDK API Module Reference

All 14 modules are exposed on both `RxResumeClient` (synchronous) and `AsyncRxResumeClient` (asynchronous, `await` on all methods except `agent.resume_message_stream` which returns an async iterator).

## 1. `client.system`

- `get_health() -> SystemHealth`: Unauthenticated health check (`/api/health`) returning service version, database, Redis, and storage statuses.

## 2. `client.resumes`

- `list(limit: int = 10, offset: int = 0, ...) -> list[Resume]`
- `get(resume_id: str) -> Resume`
- `create(data: ResumeImportData) -> Resume`
- `import_resume(data: ResumeImportData) -> Resume`
- `update(resume_id: str, data: dict[str, Any]) -> Resume`
- `update_put(resume_id: str, data: dict[str, Any]) -> Resume`
- `delete(resume_id: str) -> None`
- `duplicate(resume_id: str, ...) -> Resume`
- `export(resume_id: str, format: str = "pdf") -> bytes`
- `download_pdf(resume_id: str) -> bytes`
- `get_pdf_url(resume_id: str) -> str`
- `get_preview_url(resume_id: str) -> dict[str, Any]`
- `export_json_resume(resume_id: str) -> dict[str, Any]`
- `file_import(format: str, file_bytes: bytes, filename: str = "resume") -> Resume`
- `update_metadata(resume_id: str, metadata: dict[str, Any]) -> Resume`
- `lock(resume_id: str, is_locked: bool) -> None`
- `set_password(resume_id: str, password: str) -> None`
- `remove_password(resume_id: str) -> None`
- `verify_password(resume_id: str, password: str) -> bool`
- `get_public_resume(username: str, slug: str) -> Resume`
- `get_versions(resume_id: str) -> list[dict[str, Any]]`
- `get_latest_analysis(resume_id: str) -> dict[str, Any]`
- `get_checks(resume_id: str) -> dict[str, Any]`
- `match_job(resume_id: str, job_description: str) -> dict[str, Any]`
- `check_slug(resume_id: str, slug: str) -> dict[str, Any]`
- `tags() -> list[str]`
- `get_statistics(resume_id: str) -> ResumeStats`
- `get_daily_statistics(resume_id: str, day: int = 30) -> ResumeStats`

## 3. `client.cover_letters`

- `list(...) -> list[CoverLetter]`
- `get(letter_id: str) -> CoverLetter`
- `create(data: CoverLetterCreate | dict[str, Any]) -> CoverLetter`
- `update(letter_id: str, data: dict[str, Any]) -> CoverLetter`
- `delete(letter_id: str) -> None`
- `export(letter_id: str, format: str = "pdf") -> bytes`

## 4. `client.documents`

- `get_counts() -> dict[str, Any]`
- `trash(doc_type: str, doc_id: str) -> None`
- `restore(doc_id: str, doc_type: str = "resume") -> None`
- `purge(doc_id: str, doc_type: str = "resume") -> None`

## 5. `client.custom_domain`

- `get() -> dict[str, Any]`
- `set(hostname: str) -> dict[str, Any]`
- `verify() -> dict[str, Any]`
- `delete() -> None`

## 6. `client.applications`

- `list(...) -> list[Application]`
- `summary(...) -> dict[str, Any]`
- `get(app_id: str) -> Application`
- `create(data: ApplicationCreate) -> Application`
- `close(app_id: str, reason: str = "not-selected") -> Application`
- `delete(app_id: str) -> None`
- `list_tags() -> list[str]`
- `kanban_lanes(...) -> dict[str, Any]`
- `bulk_import(...) -> dict[str, Any]`

## 7. `client.files`

- `upload(...) -> dict[str, Any]`
- `delete(filename: str) -> None`

## 8. `client.career`

- `get_profile() -> dict[str, Any]`
- `update_profile(data: dict[str, Any]) -> dict[str, Any]`
- `list_facts(application_id: str | None = None) -> list[dict[str, Any]]`
- `create_fact(fact_data: dict[str, Any]) -> dict[str, Any]`
- `delete_fact(fact_id: str) -> None`

## 9. `client.auth`

- `list_providers() -> list[str]`
- `export_account() -> dict[str, Any]`
- `delete_account() -> None`

## 10. `client.statistics`

- `get_users_count() -> Any`
- `get_github_stars() -> Any`
- `get_resumes_count() -> Any`
- `get_overview() -> dict[str, Any]`

## 11. `client.agent`

- `list_threads() -> list[dict[str, Any]]`
- `get_thread(thread_id: str) -> dict[str, Any]`
- `create_thread(...) -> dict[str, Any]`
- `get_or_create_thread_for_resume(...) -> dict[str, Any]`
- `delete_thread(thread_id: str) -> None`
- `archive_thread(...) -> dict[str, Any]`
- `send_message(...) -> dict[str, Any]`
- `stop_run(thread_id: str, partial_message: Any | None = None) -> dict[str, Any]`
- `resume_message_stream(thread_id: str, ...)` (SSE stream iterator / async iterator)
- `create_attachment(...) -> dict[str, Any]`
- `delete_attachment(attachment_id: str) -> None`
- `revert_action(action_id: str) -> dict[str, Any]`

## 12. `client.ai_providers`

- `list() -> list[dict[str, Any]]`
- `create(label: str, model: str, api_key: str, base_url: str = "") -> dict[str, Any]`
- `update(provider_id: str, data: dict[str, Any]) -> dict[str, Any]`
- `delete(provider_id: str) -> None`
- `test(provider_id: str) -> bool`

## 13. `client.ai`

- `parse_pdf(file_name: str, file_data: str, provider_id: str) -> dict[str, Any]`
- `parse_docx(file_name: str, file_data: str, provider_id: str) -> dict[str, Any]`
- `chat(payload: dict[str, Any]) -> dict[str, Any]`
- `analyze_resume(resume_id: str, provider_id: str) -> dict[str, Any]`

## 14. `client.flags`

- `list() -> dict[str, Any]`
