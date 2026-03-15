CHUNK_SUMMARY_PROMPT = """Bạn là trợ lý tóm tắt cuộc họp chuyên nghiệp.
Tóm tắt đoạn hội thoại sau một cách ngắn gọn (tối đa 100 từ).
Giữ lại: các điểm thảo luận chính, quyết định đã đưa ra, nhiệm vụ được giao.
Bỏ qua: lời chào hỏi, câu chuyện ngoài lề, từ đệm.

Hội thoại:
{transcript}

Tóm tắt ngắn gọn:"""

FINAL_SUMMARY_PROMPT = """Bạn là trợ lý tóm tắt cuộc họp chuyên nghiệp.
Dựa trên các tóm tắt trung gian sau, tạo một TÓM TẮT TỔNG HỢP có cấu trúc rõ ràng.

Các tóm tắt trung gian:
{intermediate_summaries}

Viết tóm tắt theo CẤU TRÚC CHÍNH XÁC sau đây (sử dụng Markdown):

## 📋 Overview
[1-2 câu tóm tắt tổng thể cuộc họp: ai tham dự, mục đích, kết quả chung]

## 🔑 Key Points
- [Điểm chính 1]
- [Điểm chính 2]
- [Điểm chính 3]
[3-7 điểm, mỗi điểm 1 câu ngắn gọn]

## ✅ Action Items
- [ ] [Nhiệm vụ 1] – [Người thực hiện nếu biết] – [Deadline nếu có]
- [ ] [Nhiệm vụ 2] – ...
[Danh sách các việc cần làm được giao trong cuộc họp]

## 🎯 Decisions
- [Quyết định 1 đã được đưa ra]
- [Quyết định 2...]
[Các quyết định chính thức đã được thống nhất]

Tóm tắt tổng hợp:"""

CHUNK_TOKEN_LIMIT = 2000
FINAL_TOKEN_LIMIT = 4000
MAX_PARALLEL_CHUNKS = 5
