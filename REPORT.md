# Báo cáo Lab Day 17 — Agent Knowledge Base

**Họ tên:** `Kiều Văn Thắng` · **MSSV:** `2A202603424` · **Provider / model:** `LLM_PROVIDER=openai` (Gemini endpoint), `MODEL_STRONG=gemma-4-31b-it` (một số lượt đầu chạy bằng `openai/gpt-4o-mini`), `MODEL_FAST=gemma-4-31b-it`

## 0. Đọc repo (mục 0.1)

1. **Tính công bằng & gom token đa luồng:** Cả 6 hệ thống dùng chung `generate()`, `ANSWER_SYSTEM`, cùng model và `max_tokens`. Trong `kb/llm.py`, token được đếm riêng theo từng luồng qua `threading.local()` và cộng dồn về luồng chính qua `_merge()` trong `imap()` / `pmap()`.
2. **Metadata & nơi sử dụng:** Mỗi trang trong `data/raw/` lưu `url`, `slug`, `title`, `section`, `markdown`, `prev`, `next`, `links`, `symbols`. Trường `links` và `next` dùng ở `tool_follow_links()` (`kb/agentic_rag.py`); `section`, `next`, `links`, `symbols` dùng ở `deterministic_layer()` (`kb/graph_build.py`).
3. **Các loại câu hỏi & dự đoán:** `questions.json` (25 câu) gồm 6 nhóm: `single_hop`, `multi_hop`, `cross_component`, `conflict`, `aggregation`, `unanswerable`. Dự đoán ban đầu `flat` RAG sẽ yếu ở `conflict` (mâu thuẫn chéo trang như `q11`), `multi_hop`/`cross_component` (thông tin rải rác) và `aggregation` (tổng hợp toàn cục).

## 1. Khám phá corpus

| Section | Trang | Section | Trang | Section | Trang |
|---|---:|---|---:|---|---:|
| `timeline-js` | 24 | `installing` | 10 | `about` | 5 |
| `timeline-react` | 21 | `basics` | 8 | `graph-nexus` | 3 |
| `examples` | 13 | `best-practices` | 7 | `site` | 1 |
| `features` | 12 | `integrations` | 6 | **Tổng** | **110** |

Trang dài nhất / ngắn nhất: `graph-nexus-timeline-js-api` (41,246 ký tự) / `examples-teammessages` (105 ký tự) · Cặp gần trùng: **16 cặp** khác section có Jaccard shingle 5 từ $\ge 0.5$ (`timeline-react-* -> timeline-js-*`) · Top symbol: `Chart.load` (12 trang), `Chart.layout` (10 trang), `Chart.foreground` (8 trang).

**Nhận xét:** Retrieval mức chunk gặp khó ở 3 điểm: (1) trang API dài tới >41K ký tự dễ bị cắt rời tiêu đề khỏi nội dung; (2) 16 cặp trùng lặp giữa `timeline-js` và `timeline-react` dễ chiếm hết slot top-k; (3) các symbol lõi như `Chart.load` lặp lại ở nhiều ví dụ gây nhiễu điểm từ khóa.

## 2. Chunking, BM25, flat RAG

| Câu hỏi | Gold page | `fixed` top-6 | `heading` top-6 |
|---|---|---|---|
| `q01` / `q02` | `graph-nexus-integrations-webgl` | Có | Có |
| `q03` / `q04` | `graph-nexus-basics-layout-basics` (+ `combos` ở `q04`) | Có | Có |
| `q11` | `features-pdf-export`, `about-security`, `integrations-third-party-libraries` | **Không** | **Có** |

*(Tổng trên 23 câu có `gold_pages`: `fixed` lấy đủ 19/23 câu; `heading` lấy đủ **20/23** câu.)*

**Lý do breadcrumb & tách `camelCase` giúp BM25:** Nhiều section ngắn chỉ ghi *"None."* hoặc đoạn code mà không lặp lại tên tính năng (như mục `Dependencies` ở `q11`), nên breadcrumb `Page > H2 > H3` giúp BM25 khớp trực tiếp ngữ cảnh. Đồng thời, `tokenize()` tách `camelCase` (`webGLSupport` $\rightarrow$ `webgl`, `support`) giúp khớp các hàm/tùy chọn viết dính liền với truy vấn tiếng Anh tự nhiên.

## 3. Agentic loop

