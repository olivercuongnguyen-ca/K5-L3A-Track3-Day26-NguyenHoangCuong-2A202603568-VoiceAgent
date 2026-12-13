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
Mic ─► WebRTC ─► Silero VAD ─► STT (gpt-4o-transcribe) ─► user aggregator ─► LLM (gpt-4.1-mini)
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
| LLM | OpenAI `gpt-4.1-mini` | `temperature=0.3`, `max_tokens=150` | Cả pipeline chỉ cần một OpenAI key; hỗ trợ function calling ổn định, token đầu nhanh; temperature thấp để bám tài liệu |
| TTS | OpenAI `gpt-realtime-2.1-mini` | `voice=marin`, `speed=1.0`, instructions đọc tiếng Việt | Streaming, giọng tiếng Việt rõ |
| VAD / turn-taking | Silero VAD + smart-turn của Pipecat | `VAD_STOP_SECS=0.6`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` | 0.6 nhanh ngang 0.2 trong mức dao động đo được, không cắt lời, chịu ngập ngừng tốt hơn; 1.0 chậm hơn ~1s mà không thêm lợi ích (mục 4) |
| Knowledge base | 25 mục, viết lại từ tài liệu lab | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Retrieval offline 87% (26/30), 5/5 câu ngoài phạm vi có điểm 0.00 nên ngưỡng 0.2 vừa đủ an toàn |

Agent đổi tên, câu chào và persona qua `.env` (`AGENT_NAME=Trợ lý Lab Day 26`, xem
`.env.example`), không sửa code.

## 3. Grounding và an toàn

- **System prompt** (`src/voice_agent/prompts.py`): tối đa 3 câu ngắn; cấm markdown, emoji, bảng,
  gạch đầu dòng vì câu trả lời được đọc thành tiếng; chào hỏi/cảm ơn thì trả lời tự nhiên không
  gọi tool.
- **Siết grounding sau thí nghiệm #1.** Bản gốc chỉ bắt gọi tool "với câu hỏi kiến thức". Ở
  `transcript-f6570247`, STT nghe *"Mấy giờ thì em làm bài?"*, LLM tự coi là không cần tool và bịa
  *"làm bài lúc nào cũng được"*. Prompt mới: mọi câu trừ chào hỏi/cảm ơn/tạm biệt phải gọi
  `search_knowledge` **trước khi nói bất cứ điều gì**, kể cả khi nghĩ đã biết hoặc câu có vẻ ngoài
  phạm vi; query viết theo ý đoán vì chữ STT có thể sai; chỉ nói thông tin trong kết quả tool;
  kết quả không trả lời đúng câu hỏi thì coi như `found=false`; câu vô nghĩa/lẫn tiếng nước khác
  thì hỏi lại, không đoán. Test: `test_system_prompt_forbids_answering_without_tool`.
  Kiểm tra bằng text với `gpt-4.1-mini` (cùng câu chào trong ngữ cảnh): câu nghe sai trên gọi tool
  3/3 lần và chỉ đọc lịch checkpoint/deadline từ tài liệu; *"Lỡ đẩy key lên github"* trả lời đúng 2/2
  (LLM viết lại query nên vượt được lỗi retrieval); câu vô nghĩa → hỏi lại; *"giá vàng"* → gọi tool
  rồi từ chối; *"cảm ơn"* → không gọi tool.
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
`voice-agent latency` để lấy TB và p90. Mỗi cấu hình hỏi cùng 6 câu. #0–#2 chạy với prompt gốc; #3 chạy sau khi siết prompt (mục 3), nên
#3 khác #1 ở hai điểm: `LLM_MAX_TOKENS` và prompt.

1. "Mấy giờ thì hết hạn nộp bài?" 2. "Video demo cần quay những gì?" 3. "Ờ... cho mình hỏi là
nhóm được tối đa mấy người?" (có ngập ngừng) 4. "Lỡ đẩy key lên GitHub thì sao?"
5. "Điểm bonus tối đa bao nhiêu?" 6. "Giá vàng hôm nay bao nhiêu?" (ngoài phạm vi)

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example`, `VAD_STOP_SECS=0.2`) — `transcript-7d8be63b` | 4.98 (p90 6.40) | 0 | 5/6 | Câu *"Lỡ đẩy key lên github"* bị từ chối dù có trong tài liệu (lỗi retrieval, khớp phân tích offline). Không bị cắt lời kể cả câu *"Cho mình hỏi là..."* |
| 1 | `VAD_STOP_SECS=0.6` — `transcript-f6570247` | 4.55 (p90 5.97) | 0 | 4/6 | STT nghe *"Mấy giờ thì em làm bài?"*, LLM **không gọi tool và bịa** (*"làm bài lúc nào cũng được"*). Câu key vẫn bị từ chối. Câu có ngập ngừng *"Ờ... cho mình hỏi..."* không bị cắt |
| 2 | `VAD_STOP_SECS=1.0` — `transcript-5ac37f71` | 5.78 (p90 7.80) | 0 | 6/6 | Chậm nhất: chờ im lặng tăng lên 1.0s. Một lượt STT ra chữ vô nghĩa (tiếng nước khác), bot hỏi lại đúng quy tắc. Câu key lần này trả lời đúng nhờ LLM viết lại query có *"API key"* |
| 3 | #1 (`VAD_STOP_SECS=0.6`) + `LLM_MAX_TOKENS=150` + prompt grounding chặt hơn (mục 3) — `transcript-1b1f764b` | 5.95 (p90 7.38) | 0 | 6/6 | Không bịa câu nào; câu *"Lỡ đẩy key lên GitHub"* trả lời đúng. STT ra chữ Lào vô nghĩa ở một lượt → bot hỏi lại (lượt thứ 7). Câu *"giá vàng"* vẫn không gọi tool nhưng từ chối đúng. Chậm hơn #1 do turn detection (xem dưới), không do token hay prompt |

