# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

## 1. Retrieval offline

Bộ eval: 30 câu (25 trong phạm vi, 5 ngoài phạm vi), viết theo văn nói, có câu không dấu
(*"lam nhom thi ai nop len LMS"*, *"file eval questions json can bao nhieu cau"*) và câu dùng từ
khác heading (*"em lỡ đẩy key openai lên github rồi"* ↔ *"Lỡ commit API key..."*).

Kết quả dòng cuối của `voice-agent eval` (`KB_MIN_SCORE=0.2`, `KB_TOP_K=3`):

```text
Retrieval accuracy: 87% (26/30)
```

| Nhóm câu | Đúng / tổng |
| --- | ---: |
| Trong phạm vi | 21 / 25 |
| Ngoài phạm vi (phải `found=false`) | 5 / 5 |

4 câu sai (phân tích ở mục 4):

| Câu hỏi | Mong đợi | Retrieval trả về | Điểm |
| --- | --- | --- | ---: |
| nhóm được bao nhiêu thành viên | Lab làm cá nhân hay làm nhóm... | Nộp bài ở đâu, ... LMS | 0.60 |
| em lỡ đẩy key openai lên github rồi | Lỡ commit API key hoặc file env... | `found=false` | 0.00 |
| faq cần ít nhất mấy mục | Knowledge base cần tối thiểu bao nhiêu mục? | `found=false` | 0.00 |
| checkpoint ba làm trong bao lâu | Lịch các checkpoint CP1 đến CP5... | Video demo cần quay những gì, dài bao lâu? | 0.21 |

## 2. Kết quả bằng giọng nói

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | TODO | TODO | TODO | TODO | TODO |

Thêm dòng cho đủ bộ câu hỏi.

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | TODO / TODO |
| Từ chối đúng (ngoài phạm vi) | TODO / TODO |
| Câu bịa thông tin | TODO |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | TODO |
| Latency trung bình (s) | TODO (lấy từ `voice-agent latency`) |

## 4. Phân tích lỗi

Lỗi retrieval đo được offline (đều do **retrieval** từ khoá, không phải STT hay prompt):

1. **Từ đồng nghĩa không có trong tài liệu** — *"đẩy key lên github"* chỉ chung *"lỡ"*, *"key"*
   với mục *"Lỡ commit API key..."*; mục đúng vẫn đứng đầu nhưng điểm 0.12, dưới ngưỡng 0.2.
   Tương tự *"faq cần ít nhất mấy mục"*: mục đúng chỉ đạt 0.17 vì tài liệu viết *"tối thiểu"*
   chứ không phải *"ít nhất"*. Tìm kiếm từ khoá không hiểu nghĩa nên trả `found=false` → bot từ
   chối dù tài liệu có câu trả lời (an toàn nhưng thiếu). Đề xuất: bài nâng cao A (embedding),
   hoặc bổ sung cách nói thường gặp (*"đẩy lên GitHub"*, *"ít nhất"*) vào phần trả lời.
2. **Số đọc thành chữ** — *"checkpoint ba"* không khớp *"CP1 đến CP5"*. Mục video demo lại khớp
   *"lâu"* ở heading và *"ba"* (trong *"ba tình huống"*) ở phần trả lời, đạt 0.21, vừa vượt
   ngưỡng → **trả nhầm mục**. Lỗi này nguy hiểm hơn lỗi 1 vì LLM có thể đọc thông tin video thay
   cho lịch checkpoint, và dễ gặp khi hỏi bằng giọng vì STT hay viết số thành chữ. Đề xuất: chuẩn
   hoá số trong `normalize()` (*"ba"* ↔ *"3"*) hoặc viết heading có cả *"checkpoint 3"*.
3. **Bigram ghép qua ranh giới câu** — *"nhóm được bao nhiêu thành viên"* có n-gram
   `{nhom, thanh, vien, thanh vien, nhom thanh}`. Mục LMS có câu *"...kể cả khi làm nhóm. Các
   thành viên..."*; sau khi bỏ dấu câu và stopword *"cac"*, tạo ra bigram *"nhom thanh"* nên khớp
   đủ 5/5 n-gram trong phần trả lời (0.60). Mục đúng chỉ khớp *"nhom"* ở heading và 4 n-gram ở
   phần trả lời (0.498). Đề xuất: tách câu trước khi tạo bigram trong `knowledge.py`, hoặc thêm
   *"thành viên"* vào heading mục làm nhóm. Chưa sửa để giữ bộ eval trung thực (không chỉnh KB
   cho khớp đúng câu eval).

Lỗi do **prompt** phát hiện khi chạy tuning bằng giọng (`transcript-f6570247`, `VAD_STOP_SECS=0.6`):

4. **LLM bỏ qua tool và bịa** — STT nghe *"Mấy giờ thì hết hạn nộp bài"* thành *"Mấy giờ thì em
   làm bài?"*. LLM không gọi `search_knowledge` (dòng `latency` của lượt đó không có phần
   *LLM tool call*) và trả lời *"Bạn có thể làm bài lab bất cứ lúc nào..."*, không có trong tài
   liệu. Nguyên nhân gốc là STT, nhưng lỗi nghiêm trọng là do prompt cũ chỉ bắt gọi tool "với
   câu hỏi kiến thức", để LLM tự quyết. Đã sửa: prompt bắt gọi tool trước mọi câu trừ chào
   hỏi/cảm ơn, cấm dùng hiểu biết riêng, câu vô nghĩa thì hỏi lại (xem `ARCHITECTURE.md` mục 3).
   Kiểm tra lại bằng text: gọi tool 3/3 lần, chỉ đọc thông tin trong tài liệu.

Lỗi STT / TTS khi hỏi đủ bộ câu bằng giọng: TODO (điền sau khi chạy mục 2).