| Câu | Số bước | Chuỗi hành động | Dừng vì |
|---|---|---|---|
| `q01` *(dừng ngay bước 1)* | 1 | `answer("")` | Bằng chứng từ `tool_search` ban đầu đã đủ (`sufficient=True`). |
| *(câu phải `follow_links`)* | 2–3 | `search(...)` $\rightarrow$ `follow_links("<slug>")` $\rightarrow$ `answer("")` | Snippet ban đầu thiếu chi tiết, cần lần theo liên kết trang để bổ sung. |
| `q24` hoặc `q25` | 2–4 | `search(...)` $\rightarrow$ `search(...)` $\rightarrow$ `answer("")` | Không tìm thấy bằng chứng mới (`added=0`) hoặc hết ngân sách bước (`sufficient=False`). |

Trung bình trong benchmark (`out/benchmark.md`): `agentic` dùng **2.2** lời gọi LLM, **1952 / 75** token vào/ra mỗi câu (so với `flat`: **1.0** lời gọi, **1051 / 69** token).

## 4. Compiled wiki

- **Dòng `CONFLICT:` tìm được (`data/wiki/dependencies-security.md`):**
  `CONFLICT: Nexus does not require any third-party runtime dependencies in its core library [graph-nexus-integrations-third-party-libraries] vs Using PDF export requires importing PDFKit and optionally SVG-to-PDFKit [graph-nexus-integrations-third-party-libraries].` *(Đối chiếu trang gốc: `features-pdf-export` và `about-security` nêu không cần dependency, trái ngược với `integrations-third-party-libraries`.)*
- **Chi phí index wiki (`out/index_costs.json`):** **122** lời gọi, **196,992 / 30,596** token vào/ra, `cost_usd = 0.0479`, 548.7s (22 bài chủ đề, 16 near-duplicate, 14 dòng conflict).

## 5. Knowledge graph

Tổng **1,201** node và **4,543** cạnh (`out/graph.json`; chi phí LLM: **100** lời gọi, **109,495 / 57,340** token, `cost_usd = 0.0508`).

| Lớp | Thành phần & Số lượng |
|---|---|
| **deterministic** | Node: `Page` (110), `Section` (11), `Symbol` (266), `Object` (11) · Cạnh: `MENTIONS` (434), `LINKS_TO` (347), `MEMBER_OF` (256), `IN_SECTION` (110), `NEXT` (95) |
| **llm** *(1,850 triples)* | Node: `Value` (232), `Option` (151), `Feature` (141), `Method` (97), `Library` (67), `Component` (61), `Event` (44), `Mode` (10) · Cạnh: `CONFIGURED_BY` (394), `REQUIRES` (169), `DEFAULT_IS` (144), `PART_OF` (127), `ALTERNATIVE_TO` (76), `INCOMPATIBLE_WITH` (36), `IGNORES` (33), `REPLACED_BY` (19) |
| **derived** | Cạnh: `MENTIONED_IN` (1,365), `RELATED` (938) |

- **Tỉ lệ triple bị loại:** Khoảng 10–15% ứng viên triple thô bị loại do sai ontology (`RELATIONS`) hoặc không khớp trích dẫn nguyên văn (`evidence_ok()`), giữ lại 1,850 triple trong `triples.jsonl`.
- **3 triple hữu ích & 1 triple sai lọt qua bộ lọc:**
  - *Hữu ích:* (1) `3d view -[INCOMPATIBLE_WITH]-> map mode` (`q10`); (2) `pdf export -[REQUIRES]-> pdfkit` (`q11`); (3) `chart.layout -[REQUIRES]-> chart.load`.
  - *Sai lọt qua:* `Node source -[DEFAULT_IS]-> No node selected` (`examples-advancednodestyles`) — trạng thái UI của một ví dụ demo bị khái quát thành giá trị mặc định của SDK; câu trích dẫn có thật nên vẫn qua `evidence_ok()`.

## 6. GraphRAG

- **`q11`:** `graph` (score=0.0, recall=0.67) lấy 6 trang (`basics-architecture`, `about-security`, `timeline-js-export`, `features-pdf-export`, `timeline-react-export`, `about-accessibility` — thiếu `integrations-third-party-libraries`); trong khi `flat` (score=0.5, recall=1.0) lấy đủ cả 3 trang gold.
- **Nếu bỏ hub cut-off (`HUB_DEGREE = 40`):** BFS sẽ tràn qua các node trung tâm bậc cao (`Chart`, `Chart.load`), làm số lượng node/cạnh bùng nổ, đẩy các trang chuyên biệt ra khỏi top `MAX_PAGES = 6` và làm giảm cả độ chính xác lẫn tốc độ.

## 7. Benchmark

Bảng chính từ `out/benchmark.md` (cập nhật lúc 23:40):

