from __future__ import annotations

from dataclasses import dataclass

from .bedrock import BedrockExplanationClient
from .schemas import MarketEvidenceSnapshot, OccupationFitCandidateList, QAVerdict, RecommendationDraft


@dataclass
class MarketAgent:
    def summarize(self, market_snapshot: MarketEvidenceSnapshot, occupation_list: OccupationFitCandidateList) -> list[str]:
        top = occupation_list.candidates[:3]
        findings = []
        for candidate in top:
            evidence = next((entry for entry in market_snapshot.entries if entry.onet_soc_code == candidate.onet_soc_code), None)
            if evidence:
                findings.append(
                    f"{candidate.title}: demand={evidence.demand_signal}, freshness={evidence.freshness_score}, geography={evidence.geography}"
                )
        return findings


@dataclass
class RoadmapAgent:
    def build(self, occupation_list: OccupationFitCandidateList) -> list[str]:
        top = occupation_list.candidates[:3]
        roadmap = []
        for idx, candidate in enumerate(top, start=1):
            roadmap.append(
                f"Month {idx}: explore the occupation '{candidate.title}' through shadowing, project practice, and skill-gap review."
            )
        roadmap.append("Month 4: compare the top occupations with family constraints, school options, and admission strategy.")
        return roadmap


@dataclass
class ResponseQASafetyAgent:
    blocked_tokens: tuple[str, ...] = (
        "chắc chắn",
        "đảm bảo",
        "tốt nhất tuyệt đối",
    )

    def validate_narrative(self, narrative: str) -> list[str]:
        lower = narrative.lower()
        issues = []
        if not any(token in lower for token in ("nghề nghiệp", "occupation", "vai trò")):
            issues.append("occupation-first framing missing")
        if any(token in lower for token in ("nhóm ngành", "major", "major cluster")):
            issues.append("major-first residue detected")
        for token in self.blocked_tokens:
            if token in lower:
                issues.append(f"blocked narrative token detected: {token}")
        return issues

    def validate(self, draft: RecommendationDraft) -> QAVerdict:
        issues = []
        if not draft.occupation_fit_candidate_list.candidates:
            issues.append("missing occupation candidates")
        issues.extend(self.validate_narrative(draft.narrative))
        if not draft.market_evidence_snapshot.entries:
            issues.append("missing market evidence")
        return QAVerdict(passed=not issues, issues=issues)


@dataclass
class ExplanationAgent:
    bedrock: BedrockExplanationClient

    @staticmethod
    def _template_narrative(draft: RecommendationDraft, market_findings: list[str]) -> str:
        top = draft.occupation_fit_candidate_list.candidates[:3]
        return (
            f"Các nghề nghiệp nổi bật hiện tại là {top[0].title}, sau đó là "
            f"{', '.join(candidate.title for candidate in top[1:])}. "
            f"Đây là gợi ý occupation-first dựa trên hồ sơ đã chấm, không phải lời khẳng định cuối cùng về đầu ra tương lai. "
            f"Tín hiệu nổi bật gồm {', '.join(draft.deterministic_snapshot.top_signals)}. "
            f"Bằng chứng thị trường hiện có: {'; '.join(market_findings) if market_findings else 'đang dùng fixture evidence'}."
        )

    @staticmethod
    def _is_contract_safe(text: str) -> bool:
        lower = text.lower()
        blocked = ("chắc chắn", "đảm bảo")
        required = ("nghề nghiệp", "occupation", "vai trò")
        return any(token in lower for token in required) and not any(token in lower for token in blocked)

    def explain(self, draft: RecommendationDraft, market_findings: list[str]) -> str:
        baseline = self._template_narrative(draft, market_findings)
        prompt = (
            "You are generating a concise, parent-safe, occupation-first recommendation in Vietnamese. "
            "Do not claim certainty. Keep recommendations tied to ranked occupations and deterministic scores. "
            "Do not map occupations back to majors.\n"
            f"Context: {baseline}"
        )
        generated = self.bedrock.generate(prompt)
        if generated and self._is_contract_safe(generated):
            return generated
        return baseline


@dataclass
class SupervisorRouter:
    explanation_agent: ExplanationAgent
    market_agent: MarketAgent
    roadmap_agent: RoadmapAgent
    qa_agent: ResponseQASafetyAgent

    def finalize(self, draft: RecommendationDraft) -> tuple[RecommendationDraft, QAVerdict]:
        market_findings = self.market_agent.summarize(draft.market_evidence_snapshot, draft.occupation_fit_candidate_list)
        draft.narrative = self.explanation_agent.explain(draft, market_findings)
        draft.roadmap = self.roadmap_agent.build(draft.occupation_fit_candidate_list)
        verdict = self.qa_agent.validate(draft)
        return draft, verdict


def build_supervisor() -> SupervisorRouter:
    return SupervisorRouter(
        explanation_agent=ExplanationAgent(bedrock=BedrockExplanationClient()),
        market_agent=MarketAgent(),
        roadmap_agent=RoadmapAgent(),
        qa_agent=ResponseQASafetyAgent(),
    )
