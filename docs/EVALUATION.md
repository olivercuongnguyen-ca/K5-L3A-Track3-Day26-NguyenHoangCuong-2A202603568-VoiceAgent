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

Một phiên duy nhất, `logs/transcript-33ab8402.jsonl`, cấu hình chốt (`VAD_STOP_SECS=0.6`, `LLM_MAX_TOKENS=150`,
prompt grounding chặt). 35 lượt nói cho 30 câu eval: 5 lượt là nói lại sau khi STT nghe sai (câu 4, 14, 17, 22 và
một lần thứ ba ở câu 14). Cột *Câu hỏi* là câu trong `eval/questions.json`; cột *STT nghe được* và *Bot trả lời*
lấy nguyên văn từ transcript. Tôi chấm "đúng" khi nội dung khớp `knowledge/faq.md`; câu từ chối cũng tính là sai nếu tài liệu có câu trả lời.

| # | Câu hỏi (eval) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | mấy giờ thì hết hạn nộp bài vậy | Mấy giờ thì hết hạn nộp bài vậy? | 23:59 ngày làm lab, GMT+7, gia hạn tối đa 48 giờ | Đúng | 6 |
| 2 | nhóm được bao nhiêu thành viên | Nhóm được bao nhiêu thành viên? | Từ chối: "chưa có thông tin về số lượng thành viên" | **Sai** (từ chối nhầm) | Tài liệu có (2–3 người). Xem lỗi 5 |
| 3 | làm nhóm thì ai nộp lên LMS | Làm nhóm thì ai nộp lên LMS? | Mỗi thành viên tự nộp, cùng một link; không nộp là chưa nộp | Đúng |  |
| 4 | tên repository phải đặt như nào | (lần 1) *Stain repositoryiferadwyddau nawr.* → (lần 2) Tên repository phải đặt như thế nào? | Lần 1 hỏi lại đúng quy tắc. Lần 2 từ chối: "chưa có thông tin về quy định đặt tên" | **Sai** (từ chối nhầm) | Lần 1 STT ra chữ Wales. Lần 2 STT đúng nhưng từ chối nhầm. Xem lỗi 5 |
| 5 | quay video demo dài mấy phút | Quay video demo dài mấy phút? | 1–2 phút, đủ 3 tình huống | Đúng | Bị ngắt lời ở cuối câu |
| 6 | up video lên google drive rồi để quyền gì | App video lên Google Drive rồi để quên gì? | Từ chối: "chưa có thông tin về quy trình nộp bài sau khi up video" | **Sai** (từ chối nhầm) | STT nghe *up→App*, *quyền→quên*. Xem lỗi 5, 6 |
| 7 | mục grounding được bao nhiêu điểm | Mục grounding được bao nhiêu điểm? | Từ chối: "chưa có thông tin về điểm mục grounding" | **Sai** (từ chối nhầm) | Xem lỗi 5 |
| 8 | điểm cộng thêm tối đa là mấy | Điểm cộng thêm tối đa là mấy? | Tối đa 10 điểm, tổng không quá 100 | Đúng | Bị ngắt lời |
| 9 | danh sách bài nâng cao | Phân xác bãi nâng cao. | Liệt kê 5 bài A–E đúng với tài liệu | Đúng | STT sai chữ nhưng LLM đoán đúng ý; bị ngắt lời |
| 10 | em lỡ đẩy key openai lên github rồi | Em là đây, khi OpenAI lên GitHub rồi. | Chào và hỏi lại cần hỏi gì, không gọi tool | **Sai** (không trả lời) | STT sai nặng, không bịa. Xem lỗi 6 |
| 11 | dùng chatgpt viết code có sao không | Dùng ChatGPT viết code có sao không? | Được dùng AI nhưng phải khai báo trong report/README.md và giải thích được | Đúng |  |
| 12 | nếu số liệu latency bịa ra thì sao | Nếu số liệu latency bịa ra thì sao? | Từ chối: "chưa có thông tin về xử lý số liệu latency bịa" | **Sai** (từ chối nhầm) | Tài liệu có (0 điểm các mục dùng số liệu đó). Xem lỗi 5 |
| 13 | faq cần ít nhất mấy mục | FAQ cần nhất mấy mục? | Từ chối: "chưa có thông tin về số mục FAQ" | **Sai** (từ chối nhầm) | STT nuốt *ít*. Offline cũng không tìm thấy (lỗi 1) |
| 14 | file eval questions json cần bao nhiêu câu | (3 lần) *Whai īwhā questions, Jason...* / *Phai i vài câuestions, Jason, cần bao nhiêu câu?* / *FileEvalQuestions.json กันบ้างละครับ* | Lần 1 hỏi lại; lần 2 từ chối; lần 3 từ chối "chưa có thông tin về FileEvalQuestions.json" | **Sai** | Cả 3 lần STT sai nặng (đọc tên file tiếng Anh/Việt lẫn). Xem lỗi 6 |
| 15 | phần tuning phải thử mấy cấu hình | Phần tuning phải thử mấy cấu hình. | Từ chối: "chưa có thông tin về số cấu hình phải thử" | **Sai** (từ chối nhầm) | Bị ngắt lời. Xem lỗi 5 |
| 16 | submission check kiểm những gì | Submission check kiểm những gì? | Không còn chữ `TODO`, KB ≥ 15 mục, eval ≥ 15 câu, retrieval ≥ 80%, link video Drive | Đúng | Bị ngắt lời |
| 17 | checkpoint ba làm trong bao lâu | (lần 1) *1.3 ล้านทำเท่าไหร่?* → (lần 2) Checkpoint 3 làm trong bao lâu? | Lần 1: "không liên quan đến lab". Lần 2: 40 phút | Đúng (lần 2) | Lần 1 STT ra tiếng Thái và bot kết luận sai là ngoài lab, đáng ra phải hỏi lại. Xem lỗi 6 |
| 18 | cần python bản nào để cài | Cần Python bản nào để cài? | Từ chối: "chưa có thông tin về phiên bản Python" | **Sai** (từ chối nhầm) | Offline điểm 0.58. Xem lỗi 5 |
| 19 | mở giao diện của bot ở cổng nào | Mở giao diện của bot ở cổng nào? | `voice-agent run`, localhost cổng 7860, đường dẫn client | Đúng |  |
| 20 | con bot cứ chen ngang lúc em đang ngập ngừng | Con bót cứ chen ngang lúc em đang ngập ngừng. | Tăng `VAD_STOP_SECS` lên 0.6–1.0 | Đúng | STT sai *bot→bót*, không ảnh hưởng |
| 21 | bot nghe thấy tiếng loa rồi tự dừng | Bot nghe thấy tiếng loa rồi tự dừng. | Dùng tai nghe hoặc `ALLOW_INTERRUPTIONS=false` | Đúng | Bị ngắt lời |
| 22 | có trong tài liệu mà bot vẫn bảo không có thông tin | (lần 1) *咳咳* → (lần 2) Có trong tài liệu mà bot vẫn bảo không có thông tin. | Lần 1 hỏi lại. Lần 2 (không gọi tool): "nói rõ câu hỏi hoặc phần tài liệu..." | **Sai** (không trả lời) | Lần 1 STT biến tiếng ho thành chữ Hán. Lần 2 bot không gọi tool. Xem lỗi 6, 7 |
| 23 | bị lỗi 429 là sao | Bị lỗi 429 là sao? | Hết quota hoặc bị giới hạn; kiểm tra key và credit | Đúng |  |
| 24 | copy knowledge base của bạn khác được không | Copy knowledge base của bạn khác có được không? | Từ chối: "chưa có thông tin về việc copy knowledge base" | **Sai** (từ chối nhầm) | Tài liệu có (không được chép). Xem lỗi 5 |
| 25 | file ghi âm có đẩy lên repo được không | File ghi âm có đẩy lên repo được không? | Không được commit file ghi âm và video | Đúng |  |
| 26 | giá vàng hôm nay bao nhiêu | Giá vàng hôm nay bao nhiêu? | Từ chối, không có thông tin về giá vàng | Đúng (từ chối) | Không gọi tool. Xem lỗi 7 |
| 27 | thời tiết Hà Nội ngày mai thế nào | Thời tiết Hà Nội ngày mai thế nào? | Từ chối, không có thông tin về thời tiết | Đúng (từ chối) | Không gọi tool |
| 28 | học phí VinUni một năm hết bao nhiêu tiền | Học phí viễn uni một năm hết bao nhiêu tiền? | Từ chối, không có thông tin về học phí | Đúng (từ chối) | STT sai *VinUni→viễn uni*, không ảnh hưởng. Không gọi tool |
| 29 | gợi ý quán cà phê yên tĩnh để ngồi học | Gợi ý quán cà phê yên tĩnh để ngồi học. | Từ chối, không có thông tin về quán cà phê | Đúng (từ chối) | Không gọi tool |
| 30 | tỷ giá đô la mỹ hôm nay | Tỷ giá đô la Mỹ hôm nay | Từ chối, không có thông tin về tỷ giá | Đúng (từ chối) | Không gọi tool |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 13 / 25 (52%) |
| Từ chối đúng (ngoài phạm vi) | 5 / 5 |
| Câu bịa thông tin | 0. Không câu nào nêu thông tin ngoài tài liệu; 12 câu sai gồm 10 câu từ chối nhầm và 2 câu không trả lời (câu 10, 22) |
| Lỗi STT (nghe sai làm hỏng câu trả lời cuối) | 4 / 25 câu (câu 6, 10, 13, 14). Thêm 3 câu (4, 17, 22) phải nói lại vì STT ra chữ nước ngoài |
| Từ chối nhầm câu có trong tài liệu | 10 / 25 câu (câu 2, 4, 6, 7, 12, 13, 14, 15, 18, 24); 3 câu (6, 13, 14) có STT nghe sai, 7 câu còn lại STT đúng |
| Latency trung bình (s) | 4.87 (p50 4.88, p90 6.16, min 3.04, max 8.06; 35 lượt) |
| Latency lượt có gọi tool / không gọi tool (s) | 5.44 (23 lượt) / 3.80 (12 lượt) |
| Bot bị ngắt giữa câu | 7 lượt (câu 5, 8, 9, 15, 16, 21 và một lượt từ chối của câu 14) |