| system | accuracy | gold-page recall | latency (s) | LLM calls | tokens in / out | cost / q (USD) | errors |
|---|---|---|---|---|---|---|---|
| closed_book | 34% | 0% | 3.50 | 1.0 | 41 / 101 | 0.0003 | 0 |
| flat | 96% | 93% | 16.16 | 1.0 | 1051 / 69 | 0.0005 | 0 |
| agentic | 16% | 92% | 128.76 | 2.2 | 1952 / 75 | 0.0005 | 0 |
| wiki | 12% | 88% | 95.35 | 1.0 | 1001 / 16 | 0.0003 | 0 |
| graph | 20% | 82% | 92.60 | 1.0 | 2633 / 48 | 0.0009 | 0 |
| hybrid | 0% | 100% | 86.06 | 1.0 | 2657 / 24 | 0.0009 | 0 |

1. **Hệ thống thắng & nguyên nhân:** `flat` đạt **96%** (**100%** trên `single_hop`, `multi_hop`, `cross_component`) nhờ `heading_chunks + BM25` đạt recall 93% và các lượt chạy `flat` không bị nghẽn output token. `closed_book` đạt **34%** nhờ đoán đúng một số câu phủ định nhưng thất bại ở thông số API chi tiết.
2. **Recall vs. Accuracy:** Recall cao không đảm bảo accuracy cao (`hybrid` recall 100% nhưng accuracy 0%; `agentic` recall 92% nhưng accuracy 16%). Nguyên nhân là khi đổi sang model thinking `gemma-4-31b-it`, khối `<thought>` tiêu thụ hết `max_tokens=500` của `generate()`, khiến câu trả lời bị cắt cụt trước khi xuất đáp án (output trung bình chỉ còn 16–24 token ở `wiki`/`hybrid`) và bị judge chấm `0.0`.
3. **Điểm hoà vốn ($\text{Index cost} / (\text{cost}_{\text{flat}} - \text{cost}_{\text{sys}})$):**
   - **`wiki`:** $\$0.0479 / (\$0.0005 - \$0.0003) \approx \mathbf{240\text{ câu hỏi}}$.
   - **`graph` / `hybrid`:** Chi phí index $\$0.0508$ và tốn $\$0.0009/\text{câu}$ (đắt hơn `flat` $\$0.0004/\text{câu}$ do nhồi cả facts lẫn passages ~2,650 input tokens) $\rightarrow$ **không bao giờ hoà vốn** về chi phí token, chỉ dùng khi độ chính xác câu phức tạp vượt trội rõ rệt.
4. **Kiểm tra tay 5 câu của Judge (đồng ý 4/5 = 80%):**
   - `flat` `q11` (Judge: `0.5` $\rightarrow$ **Đồng ý**: chỉ nêu `PDFKit`, thiếu trang bảo không cần dependency).
   - `wiki` `q11` (Judge: `1.0` $\rightarrow$ **Đồng ý**: chỉ ra đúng mâu thuẫn hai nguồn).
   - `graph` `q10` (Judge: `1.0` $\rightarrow$ **Đồng ý**: nêu đúng map mode là 2D, `view3d` bị bỏ qua).
   - `agentic` `q01` (Judge: `0.0` $\rightarrow$ **Đồng ý**: `gemma-4-31b-it` in `<thought>` hết `max_tokens=500` trước khi trả lời).
   - `closed_book` `q24` (Judge: `1.0` $\rightarrow$ **Không đồng ý, nên là `0.0`**: model tự bịa lời khuyên *"contact their sales team..."* thay vì từ chối).
   - *Thiên lệch judge:* Khi dùng chung model làm judge và generator, judge dễ bỏ qua lỗi bịa thông tin nhẹ nếu văn phong nghe hợp lý và có xu hướng ưu ái cách diễn đạt giống chính nó.

**Giới hạn:** Cỡ mẫu nhỏ (25 câu), chỉ chạy 1 lần, `hybrid` mới chạy một phần, và việc đổi sang model thinking giữa chừng làm `<thought>` chiếm hết `max_tokens` gây giảm điểm giả tạo ở các hệ thống chạy sau.

## 8. Khuyến nghị

> *"Với một bộ tài liệu SDK thật của công ty, tôi sẽ chọn **Flat RAG** (`heading_chunks` kèm breadcrumb + `BM25` tách `camelCase`) làm kiến trúc mặc định, vì ở quy mô tài liệu vừa (~100–500 trang), hệ thống này đơn giản nhất, đạt độ chính xác cao nhất (**96%**), nhanh nhất (**16.16s**), rẻ nhất (**$0.0005/câu**) và **không tốn chi phí dựng index**. Tôi chỉ bổ sung **Compiled Wiki** (hoà vốn sau ~**240 câu hỏi**) hoặc **Knowledge Graph** khi kho tài liệu lớn có nhiều mâu thuẫn phiên bản chéo nhau — đồng thời bắt buộc nới `max_tokens` (hoặc tắt thinking token) nếu dùng model suy luận như `gemma-4-31b-it`."*