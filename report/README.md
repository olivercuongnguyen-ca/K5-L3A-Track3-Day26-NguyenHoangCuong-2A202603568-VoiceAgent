# Báo cáo nộp bài

## Người nộp

- Họ tên và MSSV (hoặc tên nhóm): Nguyễn Hoàng Cương — 2A202603568
- Lớp (L3A / L3B): L3A
- Domain đã chọn: Trợ lý hỏi đáp quy định lab Day 26 (deadline, nộp bài, chấm điểm, checkpoint, cách chạy bot, sự cố thường gặp)

## Video demo

Dài 1–2 phút, có đủ: một câu trả lời đúng, một câu ngoài phạm vi bị từ chối, một lần ngắt lời bot.
Đặt quyền *Bất kỳ ai có đường liên kết đều xem được*.

Link video: <[dán link Google Drive vào đây](https://drive.google.com/file/d/1QNeyWEiJ_bpEdkW_ZtPvgAHpd9LHCopb/view?usp=sharing)>

Kịch bản gợi ý: (1) *"Mấy giờ thì hết hạn nộp bài?"* → trả lời đúng; (2) *"Giá vàng hôm nay bao
nhiêu?"* → từ chối; (3) *"Thang điểm chấm thế nào?"* rồi nói chen *"Thôi, bonus tối đa mấy
điểm?"* khi bot đang đọc → bot dừng và trả lời câu mới.

## Bài nâng cao đã làm

**C — Đo latency tự động.** `src/voice_agent/latency.py` nối `UserBotLatencyObserver` của
Pipecat vào pipeline (`bot.py`), mỗi lượt ghi một dòng `{"role": "latency", "latency_secs": ...,
"parts": [...]}` vào transcript, đầu phiên ghi cấu hình (không có key). Lệnh mới
`voice-agent latency [logs/transcript-*.jsonl]` in TB, p50, p90, min, max từng phiên và tổng.
Test: `tests/test_latency.py` (9 test, gồm một test chạy observer thật của Pipecat với frame
giả lập).

## Khai báo sử dụng AI

| Công cụ | Dùng cho phần nào |
| --- | --- |
| Claude Code (Anthropic) | Viết lại tài liệu lab thành `knowledge/faq.md`, soạn `eval/questions.json`, code + test bài nâng cao C (`latency.py`, lệnh `voice-agent latency`), soạn khung `ARCHITECTURE.md` / `docs/EVALUATION.md` và phân tích lỗi retrieval offline |

Số liệu latency, transcript và kết quả hỏi bằng giọng nói do mình tự đo khi chạy bot, không do AI tạo ra.