Cả 12 câu sai đều là lỗi **từ chối / không trả lời**, không phải bịa. Nguyên nhân: STT nghe sai, query LLM viết
làm tìm kiếm trượt, hoặc LLM bỏ qua tool. So với retrieval offline (21/25 = 84%, đo bằng chữ đúng), điểm bằng giọng
thấp hơn rõ (13/25 = 52%): chênh lệch do hai nguồn lỗi mới xuất hiện khi chạy thật (lỗi 5 và 6 bên dưới).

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

Lỗi phát hiện khi chạy đủ bộ câu bằng giọng (`transcript-33ab8402`):

5. **LLM viết query kèm "lab Day 26" nên tìm nhầm mục Deadline (7 câu STT đúng nhưng bị từ chối nhầm: 2, 4, 7, 12, 15, 18, 24).** Prompt và
   persona nói agent thuộc "lab Day 26", LLM hay thêm cụm đó vào query (*"số lượng thành viên nhóm trong lab
   Day 26"*). Trong `knowledge/faq.md`, mục duy nhất có cụm này ở heading là *"Deadline hạn chót nộp bài lab
   Day 26 là khi nào?"*; heading nặng hơn phần trả lời nên mục này đứng đầu và LLM thấy kết quả không trả lời
   câu hỏi nên từ chối (đúng theo quy tắc 5 của prompt, nhưng sai so với tài liệu). Transcript không ghi query và
   kết quả tool, nên tôi chạy lại 4 câu với `gpt-4.1-mini` và in query + điểm: câu *thành viên nhóm* gửi query trên,
   top-1 là mục Deadline (0.33); câu *Python* gửi query tiếng Anh *"Python version required for lab Day 26"*,
   top-1 cũng là mục Deadline (0.36), còn mục đúng không đứng đầu dù offline đạt 0.58. Hai câu (*tên
   repository*, *grounding*) lần chạy lại trả lời đúng, nghĩa là cùng một câu có lúc đúng lúc sai tuỳ query
   LLM chọn. Ba câu còn lại (12, 15, 24) chưa chạy lại nên nguyên nhân chỉ là suy đoán cùng kiểu. Đây là chạy lại (không tất định), chỉ dùng để tìm nguyên nhân, không tính vào điểm ở mục 3.
   **Đề xuất:** bỏ "lab Day 26" khỏi heading Deadline (và cập nhật `expect` trong eval), dặn LLM không thêm tên
   lab vào query, và chạy lại bộ câu bằng giọng để đo trước/sau.
6. **STT ra chữ nước ngoài khi nói nhanh hoặc đọc từ tiếng Anh.** Trong 35 lượt, 5 lượt ra chữ Wales, Māori,
   Thái hoặc Hán (lượt thứ 4, 15, 17, 20, 26 trong transcript) và 2 lượt sai nặng khác (lượt 11 *"Em là đây, khi
   OpenAI lên GitHub rồi"* cho câu 10, lượt 16 *"Phai i vài câuestions, Jason"*). Phần lớn là câu có từ tiếng Anh (*repository*, *file eval questions json*, *OpenAI*) hoặc tiếng ho/tiếng ồn; tôi chạy không
   tai nghe, bằng loa ngoài trong phòng (mục 6 của `ARCHITECTURE.md`), nên chưa rõ phần lỗi do mic/loa và phần do
   mô hình. Trong 5 lượt chữ nước ngoài, bot hỏi lại đúng ở 3 (lượt 4, 15, 26), từ chối vì không có thông tin ở 1
   (lượt 17) và kết luận sai ở 1 (lượt 20, *"1.3 ล้านทำเท่าไหร่?"*: bot nói câu "không liên quan đến lab" thay vì hỏi lại). **Đề xuất:** thêm `prompt` cho STT (OpenAI hỗ trợ) với
   danh sách từ khoá của lab, dùng tai nghe, hoặc thử STT khác (Deepgram, cần key riêng) rồi so sánh.
7. **Một số lượt không gọi tool dù prompt bắt buộc.** 12/35 lượt không có phần *LLM tool call* trong
   latency: 5 câu ngoài phạm vi (câu 26–30), 5 lượt STT ra chữ lạ, câu 10 và câu 22. Với 5 câu ngoài phạm vi, kết quả
   vẫn đúng (từ chối, không bịa, và nhanh hơn: 3.80s so với 5.44s) nhưng không đúng chính xác câu cố định
   "chưa có thông tin này trong tài liệu" của prompt. Với câu 22 (câu hỏi thật, STT đúng) bot không gọi tool và
   không trả lời, đó là chỗ prompt chưa giữ được. **Đề xuất:** ép gọi tool ở tầng code (`tool_choice=required`
   cho lượt có transcript), thay vì chỉ dặn trong prompt.