Phân rã latency trung bình mỗi lượt (từ dòng `latency` trong transcript, giây):

| Phần | #0 (0.2) | #1 (0.6) | #2 (1.0) | #3 (0.6, 150 tok) |
| --- | ---: | ---: | ---: | ---: |
| Chờ im lặng (endpointing wait) | 0.20 | 0.60 | 1.00 | 0.60 |
| Turn detection (smart-turn) | 0.28 | 0.02 | 0.15 | 0.85 |
| STT (transcription) | 1.41 | 1.10 | 1.31 | 1.42 |
| LLM inference | 0.94 | 0.88 | 1.05 | 0.94 |
| Gọi tool `search_knowledge` | 0.27 | 0.28 | 0.26 | 0.30 |
| Gom câu cho TTS | 0.34 | 0.30 | 0.40 | 0.40 |
| TTS âm thanh đầu | 0.79 | 0.87 | 0.91 | 0.85 |

Vì sao #3 chậm hơn #1: turn detection từng lượt của #3 là 1.75, 0.03, 2.07, 0.01, 2.01, 0.01,
0.06 giây — 3/7 lượt mô hình smart-turn cho rằng người dùng chưa nói xong và chờ thêm ~2s (lượt
*"Uh... cho mình hỏi..."* là một trong số đó). Ở #1 mọi lượt dưới 0.04s. LLM inference (0.94 so với
0.88) và tool (0.30 so với 0.28) gần như không đổi, nên prompt mới và `LLM_MAX_TOKENS` không làm
chậm. `LLM_MAX_TOKENS` chỉ giới hạn độ dài câu trả lời, không ảnh hưởng thời gian ra âm thanh đầu;
các câu trả lời 3 câu ngắn đều nằm gọn trong 150 token.

**Cấu hình chốt: #3** — `VAD_STOP_SECS=0.6`, `LLM_MAX_TOKENS=150`, prompt grounding chặt hơn.

- **Chất lượng trước tốc độ:** #3 là cấu hình duy nhất 6/6 mà không có câu bịa. #1 nhanh nhất nhưng
  bịa một câu — lỗi nặng nhất với agent hỏi đáp tài liệu.
