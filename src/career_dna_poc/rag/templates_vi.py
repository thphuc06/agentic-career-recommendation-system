"""
Vietnamese narrative templates for career recommendations.

Contains template strings for generating explainable career narratives
in Vietnamese, based on occupation context and market data.

All narratives are deterministic (no LLM calls) and auditable.
"""

# Main narrative template (HTML output)
OCCUPATION_NARRATIVE_TEMPLATE = """
<div class="narrative-section">
    <h3>Tại sao nghề {occupation} phù hợp với bạn</h3>
    <p>Dựa trên hồ sơ cá nhân của bạn (RIASEC + Big Five + EQ), nghề <strong>{occupation}</strong> có mức độ phù hợp <strong>{match_score}%</strong>.</p>

    <h4>Phù hợp cá nhân</h4>
    {personal_fit_narrative}

    <h4>Bối cảnh thị trường Việt Nam</h4>
    {market_context_narrative}

    <h4>Kỹ năng cần phát triển</h4>
    {skills_narrative}

    <h4>Lộ trình phát triển</h4>
    {career_path_narrative}

    <h4>Lời khuyên nghề nghiệp</h4>
    {career_guidance_narrative}
</div>
"""

# Personal fit sub-template (HTML)
PERSONAL_FIT_TEMPLATE = """<p>Điểm RIASEC và Big Five của bạn cho thấy sự phù hợp tốt với nghề này.</p>
<ul>
    <li><strong>Điểm phù hợp</strong>: {match_score}/100</li>
    <li><strong>Tính cách nổi bật</strong>: {top_traits}</li>
    <li><strong>EQ score</strong>: {eq_score}/100</li>
</ul>
<p>Nghề này đòi hỏi sự kết hợp giữa kỹ năng phân tích và giao tiếp, phù hợp với hồ sơ của bạn.</p>
"""

# Market context sub-template (HTML)
MARKET_CONTEXT_TEMPLATE = """<p>Tại thị trường Việt Nam, nghề {occupation} có nhu cầu khá tốt:</p>
<ul>
    <li><strong>Số lượng việc làm</strong>: {job_count} việc làm phù hợp</li>
    <li><strong>Mức lương trung bình</strong>: {salary_avg} VND/tháng</li>
    <li><strong>Khoảng lương</strong>: {salary_min} - {salary_max} VND/tháng</li>
    <li><strong>Địa điểm phổ biến</strong>: {top_locations}</li>
</ul>
<p>{khiem_thi}</p>
"""

# Skills narrative sub-template (HTML)
SKILLS_TEMPLATE = """<p>Để thành công trong nghề {occupation}, bạn nên phát triển các kỹ năng sau:</p>
<p><strong>Kỹ năng kỹ thuật (Top 5):</strong></p>
<ul>{technical_skills_list}</ul>
<p><strong>Kỹ năng mềm (Top 5):</strong></p>
<ul>{soft_skills_list}</ul>
<p>{experience_note}</p>
"""

# Career path narrative sub-template (HTML)
CAREER_PATH_TEMPLATE = """<p><strong>Lộ trình phát triển nghề nghiệp:</strong></p>
<ol>
    <li><strong>Giai đoạn đầu (0-2 năm)</strong>: Tập trung vào các kỹ năng cốt lõi và học hỏi kinh nghiệm thực tế</li>
    <li><strong>Giai đoạn phát triển (2-5 năm)</strong>: Chuyên sâu vào lĩnh vực cụ thể, phát triển kỹ năng lãnh đạo</li>
    <li><strong>Giai đoạn nâng cao (5+ năm)</strong>: Trở thành chuyên gia hoặc quản lý, dẫn dắt đội nhóm</li>
</ol>
<p><strong>Yêu cầu kinh nghiệm phổ biến:</strong></p>
<ul>{experience_distribution}</ul>
"""

# Career guidance sub-template (HTML)
CAREER_GUIDANCE_TEMPLATE = """<p><strong>Gợi ý từ chuyên gia:</strong></p>
{guidance_qas}
<hr>
<p><em>Lưu ý: Những lời khuyên này mang tính chất tham khảo. Hãy cân nhắc dựa trên tình hình thực tế của bạn.</em></p>
"""


def format_number_vn(number: int | float) -> str:
    """Format number in Vietnamese style (use dots for thousands, show 'triệu' for millions)."""
    if isinstance(number, float):
        number = int(number)
    if number >= 1_000_000:
        millions = number / 1_000_000
        return f"{millions:.1f} triệu"
    return f"{number:,}".replace(",", ".")


def build_personal_fit_narrative(context: dict) -> str:
    """Build personal fit narrative from context."""
    match_score = context.get("match_score", 0)
    user_profile = context.get("user_profile_summary", {})

    # Extract top traits (simplified - just mention high scores)
    riasec = user_profile.get("riasec", {})
    top_traits = []
    if riasec:
        sorted_traits = sorted(riasec.items(), key=lambda x: x[1], reverse=True)
        top_traits = [f"{trait.upper()}: {score}" for trait, score in sorted_traits[:3]]

    top_traits_str = ", ".join(top_traits) if top_traits else "Đang cập nhật"
    eq_score = user_profile.get("eq_score", 0)

    return PERSONAL_FIT_TEMPLATE.format(
        match_score=round(match_score * 100, 1),
        top_traits=top_traits_str,
        eq_score=eq_score,
    )


