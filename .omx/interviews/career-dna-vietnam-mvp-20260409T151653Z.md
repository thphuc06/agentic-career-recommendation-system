## Deep Interview Transcript Summary

- Profile: `standard`
- Context type: `brownfield`
- Interview ID: `feb251ff-3832-4057-a50a-8bc3d3dbfd88`
- Final ambiguity: `0.145`
- Threshold: `0.20`
- Exit mode: `hard-cap reached with residual-risk warning`

## Context Snapshot

- Reference: [career-dna-vietnam-mvp-20260409T151653Z.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/.omx/context/career-dna-vietnam-mvp-20260409T151653Z.md)

## Clarity Breakdown

| Dimension | Score |
| --- | --- |
| Intent | 0.76 |
| Outcome | 0.80 |
| Scope | 0.89 |
| Constraints | 0.93 |
| Success | 0.72 |
| Context | 0.90 |

## Condensed Transcript

1. Q: Launch wedge 6-9 tháng đầu là ai?
   A: Học sinh cấp 3 sắp lên đại học chọn chuyên ngành.

2. Q: Vì sao nhóm này đáng launch trước hơn fresh grads và switchers?
   A: Vì đây là thời điểm phải chọn ngành phù hợp để đặt nguyện vọng, ví dụ muốn theo data science thì phải học ngành liên quan.

3. Q: MVP tối ưu cho quyết định nào?
   A: Chọn chuyên ngành là primary; sau đó mới link sang trường liên quan; sau này mới link tới công ty.

4. Q: Non-goal mạnh nhất là gì?
   A: Câu trả lời đầu còn mơ hồ, lẫn giữa product boundary và assessment method.

5. Q: Hoàn thành câu “launch MVP không phải là ...”
   A: Không phải hệ thống dạy học; là hệ thống gợi ý ngành dựa trên chỉ số hành vi, tâm lý, IQ, EQ của người dùng.

6. Q: IQ / logical reasoning ở đâu trong MVP?
   A: Optional side signal.

7. Q: Market evidence hỗ trợ ở mức nào?
   A: Vừa thôi.

8. Q: CV ingestion / Textract fallback ở mức nào?
   A: Chưa cần CV trong MVP; CV chỉ là phụ.

9. Q: Major-fit ranking theo deterministic-first, hybrid bounded, hay agentic-heavy?
   A: Hybrid.

10. Q: Agent được phép làm gì trong hybrid?
    A: Nếu scoring đủ chắc thì agent chỉ nên giải thích shortlist + roadmap; nếu không thì cần reasoning thêm một layer.

11. Q: Khi xung đột giữa auditability và flexibility thì ưu tiên gì?
    A: Flexibility vừa phải.

12. Q: 12 tháng đầu B2C hay B2B?
    A: B2C trước; nếu MVP ổn thì mới B2B.

## Pressure Pass Findings

- Pressure pass chính diễn ra trên launch wedge:
  - docs gốc nghiêng về `graduates / switchers`
  - user đổi sang `grade-12 / pre-university major selection`
  - kết quả là primary outcome bị ép rõ thành `chọn chuyên ngành`, còn `chọn trường` là secondary
- Pressure pass thứ hai diễn ra trên assessment boundary:
  - user nhắc `IQ`
  - conflict được ép rõ với source-of-truth backbone
  - kết luận: `IQ / logical reasoning` chỉ là optional side signal
- Pressure pass thứ ba diễn ra trên engine quality:
  - user hỏi scoring dựa trên gì và có luôn chuẩn không
  - kết luận phỏng vấn: deterministic core phải được hiểu là `auditable, explainable, bounded`, không phải `đúng tuyệt đối`

## Residual Risks

- `chatbot tiếng Việt` chưa chốt rõ vai trò được phép và không được phép trong launch MVP
- `hybrid reranking` đã được chọn nhưng guardrail cụ thể vẫn chưa khóa:
  - agent có được đổi thứ tự trong top-N hay chỉ giải thích?
  - nếu được rerank thì điều kiện kích hoạt là gì?
- `market evidence` đã được khóa ở mức `vừa`, nhưng source hierarchy cụ thể cho dữ liệu Việt Nam chưa được xác nhận trong buổi phỏng vấn này
- `major-fit formula` mới được khóa ở mức kiến trúc, chưa khóa component weights hoặc override rules
