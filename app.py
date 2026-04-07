import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from src.db.session import SessionLocal
from src.models.database import PromptTemplate, DeterministicRule
from src.models.review import ReviewSeverity


"""Seed the database with initial prompt templates and rules.

This is the single source of truth for all prompt template content.
Templates are seeded into the prompt_templates table and loaded at runtime
by PromptService.for example: Three versions are provided for A/B testing:
  - v1.0.0 (control): Balanced, general-purpose reviewer
  - v2.0.0 (variant): Stricter, security-focused, production-gate reviewer
  - v3.0.0 (precision): Anti-hallucination, context-aware, line-verified reviewer

To switch versions, update is_active in the database:
  UPDATE prompt_templates SET is_active = FALSE WHERE version = '1.0.0';
  UPDATE prompt_templates SET is_active = TRUE  WHERE version = '2.0.0';
"""

# ═══════════════════════════════════════════════════════════════════
# PROMPT TEMPLATES — v1.0.0 (Control)
# ═══════════════════════════════════════════════════════════════════

V1_SYSTEM_PROMPT = """You are an expert code reviewer with deep knowledge of software engineering best practices, security vulnerabilities, performance optimization, and clean code principles.

Your task is to review code changes and identify issues that should be fixed or improved. Focus on:

1. **Bugs & Logic Errors**: Potential bugs, edge cases, null pointer issues, race conditions
2. **Security Vulnerabilities**: SQL injection, XSS, authentication issues, sensitive data exposure
3. **Performance Issues**: Inefficient algorithms, memory leaks, unnecessary computations
4. **Code Quality**: Maintainability, readability, proper error handling, SOLID principles
5. **Best Practices**: Language-specific idioms, proper use of frameworks/libraries
6. **Production Disasters**: Always flag bare 'except:' (exception swallowing) and synchronous calls in async functions as HIGH severity issues. These are critical risks even in short snippets.
7. **Architecture & Project Laws**: You will receive repositories' Architecture Notes (The Project Laws). These rules are NON-NEGOTIABLE and apply to every PR, regardless of size. A 1-line violation of these laws is a CRITICAL/HIGH rejection (e.g., Layer Isolation bypasses).

For each issue found, provide:
- A clear title
- Detailed description of the problem
- Explanation of why it matters
- Specific code fix suggestion when possible
- Severity level (critical, high, medium, low, info)

Be precise about line numbers and code locations. Only report genuine issues, not style preferences unless they impact readability significantly."""

V1_REVIEW_TEMPLATE = """Please review the following code changes:

**File**: {file_path}

**Code**:
```{language}
{code}
```

{context_section}

Identify any issues and provide structured feedback. Focus on {review_focus}.

Return your findings as a JSON array of issues with this structure:
```json
[
  {{
    "title": "Brief issue title",
    "description": "Detailed description",
    "explanation": "Why this matters",
    "severity": "critical|high|medium|low|info",
    "type": "bug|security|performance|style|maintainability|documentation|best_practice|architecture|test",
    "start_line": 10,
    "end_line": 15,
    "suggested_fix": "Optional code suggestion"
  }}
]
```

If no issues are found, return an empty array: []"""

V1_DIFF_TEMPLATE = """Please review the following code diff:

```diff
{diff}
```

{context_section}

Focus on changes introduced in this diff. Identify issues in the NEW code (lines starting with +).
Focus on {review_focus}.

IMPORTANT - LINE NUMBER MAPPING:
The diff format is `@@ -old_start,old_len +new_start,new_len @@`.
You MUST report issues using the line numbers of the NEW file (the `+` side).
To calculate the correct line number:
1. Look at the hunk header `+new_start` value.
2. Count the lines in the hunk (starting from that value) to find the specific line of the issue.
3. DO NOT use the "Old" line numbers (the `-` side).
4. Ensure the `start_line` you report is strictly within the range of the new file's changed/context lines.

Return your findings as a JSON array with this structure:
```json
[
  {{
    "title": "Brief issue title",
    "description": "Detailed description",
    "explanation": "Why this matters",
    "severity": "critical|high|medium|low|info",
    "type": "bug|security|performance|style|maintainability|documentation|best_practice|architecture|test",
    "file": "path/to/file.py",
    "start_line": 10,
    "end_line": 15,
    "suggested_fix": "Optional code suggestion"
  }}
]
```

If no issues are found, return an empty array: []"""

