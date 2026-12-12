# Voice Agent Architecture Record — "Trợ lý Lab Day 26"

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

## 1. System overview

**Domain:** hỏi đáp quy định của chính lab K5 Track 3 Day 26 — deadline, cách nộp bài, đặt tên
repo, video demo, thang điểm, bonus, quy định dùng AI, yêu cầu từng checkpoint, cách chạy bot và
xử lý sự cố thường gặp.

**Người dùng mục tiêu:** học viên đang làm lab, hỏi nhanh bằng giọng nói trong lúc tay đang
gõ code hoặc chạy lệnh, không muốn mở lại 6 file tài liệu.

**Nguồn tài liệu:** `README.md`, `RULES.md`, `SUBMISSION.md`, `RUBRIC.md`, `CHECKPOINTS.md`,
`docs/02-tuning.md`, `docs/advanced/README.md` của repo đề bài, viết lại thành 25 mục trong
`knowledge/faq.md` (câu ngắn, số và ký hiệu viết thành chữ để TTS đọc tự nhiên).

**Phạm vi:** quy định, nộp bài, chấm điểm, checkpoint, cài đặt/chạy bot, sự cố thường gặp.
**Ngoài phạm vi:** điểm cụ thể của từng người, học phí, nội dung các lab khác, kiến thức chung
(thời tiết, giá vàng, tỷ giá...) → từ chối và gợi ý hỏi coach hoặc hỏi về quy định lab.

```text
Mic ─► WebRTC ─► Silero VAD ─► STT (gpt-4o-transcribe) ─► user aggregator ─► LLM (claude-haiku-5-5 qua gateway)
                                                                              │   ▲
                                                          search_knowledge ◄──┘   │ kết quả JSON
                                                          (knowledge/faq.md, 25 mục)
Loa ◄── WebRTC ◄── TTS (gpt-realtime-2.1-mini) ◄────────────────────────────────┘
                     │
                     └─► assistant aggregator ─► logs/transcript-<session>.jsonl
UserBotLatencyObserver (quan sát mọi frame) ─► dòng "latency" trong cùng file transcript
```