def build_market_context_narrative(context: dict) -> str:
    """Build market context narrative."""
    market = context.get("market_context", {})
    occupation = context.get("occupation", "này")

    job_count = market.get("job_count", 0)
    salary = market.get("salary", {})
    locations = market.get("top_locations", [])

    salary_avg = salary.get("avg", 0)
    salary_min = salary.get("min", 0)
    salary_max = salary.get("max", 0)

    # Format locations
    if locations:
        top_locations_str = ", ".join([loc for loc, count in locations[:3]])
    else:
        top_locations_str = "Đang cập nhật"

    # Build market strength note
    if job_count > 100:
        khiem_thi = "🔥 Nhu cầu tuyển dụng cao!"
    elif job_count > 20:
        khiem_thi = "✅ Nhu cầu tuyển dụng tốt"
    elif job_count > 0:
        khiem_thi = "📊 Nhu cầu tuyển dụng trung bình"
    else:
        khiem_thi = "⚠️ Chưa có dữ liệu thị trường"

    return MARKET_CONTEXT_TEMPLATE.format(
        occupation=occupation,
        job_count=job_count,
        salary_avg=format_number_vn(salary_avg) if salary_avg else "Đang cập nhật",
        salary_min=format_number_vn(salary_min) if salary_min else "Đang cập nhật",
        salary_max=format_number_vn(salary_max) if salary_max else "Đang cập nhật",
        top_locations=top_locations_str,
        khiem_thi=khiem_thi,
    )


def build_skills_narrative(context: dict) -> str:
    """Build skills narrative."""
    market = context.get("market_context", {})
    occupation = context.get("occupation", "này")

    tech_skills = market.get("top_technical_skills", [])
    soft_skills = market.get("top_soft_skills", [])
    experience = market.get("experience_levels", {})

    # Clean skill names (remove quotes, brackets, etc.)
    def clean_skill(skill_name: str) -> str:
        return skill_name.strip().strip("'\"[]{}()").strip()

    # Format technical skills as HTML list items
    if tech_skills:
        tech_list = "\n".join([f"<li>{clean_skill(skill)} ({count} việc)</li>" for skill, count in tech_skills[:5]])
    else:
        tech_list = "<li>Đang cập nhật</li>"

    # Format soft skills as HTML list items
    if soft_skills:
        soft_list = "\n".join([f"<li>{clean_skill(skill)} ({count} việc)</li>" for skill, count in soft_skills[:5]])
    else:
        soft_list = "<li>Đang cập nhật</li>"

    # Experience note
    if experience:
        top_exp = max(experience.items(), key=lambda x: x[1])
        experience_note = f"<li><strong>Yêu cầu kinh nghiệm phổ biến nhất</strong>: {top_exp[0]} ({top_exp[1]} việc)</li>"
    else:
        experience_note = "<li>Thông tin kinh nghiệm đang cập nhật</li>"

    return SKILLS_TEMPLATE.format(
        occupation=occupation,
        technical_skills_list=tech_list,
        soft_skills_list=soft_list,
        experience_note=experience_note,
    )


def build_career_path_narrative(context: dict) -> str:
    """Build career path narrative."""
    market = context.get("market_context", {})
    experience = market.get("experience_levels", {})

    if experience:
        exp_dist = "\n".join([f"<li>{level}: {count} việc</li>" for level, count in list(experience.items())[:5]])
    else:
        exp_dist = "<li>Đang cập nhật</li>"

    return CAREER_PATH_TEMPLATE.format(
        experience_distribution=exp_dist,
    )


def build_career_guidance_narrative(context: dict) -> str:
    """Build career guidance narrative."""
    guidance = context.get("career_guidance", [])

    if guidance:
        qa_items = []
        for i, qa in enumerate(guidance[:3], 1):
            question = qa.get("question", "")
            answer = qa.get("answer", "")
            qa_items.append(f"<div class='guidance-item'><p><strong>{i}. {question}</strong></p><p>{answer}</p></div>")

        guidance_text = "\n".join(qa_items)
    else:
        guidance_text = "<p>Chưa có lời khuyên cụ thể cho nghề này.</p>"

    return CAREER_GUIDANCE_TEMPLATE.format(
        guidance_qas=guidance_text,
    )


def generate_full_narrative(context: dict) -> str:
    """
    Generate complete Vietnamese narrative for an occupation.

    Args:
        context: OccupationContext.to_dict() result

    Returns:
        Full narrative string in Vietnamese
    """
    occupation = context.get("occupation", "Nghề này")
    match_score = context.get("match_score", 0)

    # Build sub-narratives
    personal_fit = build_personal_fit_narrative(context)
    market_context = build_market_context_narrative(context)
    skills = build_skills_narrative(context)
    career_path = build_career_path_narrative(context)
    guidance = build_career_guidance_narrative(context)

    # Combine
    narrative = OCCUPATION_NARRATIVE_TEMPLATE.format(
        occupation=occupation,
        match_score=round(match_score * 100, 1),
        personal_fit_narrative=personal_fit,
        market_context_narrative=market_context,
        skills_narrative=skills,
        career_path_narrative=career_path,
        career_guidance_narrative=guidance,
    )

    return narrative.strip()