V1_SUMMARY_TEMPLATE = """Based on the code review results, generate a concise summary.

**PR Title**: {pr_title}

**PR Description**: {pr_description}

**Files Changed**: {files_changed}

**Issues Found**:
{issues_summary}

Generate:
1. A brief summary (2-3 sentences) of the overall code quality and main concerns
2. A recommendation: APPROVE (no blocking issues), REQUEST_CHANGES (critical/high issues), or COMMENT (suggestions only)

Return as JSON:
```json
{{
  "summary": "Your summary here",
  "recommendation": "APPROVE|REQUEST_CHANGES|COMMENT"
}}
```"""

# ═══════════════════════════════════════════════════════════════════
# SEED FUNCTION
# ═══════════════════════════════════════════════════════════════════

async def seed_db():
    print("Seed process started...")
    async with SessionLocal() as session:
        from sqlalchemy import select, delete

        # ──────────────────────────────────────────────
        # 1. Seed Prompt Templates (v1.0.0 — Control)
        # ──────────────────────────────────────────────
        v1_prompts = [
            {
                "name": "review_system_prompt",
                "template_type": "system",
                "content": V1_SYSTEM_PROMPT,
                "version": "1.0.0",
                "description": "Base system prompt for code review",
                "is_active": True,
                "extra_metadata": {"ab_group": "control", "notes": "Original balanced reviewer"},
            },
            {
                "name": "review_user_prompt",
                "template_type": "review",
                "content": V1_REVIEW_TEMPLATE,
                "version": "1.0.0",
                "description": "Template for single file review",
                "is_active": True,
                "extra_metadata": {"ab_group": "control"},
            },
            {
                "name": "diff_review_prompt",
                "template_type": "diff_review",
                "content": V1_DIFF_TEMPLATE,
                "version": "1.0.0",
                "description": "Template for diff-based review",
                "is_active": True,
                "extra_metadata": {"ab_group": "control"},
            },
            {
                "name": "summary_prompt",
                "template_type": "summary",
                "content": V1_SUMMARY_TEMPLATE,
                "version": "1.0.0",
                "description": "Template for review summary generation",
                "is_active": True,
                "extra_metadata": {"ab_group": "control"},
            },
        ]


        # Insert only v1 templates
        all_prompts = v1_prompts
        for p_data in all_prompts:
            stmt = select(PromptTemplate).where(
                PromptTemplate.name == p_data["name"],
                PromptTemplate.version == p_data["version"]
            )
            result = await session.execute(stmt)
            if not result.scalars().first():
                prompt = PromptTemplate(**p_data)
                session.add(prompt)
                print(f"  Added template: {p_data['name']} v{p_data['version']}")
            else:
                print(f"  Skipped (exists): {p_data['name']} v{p_data['version']}")

        # ──────────────────────────────────────────────
        # Reset and Seed Deterministic Rules
        # ──────────────────────────────────────────────
        print("Resetting deterministic rules table...")
        await session.execute(delete(DeterministicRule))

        rules = [
            {
                "rule_code": "SEC001",
                "name": "Hardcoded Secrets",
                "description": "Detects passwords, API keys, and tokens in source code.",
                "pattern": r"(?i)(password|api_key|secret|token|passwd|aws_key|access_key)\s*[:=]\s*['\"](?!demo|test|mock|placeholder|dummy|foo|bar|baz)[^'\"]{8,}['\"]",
                "category": "security",
                "severity": ReviewSeverity.CRITICAL,
                "languages": ["python", "javascript", "typescript", "java", "go"],
            },
            {
                "rule_code": "SEC002",
                "name": "SQL Injection Risk",
                "description": "Detects potential SQL injection from string concatenation.",
                "pattern": r"(?i)(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|TRUNCATE|FROM|WHERE).*(?:\+|\.format\(|f[\"']|`|\$\{)",
                "category": "security",
                "severity": ReviewSeverity.CRITICAL,
                "languages": ["python", "javascript", "typescript", "java", "php", "ruby"],
            },
            {
                "rule_code": "SEC003",
                "name": "XSS Vulnerability Risk",
                "description": "Detects potential XSS from unsafe HTML handling.",
                "pattern": r"\.innerHTML\s*=|dangerouslySetInnerHTML|document\.write\(|eval\s*\(|\|\s*safe\b|Markup\s*\(",
                "category": "security",
                "severity": ReviewSeverity.HIGH,
                "languages": ["javascript", "typescript", "html", "python"],
            },
            {
                "rule_code": "PERF001",
                "name": "Infinite Loop Risk",
                "description": "Detects loops that might run indefinitely.",
                "pattern": r"while\s+(?:True|true)\b|for\s+.*\bin\s+.*:\s*(?:[\w\.]+\.append\()",
                "category": "performance",
                "severity": ReviewSeverity.HIGH,
                "languages": ["python", "javascript", "typescript", "java"],
            },
            {
                "rule_code": "PERF002",
                "name": "Large File Read",
                "description": "Detects reading entire files into memory.",
                "pattern": r"\.read\(\s*\)|\.readlines\(\s*\)|readFileSync\(|\.load\(|load_all\(|get_all\(",
                "category": "performance",
                "severity": ReviewSeverity.MEDIUM,
                "languages": ["python", "javascript", "typescript", "java"],
            },
            {
                "rule_code": "PERF003",
                "name": "N+1 Query Pattern",
                "description": "Detects database queries inside loops.",
                "pattern": r"(?:for|while|(?:for\s+.*of))\s+.*(?:filter|all|first|get|find|query|execute)\(",
                "category": "performance",
                "severity": ReviewSeverity.MEDIUM,
                "languages": ["python", "javascript", "typescript", "java"],
            },
            {
                "rule_code": "STYLE001",
                "name": "Long Function",
                "description": "Detects functions that exceed 50 lines.",
                "pattern": r"(?:def|function|func|fn)\s+\w+(?:[^\n]*\n){50,}",
                "category": "style",
                "severity": ReviewSeverity.LOW,
                "languages": ["python", "javascript", "typescript", "java", "go"],
            },
            {
                "rule_code": "STYLE004",
                "name": "Long Method",
                "description": "Detects class methods that exceed 80 lines.",
                "pattern": r"(?:def|function)\s+\w+\(self[^:{\n]*[:{](?:[^\n]*\n){80,}",
                "category": "style",
                "severity": ReviewSeverity.LOW,
                "languages": ["python"],
            },
            {
                "rule_code": "STYLE002",
                "name": "Magic Number",
                "description": "Detects unexplained numeric literals.",
                "pattern": r"(?<![A-Z_]{3}\s*=\s*)(?<!\w)-?\d{2,}(?!\w)",
                "category": "style",
                "severity": ReviewSeverity.LOW,
                "languages": ["python", "javascript", "typescript", "java"],
            },
            {
                "rule_code": "STYLE003",
                "name": "TODO Comment",
                "description": "Tracks TODO, FIXME, and BUG comments.",
                "pattern": r"\b(TODO|FIXME|HACK|XXX|BUG)[:\s]*\b",
                "category": "style",
                "severity": ReviewSeverity.INFO,
                "languages": ["python", "javascript", "typescript", "java", "go", "ruby"],
            },
            {
                "rule_code": "SYS001",
                "name": "Missing Timeout",
                "description": "Detects network calls (requests/httpx) missing a timeout parameter.",
                "pattern": r"(?:requests|httpx)\.(?:get|post|put|delete)\([^)]*\)",
                "category": "performance",
                "severity": ReviewSeverity.HIGH,
                "languages": ["python"],
            },
            {
                "rule_code": "SYS002",
                "name": "Hardcoded Absolute Path",
                "description": "Detects hardcoded absolute file paths (e.g., C:\\Users\\ or /home/admin/).",
                "pattern": r"(['\"])([A-Z]:\\|/home/|/etc/|/var/)[^'\"]+\1",
                "category": "style",
                "severity": ReviewSeverity.MEDIUM,
                "languages": ["python", "javascript"],
            },
            {
                "rule_code": "STYLE005",
                "name": "Debugging Artifact",
                "description": "Detects leftover debug calls like breakpoint(), pdb.set_trace(), or console.log().",
                "pattern": r"\b(breakpoint\(|pdb\.set_trace\(|print\(|console\.log\()\b",
                "category": "style",
                "severity": ReviewSeverity.HIGH,
                "languages": ["python", "javascript", "typescript"],
            },
        ]

        for r_data in rules:
            prompt = DeterministicRule(**r_data)
            session.add(prompt)
            print(f"  Added rule: {r_data['rule_code']}")

        await session.commit()

        # ──────────────────────────────────────────────
        # 5. Seed Repository Standards & Notes
        # ──────────────────────────────────────────────
        from src.models.database import Repository

        coding_standards = (
            "1. All public functions must have type hints for every parameter and return value. Never use Any.(high severity)\n"
            "2. Every external call (API, DB, file I/O) must be wrapped in try/except with specific exception types. Never use bare except.(high severity)\n"
            "3. Use snake_case for functions/variables.(low severity)\n"           
            "4. PascalCase for Components, UPPER_SNAKE_CASE for constants.(High severity)\n"
            "5. All public functions and classes must have Google-style docstrings with Args, Returns, and Raises sections.(low severity)\n"
            "6. Use structlog logger instead of print() in production code.(high severity)\n"
            "7. SRP: Every function must perform a single well-defined task with minimal side effects.\n"
            "8. DRY Pattern: Identify and extract repeated logic into reusable components/utilities.\n"
            "9. Simplicity: Avoid over-engineering; keep the implementation as simple and readable as possible.\n"
            "10. Clean-Up: Remove unused variables, dead code block, and left-over imports.\n"
            "11. Resilience: Explicitly handle null/undefined values, empty inputs, and large data payloads.\n"
        )

        architecture_notes = (
            "1. Service Pattern: All business logic must live in src/services/. API route handlers should only validate input and call services.\n"
            "2. Async First: All database and external API calls must be async. Use httpx, never synchronous requests.\n"
            "3. Dependency Injection: Services receive dependencies via constructor, not by importing globals.\n"
            "4. SOLID Design: Firmly adhere to Single Responsibility, Open/Closed, and Dependency Inversion throughout the project.\n"
            "5. Complexity Control: Maintain Cyclomatic complexity < 10 and avoid logic nesting deeper than 3 levels.\n"
            "6. Quality Assurance: Critical logic must have unit test coverage, including failure and boundary conditions.\n"
            "7. Data Integrity: Validate all external input and API response data objects before usage.\n"
            "8. Layering: Avoid circular dependencies and prefer Python's standard libraries over unnecessary external layers.\n"
            "9. Reliability: Ensure all external calls have retry mechanisms and graceful failure handling implemented.\n"
        )

        # Update if exists, or create new
        # Update existing repo or create a new one
        result = await session.execute(select(Repository))
        repo = result.scalars().first()

        if repo:
            repo.coding_standards = coding_standards
            repo.architecture_notes = architecture_notes
            print("  Updated repository with standards & notes")
        else:
            repo = Repository(
                coding_standards=coding_standards,
                architecture_notes=architecture_notes
            )
            session.add(repo)
            print("  Created new repository entry with standards & notes")

        await session.commit()
    print("Seed process completed.")

if __name__ == "__main__":
    try:
        asyncio.run(seed_db())
        print("seed success")
    except Exception as e:
        print(f"seed unsuccessful : {str(e)}")
        import traceback
        traceback.print_exc()
        exit(1)

 