- **`VAD_STOP_SECS`:** 0.2 và 0.6 chênh nhau trong mức dao động giữa các lần chạy (4.98 so với
  4.55s), không lần nào bị cắt lời. Chọn 0.6 vì chịu được ngập ngừng tốt hơn khi người dùng nghĩ
  giữa câu. 1.0 thêm thuần thời gian chờ (TB 5.78s, p90 7.80s) mà không thêm lợi ích.
- **`LLM_MAX_TOKENS=150`:** giữ vì chặn câu trả lời dài và chi phí, không tốn latency.
- **Trade-off còn lại:** latency 4.5–6s vẫn cao hơn mức hội thoại tự nhiên (~1s). Hai phần lớn nhất
  không phụ thuộc tham số đã thử: STT 1.1–1.4s (`gpt-4o-transcribe` chỉ chạy sau khi hết lượt, không
  streaming) và turn detection dao động 0–2s. Thí nghiệm tiếp theo nên là STT streaming (Deepgram,
  cần key riêng) — chưa làm vì chỉ có OpenAI key.

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác hoặc hỏi coach | Offline: 5/5 câu ngoài phạm vi trả `found=false` (`voice-agent eval`). Bằng giọng: *"Giá vàng hôm nay bao nhiêu?"* bị từ chối đúng ở cả 4 phiên tuning |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn | Một phần: `transcript-5ac37f71` STT ra chữ vô nghĩa → bot *"Bạn vui lòng nói lại câu hỏi rõ hơn"* (đúng). Nhưng `transcript-f6570247` STT nghe sai thành câu có nghĩa → LLM bịa, không hỏi lại (lỗi) → đã siết prompt (mục 3), kiểm tra lại bằng text: gọi tool 3/3 lần, không bịa |
| Người dùng ngắt lời | Bot dừng phát ngay, nghe câu mới; lượt bị cắt ghi `interrupted=true` trong transcript, `voice-agent latency` đếm "bot bị ngắt" | Có: `transcript-33ab8402` có 7 lượt `interrupted=true`, câu sau của người dùng vẫn được STT và trả lời bình thường. Phần lớn là tôi nói chen để chạy nhanh bộ eval, chưa quay riêng |
| Provider lỗi 401/429/timeout | Phát hiện trước khi chạy: `voice-agent check --online` báo rõ lỗi; `voice-agent run` từ chối chạy khi thiếu key | Có: key giả → `✗ openai: key bị từ chối (HTTP 401)`, exit code 1. Lỗi giữa phiên chỉ hiện trong log terminal |
| Người dùng im lặng lâu | Bot chờ, không tự nói; người dùng nói tiếp thì trả lời bình thường (chưa làm bài nâng cao D) | Chưa kiểm tra riêng. Khoảng lặng dài nhất giữa hai lượt trong phiên eval là 38s (gồm cả lúc bot nói), bot không tự nói thêm; chưa có thử nghiệm im lặng có chủ đích |

## 6. Reproducibility

- Python 3.12.16, `pipecat-ai` 1.18.0 (cài bằng `python -m pip install -e ".[dev]"`).
- Model: STT `gpt-4o-transcribe`, LLM `gpt-4.1-mini`, TTS `gpt-realtime-2.1-mini` voice `marin`
  (cả ba dùng chung một `OPENAI_API_KEY`).
- Phần cứng: MacBook Apple M1, macOS 15.0; micro và loa ngoài của máy, **không dùng tai nghe**.
- Mạng khi đo latency: Wi-Fi, Hà Nội. Mọi lượt gọi OpenAI qua Internet nên số đo gồm cả độ trễ mạng đến máy chủ OpenAI ở nước ngoài.
- Lệnh: `voice-agent check --online` → `voice-agent run` → mở `http://localhost:7860/client`
  → hỏi bộ câu ở mục 4 → `voice-agent latency`.
- Kiểm tra offline: `ruff check . && pytest -q && voice-agent eval`.
