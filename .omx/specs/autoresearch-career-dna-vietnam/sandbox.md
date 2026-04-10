---
evaluator:
  command: node -e "const fs=require('fs');const report='.omx/specs/autoresearch-career-dna-vietnam/outputs/final-report.md';const required=['Psychometric Assessment Feasibility','Career Matching Formula','Vietnam Occupation Taxonomy / Crosswalk','Market Evidence Strategy','CV Parsing Strategy','Vietnamese NLP Stack','Spring-Agent Tool Boundaries','Deterministic vs Agentic Boundary','Production-ready vs Research-only','Recommendations','Open Risks','Sources'];if(!fs.existsSync(report)){console.log(JSON.stringify({pass:false,score:0,reason:'missing final report',report}));process.exit(0)}const text=fs.readFileSync(report,'utf8');const missing=required.filter(s=>!text.includes(s));if(text.includes('free-form LLM psychometric scoring as MVP truth')){console.log(JSON.stringify({pass:false,score:0.1,reason:'invalid conclusion: free-form psychometric scoring promoted to MVP truth'}));process.exit(0)}if(text.includes('CV parsing is required in launch MVP')){console.log(JSON.stringify({pass:false,score:0.1,reason:'invalid conclusion: CV parsing promoted back into launch MVP'}));process.exit(0)}const score=Number(((required.length-missing.length)/required.length).toFixed(4));console.log(JSON.stringify(missing.length?{pass:false,score,missing}:{pass:true,score:1,missing:[]}));"
  format: json
  keep_policy: score_improvement
---

# Career DNA Vietnam Autoresearch Sandbox

## Runtime Mapping

- User-requested keep policy was `keep-everything-important`
- Autoresearch runtime only supports:
  - `score_improvement`
  - `pass_only`
- This mission maps that request to `score_improvement` as the closest runtime-safe behavior

## Working Rules

- Treat [deep-interview-career-dna-vietnam-mvp.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/.omx/specs/deep-interview-career-dna-vietnam-mvp.md) as the current product-boundary source of truth
- Use repo docs under `docs/` as architectural and research context
- Keep deterministic vs agentic boundaries explicit in all findings
- Keep production-ready vs research-only boundaries explicit in all findings
- If a source is weak, synthetic, stale, unlicensed, or misaligned with Vietnam-first use, say so directly
- If a conclusion depends on inference rather than a direct source, label it as inference

## Required Outputs

Primary output:

- `./.omx/specs/autoresearch-career-dna-vietnam/outputs/final-report.md`

Optional supporting outputs:

- `./.omx/specs/autoresearch-career-dna-vietnam/outputs/source-notes.md`
- `./.omx/specs/autoresearch-career-dna-vietnam/outputs/evidence-summary.md`
- `./.omx/specs/autoresearch-career-dna-vietnam/outputs/open-questions.md`

## Evaluator Behavior

- Evaluator reads `outputs/final-report.md`
- Evaluator returns JSON with:
  - `pass`
  - `score`
- Evaluator fails if required sections are missing
- Evaluator fails if research silently promotes:
  - free-form LLM psychometric scoring into MVP truth
  - CV parsing back into launch MVP

## Launch Boundary Reminder

This research run may challenge implementation details, but it must not silently expand launch-MVP scope beyond the prior clarified product boundaries.
