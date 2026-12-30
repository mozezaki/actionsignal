# Review UI verification status

An isolated three-message fixture was built from the actual review templates.
It uses a separate browser storage key and separate CSV filenames. Fixture
decisions are software tests and never human annotations or training data.

Verified through native Chrome on30December2026:

- Synthetic page loads from a local HTML file.
- Subject/body fields are read-only and label-bearing internal IDs are hidden.
- English content renders; the fixture includes Hebrew for later navigation testing.
- Export without a selected decision displays the expected validation message.
- A selected included decision without quality confirmation is blocked.

The user stopped Computer Use before the remaining checks. CSV download,
round-trip import, reload persistence, Hebrew-message navigation and the editable
real-message fixture were not verified end to end. Do not mark them as passed.
No actual review-page decisions or Library files were changed.

tests/prepare_review_ui_fixture.py creates local test pages under ignored
reports/final/ui_fixture. It refuses to overwrite an existing synthetic fixture.
Do not return its CSVs as real review decisions or feed them to dataset approval.
