# AR-01 reuse evidence

| Reused capability | Evidence | Use in AR-01 |
|---|---|---|
| Mission Control SPA and navigation | `frontend/src/app/App.tsx`, `components/Layout.tsx`, `components/CommandPalette.tsx` | Route, first-class nav and searchable command in the existing application. |
| Writer workspace API/read model | `backend/mission_control/api/writer.py::list_writer_books`, `backend/mission_control/writer/service.py::WriterService.workspace`, `types/api.ts::WriterWorkspace/WriterBook/WriterChapter/WriterFinding` | Existing report-backed artifact rail and complete evidence fields. No Writer re-score or new API. |
| ALIVE-backed source status/content | `backend/mission_control/api/living_book.py` routes `GET /projects/{project_id}` and `GET /projects/{project_id}/chapters/{chapter_id}`; `types/living-book.ts::LivingBookStatus/LivingBookChapterContent` | Uses current approved read-through boundary and source SHA. No direct file reads from UI. |
| Markdown and book asset rendering | `frontend/src/features/living-book/BookMarkdown.tsx::BookMarkdown` | Shared renderer already used by `LivingBookPage`. |
| Existing Writer detail page | `frontend/src/pages/WriterPage.tsx` | Added chapter-to-Studio deep link; source evidence still remains on Writer. |
| Existing tests/helpers | `frontend/src/test/helpers.tsx`, `WriterPage.test.tsx`, `LivingBookPage.test.tsx` | Added route/workspace/source behavior coverage and reran adjacent page suites. |

No ALIVE Fabric consumer was added. No standalone application, model router, content store, approval system or event envelope was introduced.
