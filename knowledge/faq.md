# Trợ lý Lab Day 26 — FAQ quy định, nộp bài và chấm điểm

Nguồn: tài liệu chính thức của lab K5 Track 3 Day 26 trong repo này (README.md, RULES.md,
SUBMISSION.md, RUBRIC.md, CHECKPOINTS.md, docs/02-tuning.md, docs/advanced/README.md).
Người dùng mục tiêu: học viên đang làm lab Day 26 Voice Agent.

## Deadline hạn chót nộp bài lab Day 26 là khi nào?
Hạn nộp là 23 giờ 59 ngày làm lab, theo giờ Việt Nam GMT cộng 7. Coach có thể gia hạn tối đa 48 giờ. Bài nộp sau deadline, kể cả sau khi đã gia hạn, được xử lý theo quy định của coach và chương trình.

## Lab làm cá nhân hay làm nhóm, nhóm tối đa mấy người?
Lab có thể làm cá nhân hoặc theo nhóm 2 đến 3 người. Bài nhóm chỉ dùng một repo của trưởng nhóm và phải điền đủ file TEAM.md, mỗi thành viên ghi rõ phần việc của mình.

## Nộp bài ở đâu, mỗi người có phải tự nộp lên LMS không?
Mỗi cá nhân tự nộp link repo lên LMS, kể cả khi làm nhóm. Các thành viên cùng nhóm nộp cùng một link. Ai không nộp trên LMS thì được tính là chưa nộp bài. Repo nộp cần có CI màu xanh.

## Đặt tên repo theo mẫu nào?
Bài cá nhân đặt tên K5, gạch ngang, L3A hoặc L3B, gạch ngang, Track3, gạch ngang, Day26, gạch ngang, họ tên, gạch ngang, mã số sinh viên, gạch ngang, VoiceAgent. Bài nhóm thay họ tên và mã số sinh viên bằng tên nhóm. Viết không dấu, không khoảng trắng. Đặt sai tên repo bị trừ 5 điểm.

## Video demo cần quay những gì, dài bao lâu?
Video quay màn hình có tiếng, dài 1 đến 2 phút, có đủ ba tình huống: một câu hỏi được trả lời đúng theo tài liệu, một câu ngoài phạm vi bị từ chối, và một lần người dùng ngắt lời bot.

## Tải video demo lên đâu và chia sẻ link thế nào?
Tải video lên Google Drive, đặt quyền bất kỳ ai có đường liên kết đều xem được, rồi dán link dạng drive.google.com/file/d vào file report/README.md. Không commit file video hoặc ghi âm vào repo. Không có link video hoặc link không mở được thì mục demo end-to-end bị 0 điểm.

## Thang điểm chấm phần bắt buộc chia như thế nào?
Phần bắt buộc 100 điểm gồm: demo chạy end-to-end đủ ba tình huống 25 điểm, grounding trả lời đúng tài liệu và từ chối ngoài phạm vi 25 điểm, tuning có số liệu 20 điểm, tài liệu ARCHITECTURE và EVALUATION đầy đủ 15 điểm, chất lượng repo gồm test, CI xanh, không lộ secret 15 điểm.

## Điểm bonus cộng thêm được tính thế nào?
Bonus tối đa 10 điểm, nhưng tổng điểm sau khi cộng bonus không quá 100. Để có bonus phải làm ít nhất một bài nâng cao, có code, test mới và số liệu trước sau. Làm nhiều bài thì bonus vẫn tối đa 10 điểm.

## Có những bài nâng cao nào để chọn?
Có năm bài nâng cao: A là retrieval bằng embedding, B là thêm tool thứ hai, C là đo latency tự động, D là xử lý im lặng và kết thúc hội thoại, E là speech-to-speech. Mỗi bài cần code, test mới, cập nhật ARCHITECTURE và số liệu trước sau trong EVALUATION.

## Lỡ commit API key hoặc file env thì bị xử lý thế nào?
Commit API key hoặc file env thì mục chất lượng repo bị 0 điểm. Phải thu hồi key đó ngay ở trang của nhà cung cấp, chỉ xoá commit thôi là chưa đủ. API key chỉ được để trong file env và không bao giờ commit.

## Có được dùng AI như ChatGPT, Copilot, Claude để làm bài không?
Được dùng công cụ AI để viết code và tài liệu, nhưng phải khai báo công cụ nào dùng cho phần nào trong mục khai báo sử dụng AI của report/README.md, và phải giải thích được mọi phần mình nộp. Số liệu latency, transcript và kết quả đánh giá phải đo thật, không được để AI tạo ra.

## Số liệu hoặc transcript bịa đặt bị phạt ra sao?
Số liệu hoặc transcript bịa đặt bị 0 điểm ở tất cả các mục dùng số liệu đó.