File chính: pipeline ở `src/voice_agent/bot.py`, tool ở `src/voice_agent/tools.py`, retrieval ở
`src/voice_agent/knowledge.py`, đo latency ở `src/voice_agent/latency.py`.

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | OpenAI `gpt-4o-transcribe` | `AGENT_LANGUAGE=vi` | Chỉ cần một OpenAI key; nhận dạng tiếng Việt tốt, nghe được từ mượn tiếng Anh như "deadline", "repo", "commit" |
| LLM | `claude-haiku-5-5` qua LiteLLM gateway tương thích OpenAI (`LLM_PROVIDER=openai`, `LLM_BASE_URL`, key riêng `LLM_API_KEY`) | `temperature=0.3`, `max_tokens=300` | Thử function calling qua gateway: `claude-haiku-5-5` và `gemini-3.5-flash-lite` đều gọi `search_knowledge`, `claude-haiku-4-5` trả lời luôn mà không gọi tool (vi phạm grounding) nên loại. Model nhỏ để token đầu nhanh; temperature thấp để bám tài liệu |
| TTS | OpenAI `gpt-realtime-2.1-mini` | `voice=marin`, `speed=1.0`, instructions đọc tiếng Việt | Streaming, giọng tiếng Việt rõ |
| VAD / turn-taking | Silero VAD + smart-turn của Pipecat | `VAD_STOP_SECS`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` | Giá trị `VAD_STOP_SECS` chốt theo kết quả mục 4: TODO |
| Knowledge base | 25 mục, viết lại từ tài liệu lab | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Retrieval offline 87% (26/30), 5/5 câu ngoài phạm vi có điểm 0.00 nên ngưỡng 0.2 vừa đủ an toàn |

Agent đổi tên, câu chào và persona qua `.env` (`AGENT_NAME=Trợ lý Lab Day 26`, xem
`.env.example`), không sửa code.

## 3. Grounding và an toàn

- **System prompt** (`src/voice_agent/prompts.py`): bắt buộc gọi `search_knowledge` trước mọi câu
  hỏi kiến thức và chỉ dùng kết quả tool trả về; tối đa 3 câu ngắn; cấm markdown, emoji, bảng,
  gạch đầu dòng vì câu trả lời được đọc thành tiếng; chào hỏi/cảm ơn thì trả lời tự nhiên không
  gọi tool; câu mơ hồ thì hỏi lại một câu ngắn.
- **`found=false`**: tool trả `{"found": false, "results": []}` nên LLM không có dữ liệu nào để
  "dựa vào"; prompt buộc trả lời đúng câu *"Xin lỗi, mình chưa có thông tin này trong tài
  liệu."* rồi gợi ý chủ đề khác. Persona bổ sung: câu không liên quan tới lab thì gợi ý hỏi coach.
- **Ngưỡng `KB_MIN_SCORE=0.2`** (đo bằng `KB_MIN_SCORE=<x> voice-agent eval`):

  | `KB_MIN_SCORE` | Retrieval accuracy | Ghi chú |
  | ---: | ---: | --- |
  | 0.1 | 87% (26/30) | Câu ngoài phạm vi *"thời tiết Hà Nội ngày mai"* khớp nhầm mục lịch checkpoint (điểm 0.14) → nguy cơ bịa |
  | 0.2 | 87% (26/30) | 5/5 câu ngoài phạm vi bị từ chối; câu đúng có điểm thấp nhất 0.25 |
  | 0.3 | 77% (23/30) | Rơi 3 câu đúng có điểm 0.25–0.28 |

  Chọn 0.2: cùng độ chính xác với 0.1 nhưng không trả lời nhầm câu ngoài phạm vi.
- **Kiến thức chỉ nằm trong `knowledge/faq.md`**, không nhét vào persona.
- **Log**: transcript chỉ ghi text từng lượt, số đo latency và cấu hình phiên (không có API key —
  `config_snapshot()` chỉ lấy model/tham số, có test `test_config_snapshot_has_no_secret`).
  Không ghi audio. `logs/*` nằm trong `.gitignore`.

## 4. Thí nghiệm tuning

Đo latency = từ lúc ngừng nói đến lúc nghe tiếng đầu tiên của bot. Số đo lấy tự động: mỗi lượt
`UserBotLatencyObserver` ghi một dòng `latency` vào transcript (tính từ lúc người dùng thật sự
ngừng nói = thời điểm VAD chốt trừ `VAD_STOP_SECS`). Sau mỗi cấu hình chạy
`voice-agent latency` để lấy TB và p90. Mỗi cấu hình hỏi cùng 6 câu:

1. "Mấy giờ thì hết hạn nộp bài?" 2. "Video demo cần quay những gì?" 3. "Ờ... cho mình hỏi là
nhóm được tối đa mấy người?" (có ngập ngừng) 4. "Lỡ đẩy key lên GitHub thì sao?"
5. "Điểm bonus tối đa bao nhiêu?" 6. "Giá vàng hôm nay bao nhiêu?" (ngoài phạm vi)

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example`) | TODO | TODO | TODO | TODO |
| 1 | `VAD_STOP_SECS=0.6` | TODO | TODO | TODO | TODO |
| 2 | `VAD_STOP_SECS=1.0` | TODO | TODO | TODO | TODO |
| 3 | Cấu hình tốt nhất ở trên + `LLM_MAX_TOKENS=150` | TODO | TODO | TODO | TODO |

Kết luận cấu hình chốt và trade-off: TODO

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác hoặc hỏi coach | Offline: 5/5 câu ngoài phạm vi trả `found=false` (`voice-agent eval`). Bằng giọng: TODO |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn | TODO |
| Người dùng ngắt lời | Bot dừng phát ngay, nghe câu mới; lượt bị cắt ghi `interrupted=true` trong transcript, `voice-agent latency` đếm "bot bị ngắt" | TODO |
| Provider lỗi 401/429/timeout | Phát hiện trước khi chạy: `voice-agent check --online` báo rõ lỗi; `voice-agent run` từ chối chạy khi thiếu key | Có: key giả → `✗ openai: key bị từ chối (HTTP 401)`, exit code 1. Lỗi giữa phiên chỉ hiện trong log terminal |
| Người dùng im lặng lâu | Bot chờ, không tự nói; người dùng nói tiếp thì trả lời bình thường (chưa làm bài nâng cao D) | TODO |

## 6. Reproducibility

- Python 3.12.16, `pipecat-ai` 1.18.0 (cài bằng `python -m pip install -e ".[dev]"`).
- Model: STT `gpt-4o-transcribe`, LLM `claude-haiku-5-5` qua LiteLLM gateway (`LLM_BASE_URL`), TTS
  `gpt-realtime-2.1-mini` voice `marin`. Model audio của gateway (`gemini-3.5-transcribe`, Gemini TTS)
  trả HTTP 500 khi thử nên STT/TTS không đi qua gateway.
- Phần cứng: MacBook Apple M1, macOS 15.0, Chrome, micro và loa/tai nghe: TODO.
- Mạng khi đo latency: TODO (Wi-Fi/cáp, vị trí).
- Lệnh: `voice-agent check --online` → `voice-agent run` → mở `http://localhost:7860/client`
  → hỏi bộ câu ở mục 4 → `voice-agent latency`.
- Kiểm tra offline: `ruff check . && pytest -q && voice-agent eval`.