## Knowledge base cần tối thiểu bao nhiêu mục?
Knowledge base trong file knowledge/faq.md cần tối thiểu 15 mục, lấy từ tài liệu thật của một domain như quy chế học vụ, FAQ sản phẩm hay hướng dẫn thủ tục. Mỗi mục bắt đầu bằng một heading hai dấu thăng là câu hỏi, bên dưới là câu trả lời.

## Bộ câu hỏi đánh giá eval cần bao nhiêu câu?
File eval/questions.json cần tối thiểu 15 câu, trong đó ít nhất 3 câu ngoài phạm vi có expect bằng null. Câu hỏi nên diễn đạt khác heading như dùng từ đồng nghĩa, không dấu hoặc văn nói. Lệnh voice-agent eval phải đạt retrieval accuracy từ 80 phần trăm trở lên.

## Thí nghiệm tuning yêu cầu làm gì?
Thử ít nhất 3 cấu hình như VAD, model, giọng đọc hay max tokens, mỗi lần chỉ đổi một tham số, mỗi cấu hình hỏi cùng ít nhất 5 câu. Đo latency từ lúc ngừng nói đến lúc nghe tiếng đầu tiên của bot, ghi bảng và kết luận vào ARCHITECTURE mục 4. Mọi số phải đo từ lần chạy thật.

## Lệnh submission-check kiểm tra những gì?
Lệnh voice-agent submission-check kiểm tra ARCHITECTURE và EVALUATION không còn chữ TODO, knowledge base có ít nhất 15 mục, eval có ít nhất 15 câu và 3 câu ngoài phạm vi, retrieval accuracy từ 80 phần trăm, report/README.md có link video Google Drive, và file env không bị commit.

## Lịch các checkpoint CP1 đến CP5 và thời gian mỗi phần?
Lab dài 4 giờ. CP1 cài đặt và chạy baseline 30 phút. CP2 chọn domain, viết knowledge base 60 phút. CP3 viết bộ đánh giá 40 phút. CP4 tuning 60 phút. CP5 đánh giá bằng giọng nói và nộp bài 50 phút. Bài nâng cao làm sau CP5.

## Cài đặt môi trường cần chuẩn bị gì?
Cần Python từ 3.11 đến 3.14, trình duyệt Chrome hoặc Edge có micro, và một OpenAI API key. Tạo môi trường ảo, cài bằng lệnh pip install chế độ editable kèm nhóm dev, rồi copy file env example thành file env và điền key thật. Kiểm tra bằng pytest và lệnh voice-agent check online.

## Chạy bot và mở giao diện voice agent ở đâu?
Chạy lệnh voice-agent run, rồi mở trình duyệt tại localhost cổng 7860 đường dẫn client, bấm Connect và cho phép micro. Phải dùng localhost chứ không dùng địa chỉ IP vì WebRTC cần secure context. Transcript mỗi phiên được ghi trong thư mục logs.

## Bot hay cắt lời khi tôi đang ngập ngừng thì chỉnh gì?
Tăng VAD_STOP_SECS dần từ mặc định 0.2 giây, thử khoảng 0.6 đến 1.0 giây. Giá trị lớn hơn thì bot chờ lâu hơn trước khi trả lời nhưng ít cắt lời hơn.

## Bot tự ngắt lời vì nghe tiếng loa của chính nó thì làm sao?
Dùng tai nghe để micro không thu lại tiếng loa, hoặc đặt ALLOW_INTERRUPTIONS bằng false để bỏ qua micro trong lúc bot đang nói. Tăng VAD_CONFIDENCE lên khoảng 0.8 cũng giúp bớt bị tiếng ồn kích hoạt.

## Bot báo chưa có thông tin dù câu hỏi có trong tài liệu thì sửa thế nào?
Chạy voice-agent ask kèm câu hỏi để xem điểm của từng mục. Sau đó hạ KB_MIN_SCORE hoặc thêm từ khoá người dùng hay nói vào heading của mục đó, vì retrieval so khớp heading nặng hơn phần trả lời.

## Gặp lỗi 401 hoặc 429 khi gọi API là do đâu?
Lỗi 401 nghĩa là API key sai hoặc bị từ chối, lỗi 429 nghĩa là hết quota hoặc bị giới hạn. Sửa key trong file env, không để giá trị sk replace me, kiểm tra key còn credit, rồi chạy voice-agent check online để xác nhận.

## Được trao đổi hay chép bài của nhóm khác không?
Được trao đổi ý tưởng và cách gỡ lỗi giữa các bạn và các nhóm. Không được chép knowledge base, bộ câu hỏi eval, số liệu, tài liệu hoặc video của người khác. Bài mẫu trong docs/examples chỉ để tham khảo, không được nộp lại.

## Những file nào tuyệt đối không được commit vào repo?
Không commit file env, API key, file ghi âm và video. Transcript chỉ đưa trích đoạn vào docs/EVALUATION.md và phải xoá thông tin cá nhân trước khi đưa vào.
