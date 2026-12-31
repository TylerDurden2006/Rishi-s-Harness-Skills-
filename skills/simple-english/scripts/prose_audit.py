#!/usr/bin/env python3
"""Deterministic prose diagnostic for the simple-english skill.

Audits Markdown or plain-text prose for common AI-bot patterns, clutter,
flat sentence rhythm, em-dash overuse, bullet-vomit, and weak openings/closings
while skipping untouchables (YAML frontmatter, fenced and indented code blocks,
multi-backtick inline code, URLs, reference link definitions, Markdown tables,
blockquotes/callouts, HTML/Obsidian comments, MathJax, inline tags, verbatim
double-quoted passages, and Obsidian wikilink/embed targets).

Zero external dependencies (Python 3.9+ stdlib only).

Usage:
    python "<skill-dir>/scripts/prose_audit.py" "path/to/file.md"
    python "<skill-dir>/scripts/prose_audit.py" "path/to/file.md" --mode essay
    python "<skill-dir>/scripts/prose_audit.py" "path/to/file.md" --mode technical --json
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any


# ---------------------------------------------------------------------------
# Pattern banks
# Tier 1 = Hard AI Slop (ERROR -> exit 1). Reserved strictly for unmistakable
# AI cliches/throat-clearing so literal domain terms never cause false blocks.
# Tier 2 = Crutch Watchlist (WARN -> exit 0 unless --strict).
# ---------------------------------------------------------------------------

TIER1_PHRASES: list[tuple[str, str]] = [
    (r"\bdelv(?:e|es|ed|ing)\b", "AI buzzword: delve"),
    (r"\btapestry\b", "AI buzzword: tapestry"),
    (r"\btestament to\b", "AI cliche: testament to"),
    (r"\bgame[- ]chang(?:er|ers|ing)\b", "AI buzzword: game-changer/game-changing"),
    (r"\bparadigm shifts?\b", "AI buzzword: paradigm shift"),
    (r"\bever[- ]evolving\b", "AI cliche: ever-evolving"),
    (r"\bnavigat(?:e|es|ed|ing) the complexities\b", "AI cliche: navigate the complexities"),
    (r"\bit(?:'s| is) worth noting\b", "Throat-clearing: it is worth noting"),
    (r"\bit should be (?:noted|pointed out)\b", "Throat-clearing: it should be pointed out"),
    (r"\bit is (?:important|interesting) to note\b", "Throat-clearing: it is important/interesting to note"),
    (r"\bin today(?:'s|s) (?:fast[- ]paced|rapidly evolving|digital|modern)\b", "AI warmup cliche"),
    (r"\bat the end of the day\b", "Cliche: at the end of the day"),
    (r"\bpav(?:e|es|ed|ing) the way for\b", "Cliche: paves the way for"),
    (r"\bgo(?:es|ing)? hand in hand with\b", "Cliche: goes hand in hand with"),
    (r"\bopen(?:s|ed|ing)? the door to\b", "Cliche: opens the door to"),
    (r"\bherald(?:s|ed|ing)? the advent of\b", "Cliche: heralds the advent of"),
    (r"\bstands to reason\b", "Cliche: stands to reason"),
    (r"\bneeds? no introduction\b", "Cliche: needs no introduction"),
    (r"\ba double[- ]edged sword\b", "Cliche: double-edged sword"),
    (
        r"\bserv(?:e|es|ed|ing) as a (?:powerful |vital |crucial |key )?(?:reminder|testament|catalyst)\b",
        "AI cliche: serves as a reminder/testament/catalyst",
    ),
]

BOT_CONTRAST_PATTERNS: list[tuple[str, str]] = [
    (
        r"\b(?:is|are|was|were|'s|'re)\s+not\s+(?:just|merely|only|simply|about)\s+[^.!?\n]{2,75}(?:—|--|;|,|\.)\s*(?:it(?:'s| is)|this is|that(?:'s| is)|they(?:'re| are)|but\b)",
        "Bot contrast formula ('not just/about X, it's Y')",
    ),
    (
        r"\b(?:isn't|aren't|wasn't|weren't)\s+(?:just|merely|only|simply|about)?\s*[^.!?\n]{2,70}(?:—|--|;|,|\.)\s*(?:it(?:'s| is)|this is|that(?:'s| is)|they(?:'re| are))",
        "Bot contrast formula ('isn't X — it's Y')",
    ),
    (
        r"\b(?:it(?:'s| is)|this is|that(?:'s| is))\s+not\s+[^.!?\n]{2,55}(?:—|--|;|,|\.)\s*(?:it(?:'s| is)|this is|that(?:'s| is))\b",
        "Bot contrast formula ('It's not X — it's Y' / 'It's not X. It's Y.')",
    ),
    (
        r"\bnot only [^.!?\n]{3,70},\s*but also\b",
        "Overused formula ('not only X, but also Y')",
    ),
    (
        r"\bmore than just (?:a |an )?[^.!?\n]{2,50}(?:—|--|;|,)\s*(?:it(?:'s| is)|they(?:'re| are))",
        "Bot contrast formula ('more than just X, it's Y')",
    ),
]

TIER2_CRUTCHES: list[tuple[str, str]] = [
    # Context-dependent AI-favorite words (warn rather than hard-fail literal domain terms)
    (r"\bunlock(?:s|ed|ing)?\b", "AI-overused verb (unless literal lock/mutex): unlock"),
    (r"\belevat(?:e|es|ed|ing)\b", "AI-overused verb (unless literal height/privilege): elevate"),
    (r"\bseamless(?:ly)?\b", "AI-overused adjective: seamless"),
    (r"\bpivotal\b", "AI-overused adjective: pivotal"),
    (r"\bunderscor(?:e|es|ed|ing)\b", "AI-overused verb (unless literal character): underscore"),
    (r"\brealm(?:s)?\b", "AI-overused noun (unless auth realm): realm"),
    (r"\bnuanced\b", "AI-overused adjective: nuanced"),
    (r"\bcrucially\b", "AI-overused adverb: crucially"),
    (r"\bmeticulous(?:ly)?\b", "AI-overused modifier: meticulous"),
    (r"\bbustling\b", "AI-overused adjective: bustling"),
    (r"\bvibrant\b", "AI-overused adjective: vibrant"),
    (r"\blandscape\b", "Often metaphorical AI filler: landscape"),
    (r"\bfoster(?:s|ed|ing)?\b", "AI-overused verb: foster"),
    (r"\bholistic(?:ally)?\b", "Buzzword: holistic"),
    (r"\bmyriad\b", "AI-overused word: myriad -> many"),
    (r"\bplethora\b", "AI-overused word: plethora -> many"),
    (r"\bparamount\b", "AI-overused adjective: paramount"),
    (r"\binterplay\b", "AI-overused noun: interplay"),
    (r"\bintricacies\b", "AI-overused noun: intricacies"),
    (r"\bmultifaceted\b", "AI-overused adjective: multifaceted"),
    (r"\bstreamlin(?:e|es|ed|ing)\b", "Corporate verb: streamline"),
    (r"\bbolster(?:s|ed|ing)?\b", "AI-overused verb: bolster"),
    (r"\bspearhead(?:s|ed|ing)?\b", "Corporate verb: spearhead"),
    (r"\bdeep[- ]dive\b", "Cliche: deep dive"),
    # Corporate verbs & vague labels
    (r"\butiliz(?:e|es|ed|ing)\b", "Corporate verb: utilize -> use"),
    (r"\bleverag(?:e|es|ed|ing)\b", "Corporate verb: leverage -> use"),
    (r"\bfacilitat(?:e|es|ed|ing)\b", "Corporate verb: facilitate -> help/run/enable"),
    (r"\bfinaliz(?:e|es|ed|ing)\b", "Corporate verb: finalize -> finish"),
    (r"\brobust\b", "Vague label: robust -> name the concrete strength"),
    (r"\bcomprehensive\b", "Vague label: comprehensive -> name what it covers"),
    (r"\band/or\b", "Clumsy slash: and/or"),
    # Wordy & woolly Quiller-Couch phrases
    (r"\bdue to the fact that\b", "Wordy: due to the fact that -> because"),
    (r"\bowing to the fact that\b", "Wordy: owing to the fact that -> because"),
    (r"\bin spite of the fact that\b", "Wordy: in spite of the fact that -> though"),
    (r"\bat this point in time\b", "Wordy: at this point in time -> now"),
    (r"\bin the event that\b", "Wordy: in the event that -> if"),
    (r"\bwith regard to\b", "Woolly jargon: with regard to -> about/for"),
    (r"\bin connection with\b", "Woolly jargon: in connection with -> about/with"),
    (r"\bas to whether\b", "Woolly jargon: as to whether -> whether"),
    (r"\bin the case of\b", "Woolly jargon: in the case of -> for/with"),
    (r"\bof a [a-z]+ nature\b", "Woolly jargon: of a ... nature"),
    (r"\bin order to\b", "Often cuttable: in order to -> to"),
    (r"\bcontinue to remain\b", "Tautology: continue to remain"),
    (r"\bvery unique\b", "Tautology: very unique"),
]

FRONT_TRANSITIONS_RE = re.compile(
    r"^(?:Moreover|Furthermore|Additionally|Indeed|In fact|However|Therefore|Thus|Consequently|Nevertheless|Nonetheless|On the one hand|On the other hand),\s+",
    re.I,
)

# Exclude "rather than" (standard comparative conjunction)
QUALIFIER_LEECHES_RE = re.compile(
    r"\b(?:somewhat|rather(?!\s+than\b)|quite|very|a bit|pretty much|arguably|decidedly|distinctly|eminently|in a sense|kind of|sort of)\b",
    re.I,
)

WARMUP_OPENING_RE = re.compile(
    r"\b(?:in this (?:guide|article|document|post|note|report|essay|tutorial|section|walkthrough),? (?:we|i|you) (?:will|shall|explore|discuss|examine|learn)|this (?:guide|document|report|article|post|tutorial|walkthrough) (?:explores|examines|discusses|provides an overview|aims to)|welcome to this|let(?:'s| us) (?:explore|dive (?:right )?in(?:to)?|delve into|examine|break down|unpack)|since the dawn of time|throughout human history)\b",
    re.I,
)

HARD_SUMMARY_CLOSING_RE = re.compile(
    r"(?:^|[.!?]\s+)(?:In conclusion|In summary|To summarize|To sum up|In sum|All in all),?\s+",
    re.I,
)

SOFT_SUMMARY_CLOSING_RE = re.compile(
    r"(?:^|[.!?]\s+)(?:Overall,|Ultimately,)\s+",
    re.I,
)

GREETING_RE = re.compile(r"^(?:hi|hello|hey|dear|good (?:morning|afternoon|evening))\b.{0,45}[,:!]?$", re.I)
SIGNOFF_RE = re.compile(r"^(?:best|thanks|thank you|regards|cheers|sincerely|warmly|p\.s\.|ps:)\b", re.I)

EXPLETIVE_OPENER_RE = re.compile(
    r"^(?:There (?:is|are|was|were|have been|has been)|It (?:is|was) (?:important|clear|evident|obvious|necessary|essential) (?:that|to))\b",
    re.I,
)

NOMINALIZATION_RE = re.compile(
    r"\b[a-z]{4,}(?:tions?|sions?|ments?|it(?:y|ies)|ances?|ences?|ness)\b",
    re.I,
)

# Common valid ordinary & technical nouns (singular + common plural forms)
NOMINALIZATION_ALLOW = {
    "section", "sections", "question", "questions", "action", "actions", "option", "options",
    "version", "versions", "function", "functions", "position", "positions", "direction", "directions",
    "attention", "condition", "conditions", "solution", "solutions", "situation", "situations",
    "moment", "moments", "document", "documents", "element", "elements", "comment", "comments",
    "argument", "arguments", "statement", "statements", "quality", "qualities", "clarity", "reality",
    "ability", "abilities", "security", "priority", "priorities", "activity", "activities",
    "evidence", "sentence", "sentences", "audience", "audiences", "instance", "instances",
    "difference", "differences", "reference", "references", "experience", "experiences", "business",
    "process", "mention", "session", "sessions", "motion", "notion", "notions", "emotion", "emotions",
    "fiction", "caption", "captions", "edition", "editions", "portion", "portions",
    "configuration", "configurations", "authentication", "authorization", "connection", "connections",
    "deployment", "deployments", "migration", "migrations", "performance", "environment", "environments",
    "validation", "transaction", "transactions", "permission", "permissions", "exception", "exceptions",
    "component", "components", "requirement", "requirements", "documentation", "implementation",
    "implementations", "reliability", "availability", "consistency", "complexity", "complexities",
    "encryption", "production", "operation", "operations", "integration", "integrations",
    "collection", "collections", "definition", "definitions", "instruction", "instructions",
    "execution", "verification", "invalidation", "expiration", "reconciliation", "subscription",
    "subscriptions", "transition", "transitions", "isolation", "location", "locations", "precision",
    "decision", "decisions", "revision", "revisions", "persuasion", "repetition", "addition",
    "omission", "tension", "punishment", "treatment", "movement", "movements", "judgment",
    "agreement", "agreements", "commitment", "commitments", "department", "departments",
    "equipment", "experiment", "experiments", "management", "measurement", "measurements",
    "payment", "payments", "placement", "replacement", "segment", "segments", "fragment", "fragments",
    "authority", "identity", "identities", "capacity", "velocity", "simplicity", "specificity",
    "intensity", "credibility", "consequence", "consequences", "sequence", "sequences",
    "presence", "absence", "silence", "distance", "balance", "guidance", "maintenance",
    "resistance", "substance", "relevance", "awareness", "darkness", "lightness", "quickness",
    "weakness", "weaknesses", "readiness",
}


# ---------------------------------------------------------------------------
# Mode thresholds (aligned with SKILL.md and revision-checklist.md)
# ---------------------------------------------------------------------------

MODE_CONFIG: dict[str, dict[str, Any]] = {
    "technical": {
        "max_para_words": 100,
        "max_emdash_per_100w": 1.0,
        "max_bold_bullet_run": 8,
        "max_bullet_ratio": 0.85,
        "min_sentence_std": 2.5,
        "max_sentence_words": 38,
        "max_nom_per_100w": 8.0,
    },
    "report": {
        "max_para_words": 120,
        "max_emdash_per_100w": 1.0,
        "max_bold_bullet_run": 5,
        "max_bullet_ratio": 0.60,
        "min_sentence_std": 3.5,
        "max_sentence_words": 45,
        "max_nom_per_100w": 7.0,
    },
    "essay": {
        "max_para_words": 135,
        "max_emdash_per_100w": 1.0,
        "max_bold_bullet_run": 3,
        "max_bullet_ratio": 0.35,
        "min_sentence_std": 4.2,
        "max_sentence_words": 55,
        "max_nom_per_100w": 5.5,
    },
    "narrative": {
        "max_para_words": 150,
        "max_emdash_per_100w": 1.2,
        "max_bold_bullet_run": 2,
        "max_bullet_ratio": 0.20,
        "min_sentence_std": 4.5,
        "max_sentence_words": 60,
        "max_nom_per_100w": 5.0,
    },
    "persuasive": {
        "max_para_words": 95,
        "max_emdash_per_100w": 1.2,
        "max_bold_bullet_run": 6,
        "max_bullet_ratio": 0.55,
        "min_sentence_std": 3.8,
        "max_sentence_words": 42,
        "max_nom_per_100w": 5.5,
    },
}


# ---------------------------------------------------------------------------
# Normalization & O(n) Markdown-aware untouchable stripping (zero ReDoS)
# ---------------------------------------------------------------------------

def normalize_typography(text: str) -> str:
    """Normalize smart quotes/apostrophes and spaced en-dashes for consistent matching."""
    text = text.replace("\u2018", "'").replace("\u2019", "'")
    text = text.replace("\u201c", '"').replace("\u201d", '"')
    text = re.sub(r"\s\u2013\s", " — ", text)
    return text


def strip_markdown_links_and_images(text: str) -> str:
    """Linear-time O(n) parser stripping ![alt](url) and unwrapping [label](url) -> label.

    Handles URLs containing spaces, titles ("..."), and balanced parentheses without
    catastrophic regex backtracking.
    """
    out: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        is_img = text[i] == "!" and i + 1 < n and text[i + 1] == "["
        if is_img or text[i] == "[":
            label_start = i + 2 if is_img else i + 1
            j = label_start
            bracket_depth = 1
            while j < n and bracket_depth > 0:
                ch = text[j]
                if ch == "\\":
                    j += 2
                    continue
                if ch == "[":
                    bracket_depth += 1
                elif ch == "]":
                    bracket_depth -= 1
                j += 1
            if bracket_depth == 0 and j < n and text[j] == "(":
                label = text[label_start : j - 1]
                k = j + 1
                paren_depth = 1
                while k < n and paren_depth > 0:
                    ch = text[k]
                    if ch == "\\":
                        k += 2
                        continue
                    if ch == "(":
                        paren_depth += 1
                    elif ch == ")":
                        paren_depth -= 1
                    k += 1
                if paren_depth == 0:
                    if is_img:
                        out.append(" ")
                    else:
                        out.append(label)
                    i = k
                    continue
        out.append(text[i])
        i += 1
    return "".join(out)


def strip_raw_urls(text: str) -> str:
    """Strip http(s) URLs while preserving balanced internal parens and trailing sentence punctuation."""
    def repl(m: re.Match[str]) -> str:
        raw = m.group(0)
        suffix = ""
        while raw:
            last = raw[-1]
            if last in ".,;:!?":
                suffix = last + suffix
                raw = raw[:-1]
            elif last == ")" and raw.count(")") > raw.count("("):
                suffix = last + suffix
                raw = raw[:-1]
            else:
                break
        return " URL " + suffix

    return re.sub(r"https?://[^\s<>]+", repl, text)


def strip_inline_math(text: str) -> str:
    """Strip $...$ MathJax expressions (including digit-leading like $2x + 1$) while sparing currency ($2,500)."""
    def repl(m: re.Match[str]) -> str:
        inner = m.group(1)
        # Skip currency-like spans where two prices sit in one sentence ("$50 to $100")
        if re.match(r"^\d[\d,.]*(?:\s+[a-zA-Z]{2,}|$)", inner):
            return m.group(0)
        return " MATH "

    return re.sub(r"(?<!\\)\$(?!\s)([^$\n]+?)(?<!\s)(?<!\\)\$", repl, text)


def strip_untouchable_inline(text: str) -> str:
    """Remove untouchable inline constructs while keeping readable prose words."""
    text = normalize_typography(text)
    # Multi-backtick or single-backtick inline code spans
    text = re.sub(r"(`+)[^\n]*?\1", " CODE ", text)
    # Inline HTML comments and Obsidian %% comments
    text = re.sub(r"<!--.*?-->", " ", text)
    text = re.sub(r"%%.*?%%", " ", text)
    # Inline MathJax $...$
    text = strip_inline_math(text)
    # Obsidian embeds ![[...]]
    text = re.sub(r"!\[\[[^\]]+\]\]", " ", text)
    # Obsidian wikilinks: [[target|alias]] -> alias; unaliased [[target]] -> LINK (untouchable target)
    text = re.sub(r"\[\[[^\]|]+\|([^\]]+)\]\]", r"\1", text)
    text = re.sub(r"\[\[[^\]]+\]\]", " LINK ", text)
    # Markdown images & links (O(n), ReDoS-free)
    text = strip_markdown_links_and_images(text)
    # Raw URLs (preserving balanced parens and trailing sentence punctuation)
    text = strip_raw_urls(text)
    # Real HTML tags only (never strip math like "< 50 ms and > 100")
    text = re.sub(r"</?[a-zA-Z][a-zA-Z0-9-]*(?:\s+[^>\n]*)?/?>", " ", text)
    # Obsidian inline tags like #pivotal, (#delve), #2026/notes (must contain a letter)
    text = re.sub(r"(?:^|(?<=[\s(\[]))#[A-Za-z0-9_/-]*[A-Za-z][A-Za-z0-9_/-]*\b", " ", text)
    # Strip markdown emphasis markers (*, ~, and non-word-boundary underscores — keeps snake_case)
    text = re.sub(r"[*~]+", "", text)
    text = re.sub(r"(?<!\w)_+|_+(?!\w)", "", text)
    # Collapse spaces
    text = re.sub(r"\s+", " ", text).strip()
    return text


def mask_verbatim_quotes(text: str) -> str:
    """Mask balanced inline double-quoted passages without inverting on short quotes or inch marks."""
    # Require opening quote after start/whitespace/open-punct (avoids inch marks like 6")
    # and closing quote before end/whitespace/close-punct.
    return re.sub(
        r'(?:^|(?<=[\s(\[—-]))"[^"\n]+"(?=$|[\s.,;:!?)\]\u2014-])',
        " QUOTE ",
        text,
    )


def has_real_prose_words(text: str) -> bool:
    """Return True if cleaned text contains words beyond untouchable placeholders."""
    stripped = re.sub(r"\b(?:CODE|LINK|URL|MATH|QUOTE)\b", "", text)
    return bool(re.search(r"[A-Za-z]", stripped))


@dataclass
class ProseBlock:
    kind: str  # "paragraph" | "bullet" | "numbered" | "checklist"
    start_line: int
    end_line: int
    raw_text: str
    clean_text: str
    lexical_text: str  # clean_text with inline verbatim quotes masked
    section_id: int = 0
    is_bold_lead_bullet: bool = False


TABLE_SEP_RE = re.compile(r"^\s*\|?[\s:-]+\|[\s|:-]+\|?\s*$")
REF_LINK_DEF_RE = re.compile(r"^\s*\[[^\]]+\]:\s+\S+")
YAML_KEY_RE = re.compile(r"^[A-Za-z0-9_ .-]+:\s*(?:.*)?$")


def detect_frontmatter_end(lines: list[str]) -> int:
    """Return index of first line after valid YAML frontmatter, or 0 if none.

    Supports multi-line block scalars (|, >), column-0 lists (- item), flow arrays,
    and Obsidian spaced property keys while rejecting a horizontal rule on line 1.
    """
    if not lines or lines[0].strip() != "---":
        return 0
    for idx in range(1, min(len(lines), 200)):
        st = lines[idx].strip()
        if st in ("---", "..."):
            interior = lines[1:idx]
            if not interior:
                return idx + 1
            has_key = any(YAML_KEY_RE.match(ln) for ln in interior if ln.strip() and not ln.lstrip().startswith("#"))
            # Reject if first non-blank line looks like a prose heading or sentence without a colon
            first_nonblank = next((ln for ln in interior if ln.strip()), "")
            looks_like_markdown = first_nonblank.lstrip().startswith("#") or (
                ":" not in first_nonblank and not first_nonblank.lstrip().startswith("#")
            )
            if has_key and not looks_like_markdown:
                return idx + 1
            return 0
    return 0


def parse_markdown_prose(raw: str) -> tuple[list[ProseBlock], list[tuple[int, str]]]:
    """Extract prose blocks and headings while skipping all untouchable regions."""
    raw = raw.lstrip("\ufeff")
    lines = raw.splitlines()
    blocks: list[ProseBlock] = []
    headings: list[tuple[int, str]] = []

    n = len(lines)
    i = detect_frontmatter_end(lines)

    in_fence = False
    fence_char = ""
    fence_len = 0
    in_html_comment = False
    in_obsidian_comment = False
    in_math_block = False
    in_table = False
    section_id = 0

    para_lines: list[tuple[int, str]] = []

    def flush_para() -> None:
        nonlocal para_lines
        if not para_lines:
            return
        start_ln = para_lines[0][0]
        end_ln = para_lines[-1][0]
        joined_raw = " ".join(s.strip() for _, s in para_lines)
        cleaned = strip_untouchable_inline(joined_raw)
        if cleaned and has_real_prose_words(cleaned):
            blocks.append(
                ProseBlock(
                    kind="paragraph",
                    start_line=start_ln,
                    end_line=end_ln,
                    raw_text=joined_raw,
                    clean_text=cleaned,
                    lexical_text=mask_verbatim_quotes(cleaned),
                    section_id=section_id,
                )
            )
        para_lines = []

    while i < n:
        line = lines[i]
        ln = i + 1
        stripped = line.strip()

        # 1. Code fence state FIRST so <!--, %%, $$ inside code never corrupt parser state
        fence_match = re.match(r"^\s*(`{3,}|~{3,})", line)
        if in_fence:
            if fence_match:
                tok = fence_match.group(1)
                after_tok = stripped[len(tok):].strip()
                if tok[0] == fence_char and len(tok) >= fence_len and after_tok == "":
                    in_fence = False
            i += 1
            continue

        if fence_match and not in_html_comment and not in_obsidian_comment and not in_math_block:
            tok = fence_match.group(1)
            after_tok = stripped[len(tok):].strip()
            # CommonMark: backtick fence info string cannot contain backticks (prevents inline ```code``` opening a fence)
            if not (tok[0] == "`" and "`" in after_tok):
                flush_para()
                in_table = False
                in_fence = True
                fence_char = tok[0]
                fence_len = len(tok)
                i += 1
                continue

        # 2. Multi-line HTML comment state
        if in_html_comment:
            if "-->" in stripped:
                in_html_comment = False
            i += 1
            continue
        if stripped.startswith("<!--"):
            flush_para()
            if "-->" not in stripped:
                in_html_comment = True
            i += 1
            continue

        # 3. Multi-line Obsidian %% comment state
        if in_obsidian_comment:
            if "%%" in stripped:
                in_obsidian_comment = False
            i += 1
            continue
        if stripped.startswith("%%"):
            flush_para()
            if stripped.count("%%") == 1:
                in_obsidian_comment = True
            i += 1
            continue

        # 4. Multi-line MathJax $$ block state
        if in_math_block:
            if stripped.endswith("$$") or stripped == "$$":
                in_math_block = False
            i += 1
            continue
        if stripped.startswith("$$"):
            flush_para()
            if stripped == "$$" or not stripped.endswith("$$") or len(stripped) == 2:
                in_math_block = True
            i += 1
            continue

        # 5. Blank line resets table & paragraph
        if not stripped:
            flush_para()
            in_table = False
            i += 1
            continue

        # 6. 4-space / tab CommonMark indented code block (outside paragraphs, sparing nested lists)
        if (
            not para_lines
            and (line.startswith("    ") or line.startswith("\t"))
            and not re.match(r"^\s*(?:[-*+]\s+|\d+[.)]\s+)", line)
        ):
            in_table = False
            i += 1
            continue

        # 7. Setext heading underline (=== or ---) BEFORE horizontal rule check
        if para_lines and re.match(r"^(?:={3,}|-{3,})$", stripped):
            h_line, h_raw = para_lines[-1]
            para_lines = para_lines[:-1]
            flush_para()
            section_id += 1
            headings.append((h_line, strip_untouchable_inline(h_raw)))
            i += 1
            continue

        # 8. Horizontal rule
        if re.match(r"^([-*_]\s*){3,}$", stripped):
            flush_para()
            in_table = False
            i += 1
            continue

        # 8. Reference-style link definition ([id]: https://...)
        if REF_LINK_DEF_RE.match(line):
            flush_para()
            i += 1
            continue

        # 9. Blockquotes and Obsidian callouts (> ...)
        if stripped.startswith(">"):
            flush_para()
            in_table = False
            i += 1
            continue

        # 10. Markdown tables (both leading-pipe and pipe-less GFM tables)
        if in_table:
            if "|" in stripped:
                i += 1
                continue
            in_table = False

        if stripped.startswith("|") or TABLE_SEP_RE.match(stripped) or (
            "|" in stripped and i + 1 < n and TABLE_SEP_RE.match(lines[i + 1])
        ):
            flush_para()
            in_table = True
            i += 1
            continue

        # 11. ATX Headings
        h_match = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if h_match:
            flush_para()
            section_id += 1
            headings.append((ln, strip_untouchable_inline(h_match.group(2))))
            i += 1
            continue

        # 12. Standalone HTML tag line
        if re.match(r"^</?[a-zA-Z][a-zA-Z0-9-]*(?:\s+[^>\n]*)?/?>\s*$", stripped):
            flush_para()
            i += 1
            continue

        # 13. List items (BEFORE 4-space indented code check so nested \t- /    - lists are audited)
        chk_match = re.match(r"^[-*+]\s+\[[ xX]\]\s+(.*)$", stripped)
        num_match = re.match(r"^\d+[.)]\s+(.*)$", stripped)
        bul_match = re.match(r"^[-*+]\s+(.*)$", stripped)
        list_match = chk_match or num_match or bul_match
        if list_match:
            flush_para()
            kind = "checklist" if chk_match else ("numbered" if num_match else "bullet")
            item_raw = list_match.group(1).strip()
            start_ln = ln
            end_ln = ln
            cont_parts = [item_raw]
            j = i + 1
            while j < n:
                nxt = lines[j]
                nxt_st = nxt.strip()
                if not nxt_st:
                    break
                if re.match(r"^\s*(?:`{3,}|~{3,}|>|[-*+]\s+|\d+[.)]\s+)", nxt):
                    break
                if re.match(r"^(?:\s{2,}|\t+)\S", nxt):
                    cont_parts.append(nxt_st)
                    end_ln = j + 1
                    j += 1
                else:
                    break
            full_raw = " ".join(cont_parts)
            is_bold_lead = False
            if kind == "bullet":
                item_no_emoji = re.sub(r"^[^\w*`\[(\s]{1,4}\s+", "", item_raw)
                is_bold_lead = bool(
                    re.match(r"^(?:\*\*|__)[^*]{2,70}:(?:\*\*|__)", item_no_emoji)
                    or re.match(r"^(?:\*\*|__)[^*]{2,70}(?:\*\*|__)\s*(?::|—|--|-)", item_no_emoji)
                )
            cleaned = strip_untouchable_inline(full_raw)
            if cleaned and has_real_prose_words(cleaned):
                blocks.append(
                    ProseBlock(
                        kind=kind,
                        start_line=start_ln,
                        end_line=end_ln,
                        raw_text=full_raw,
                        clean_text=cleaned,
                        lexical_text=mask_verbatim_quotes(cleaned),
                        section_id=section_id,
                        is_bold_lead_bullet=is_bold_lead,
                    )
                )
            i = j
            continue

        # 14. Regular prose line
        para_lines.append((ln, line))
        i += 1

    flush_para()
    return blocks, headings


# ---------------------------------------------------------------------------
# Sentence splitting & helpers
# ---------------------------------------------------------------------------

ABBREV_PROTECT = re.compile(
    r"\b(Mr|Mrs|Ms|Dr|Prof|Sr|Jr|St|vs|etc|e\.g|i\.e|Fig|Ch|No|Vol|cf|Inc|Ltd|U\.S|U\.K)\.",
    re.I,
)


def split_sentences(text: str) -> list[str]:
    """Split clean prose into sentences without breaking abbreviations, initials, or decimals."""
    protected = ABBREV_PROTECT.sub(lambda m: m.group(1) + "<DOT>", text)
    protected = re.sub(r"\b([A-Z])\.(?=\s+[A-Z])", r"\1<DOT>", protected)
    protected = re.sub(r"(\d)\.(\d)", r"\1<DOT>\2", protected)
    raw_parts = re.split(
        r"(?:(?<=[.!?])|(?<=[.!?][\"'\)\]]))\s+(?=[\"'(\[]?[A-Z0-9])",
        protected,
    )
    out = []
    for part in raw_parts:
        s = part.replace("<DOT>", ".").strip()
        wc = count_words(s)
        if wc >= 2 or (wc == 1 and s.endswith((".", "!", "?"))):
            out.append(s)
    return out


def count_words(text: str) -> int:
    text = normalize_typography(text)
    return len(re.findall(r"[A-Za-z0-9]+(?:'[A-Za-z0-9]+)?", text))


def is_short_signoff(text: str) -> bool:
    return bool(SIGNOFF_RE.match(text) and len(text) <= 45 and count_words(text) <= 6)


# ---------------------------------------------------------------------------
# Audit engine
# ---------------------------------------------------------------------------

@dataclass
class Issue:
    severity: str  # "error" (Tier 1 / structural) | "warn" (Tier 2 / cadence)
    category: str
    line: int
    message: str
    excerpt: str = ""


def empty_stats() -> dict[str, Any]:
    return {
        "words": 0,
        "paragraphs": 0,
        "bullets": 0,
        "headings": 0,
        "sentences": 0,
        "avg_sentence_words": 0.0,
        "sentence_len_stddev": 0.0,
        "em_dashes": 0,
        "em_dashes_per_100w": 0.0,
        "front_transitions": 0,
        "qualifier_leeches": 0,
        "tier2_crutches": 0,
        "nominalizations_per_100w": 0.0,
    }


def audit_document(text: str, mode: str = "report") -> dict[str, Any]:
    cfg = MODE_CONFIG[mode]
    blocks, headings = parse_markdown_prose(text)
    issues: list[Issue] = []

    all_words = sum(count_words(b.clean_text) for b in blocks)
    para_blocks = [b for b in blocks if b.kind == "paragraph"]
    bullet_blocks = [b for b in blocks if b.kind == "bullet"]

    # Audit headings for Tier-1 AI slop (even if headings are the only content)
    for h_ln, h_text in headings:
        h_lex = mask_verbatim_quotes(h_text)
        for pat, label in TIER1_PHRASES:
            for m in re.finditer(pat, h_lex, re.I):
                issues.append(
                    Issue(
                        severity="error",
                        category="ai-slop",
                        line=h_ln,
                        message=f"Heading contains {label}",
                        excerpt=h_text[:95],
                    )
                )

    if all_words == 0:
        st = empty_stats()
        st["headings"] = len(headings)
        errors = [vars(x) for x in issues if x.severity == "error"]
        warnings = [vars(x) for x in issues if x.severity == "warn"]
        status = "FAIL" if errors else ("WARN" if warnings else "CLEAN")
        return {
            "mode": mode,
            "status": status,
            "stats": st,
            "errors": errors,
            "warnings": warnings,
        }

    bot_contrast_count = 0
    tier2_hits = 0
    front_transition_hits = 0
    qualifier_hits = 0
    emdash_total = 0
    exclam_total = 0
    expletive_hits = 0
    nominalization_hits = 0

    # (line, sentence, word_count, block_kind, section_id)
    all_sentences: list[tuple[int, str, int, str, int]] = []

    for b in blocks:
        # Count em-dashes and exclamations on lexical_text (skips untouchables + verbatim quotes)
        em_in_block = b.lexical_text.count("—") + len(re.findall(r"\s--\s", b.lexical_text))
        emdash_total += em_in_block
        if b.kind == "paragraph" and em_in_block >= 2:
            issues.append(
                Issue(
                    severity="warn",
                    category="emdash-cluster",
                    line=b.start_line,
                    message=f"Paragraph has {em_in_block} em-dashes; reserve dashes for rare sharp emphasis (<=1 per paragraph).",
                    excerpt=b.clean_text[:100],
                )
            )

        exclam_total += b.lexical_text.count("!")

        # Tier-1 slop phrases
        for pat, label in TIER1_PHRASES:
            for m in re.finditer(pat, b.lexical_text, re.I):
                issues.append(
                    Issue(
                        severity="error",
                        category="ai-slop",
                        line=b.start_line,
                        message=label,
                        excerpt=b.lexical_text[max(0, m.start() - 25) : m.end() + 35].strip(),
                    )
                )

        # Bot contrast formulas (deduplicate overlapping spans so 1 hit never double-counts)
        matched_spans: list[tuple[int, int]] = []
        for pat, label in BOT_CONTRAST_PATTERNS:
            for m in re.finditer(pat, b.lexical_text, re.I):
                s0, e0 = m.span()
                if any(not (e0 <= s1 or s0 >= e1) for s1, e1 in matched_spans):
                    continue
                matched_spans.append((s0, e0))
                bot_contrast_count += 1
                issues.append(
                    Issue(
                        severity="error" if bot_contrast_count >= 2 else "warn",
                        category="bot-syntax",
                        line=b.start_line,
                        message=label,
                        excerpt=m.group(0)[:100],
                    )
                )

        # Tier-2 crutches
        for pat, label in TIER2_CRUTCHES:
            for m in re.finditer(pat, b.lexical_text, re.I):
                tier2_hits += 1
                issues.append(
                    Issue(
                        severity="warn",
                        category="crutch",
                        line=b.start_line,
                        message=label,
                        excerpt=b.lexical_text[max(0, m.start() - 20) : m.end() + 30].strip(),
                    )
                )

        # Qualifier leeches
        q_matches = list(QUALIFIER_LEECHES_RE.finditer(b.lexical_text))
        qualifier_hits += len(q_matches)
        if len(q_matches) >= 2:
            found = ", ".join(sorted({m.group(0).lower() for m in q_matches}))
            issues.append(
                Issue(
                    severity="warn",
                    category="qualifier-leech",
                    line=b.start_line,
                    message=f"Qualifier cluster ({found}); cut unless exact precision requires it.",
                    excerpt=b.clean_text[:95],
                )
            )

        # Nominalizations
        for m in NOMINALIZATION_RE.finditer(b.lexical_text):
            w = m.group(0).lower()
            if w not in NOMINALIZATION_ALLOW:
                nominalization_hits += 1

        # Wall-of-text check (prose paragraphs only)
        if b.kind == "paragraph":
            pw = count_words(b.clean_text)
            if pw > cfg["max_para_words"]:
                issues.append(
                    Issue(
                        severity="warn",
                        category="wall-of-text",
                        line=b.start_line,
                        message=f"Dense paragraph ({pw} words > {cfg['max_para_words']}w target for {mode} mode); split for visual air.",
                        excerpt=b.clean_text[:90],
                    )
                )

        # Sentence-level analysis (use clean_text for rhythm lengths, lexical_text for transition/expletive checks)
        sents_clean = split_sentences(b.clean_text)
        for s in sents_clean:
            wc = count_words(s)
            all_sentences.append((b.start_line, s, wc, b.kind, b.section_id))
            if wc > cfg["max_sentence_words"]:
                nested = s.count("(") >= 2 or len(re.findall(r"\b(?:which|that)\b", s, re.I)) >= 3
                if nested or wc > cfg["max_sentence_words"] + 15:
                    issues.append(
                        Issue(
                            severity="warn",
                            category="tangled-sentence",
                            line=b.start_line,
                            message=f"Long/tangled sentence ({wc} words); ensure clean base clause + free modifiers or split.",
                            excerpt=s[:100],
                        )
                    )

        for s_lex in split_sentences(b.lexical_text):
            if FRONT_TRANSITIONS_RE.match(s_lex):
                front_transition_hits += 1
                issues.append(
                    Issue(
                        severity="warn",
                        category="front-transition",
                        line=b.start_line,
                        message="Nervous front transition; try deleting it or using a lighter pivot (But/Yet/Still).",
                        excerpt=s_lex[:95],
                    )
                )
            if EXPLETIVE_OPENER_RE.match(s_lex):
                expletive_hits += 1

    # 2. Opening & Closing Checks (skip email greetings and short signoffs)
    opening_candidates = [p for p in para_blocks if not GREETING_RE.match(p.clean_text)][:2]
    for p in opening_candidates:
        if WARMUP_OPENING_RE.search(p.lexical_text):
            issues.append(
                Issue(
                    severity="error",
                    category="weak-opening",
                    line=p.start_line,
                    message="Warmup/meta opening; cut throat-clearing and open at the real subject or answer.",
                    excerpt=p.clean_text[:100],
                )
            )
            break

    non_signoff_paras = [p for p in para_blocks if not is_short_signoff(p.clean_text)]
    if non_signoff_paras:
        last_p = non_signoff_paras[-1]
        if HARD_SUMMARY_CLOSING_RE.search(last_p.lexical_text):
            issues.append(
                Issue(
                    severity="error",
                    category="summary-closing",
                    line=last_p.start_line,
                    message="Pasted-back summary closing ('In conclusion/In summary'); end on a sharper turn or stop when done.",
                    excerpt=last_p.clean_text[:100],
                )
            )
        elif len(non_signoff_paras) >= 3 and SOFT_SUMMARY_CLOSING_RE.search(last_p.lexical_text):
            issues.append(
                Issue(
                    severity="warn",
                    category="summary-closing",
                    line=last_p.start_line,
                    message="Possible summary closing ('Overall,/Ultimately,'); verify the final paragraph adds a real turn instead of recapping.",
                    excerpt=last_p.clean_text[:100],
                )
            )

    # 3. Em-dash & Exclamation Document Density
    em_per_100 = (emdash_total / max(all_words, 1)) * 100.0
    if emdash_total >= 4 and em_per_100 > cfg["max_emdash_per_100w"]:
        issues.append(
            Issue(
                severity="error" if em_per_100 > cfg["max_emdash_per_100w"] * 2.0 else "warn",
                category="emdash-spam",
                line=1,
                message=f"Em-dash overuse: {emdash_total} dashes ({em_per_100:.2f} per 100 words; target <= {cfg['max_emdash_per_100w']}). Swap most for commas, colons, or periods.",
            )
        )

    exclam_per_100 = (exclam_total / max(all_words, 1)) * 100.0
    if mode in ("technical", "report", "essay") and exclam_total >= 3 and exclam_per_100 > 0.5:
        issues.append(
            Issue(
                severity="warn",
                category="exclamation-hype",
                line=1,
                message=f"{exclam_total} exclamation marks in {mode} prose; let facts and verbs carry force.",
            )
        )

    # 4. Bullet-Vomit & Bold-Lead-In Fatigue (unordered bullets only; reset across sections)
    bold_run = 0
    bold_run_start = 0
    prev_section = -1

    def flush_bold_run() -> None:
        nonlocal bold_run
        if bold_run > cfg["max_bold_bullet_run"]:
            issues.append(
                Issue(
                    severity="error" if bold_run >= cfg["max_bold_bullet_run"] + 4 else "warn",
                    category="bullet-vomit",
                    line=bold_run_start,
                    message=f"{bold_run} consecutive '- **Bold:** ...' bullets in one section; convert explanatory sections into real prose paragraphs.",
                )
            )
        bold_run = 0

    for b in blocks:
        if b.section_id != prev_section:
            flush_bold_run()
            prev_section = b.section_id
        if b.kind == "bullet" and b.is_bold_lead_bullet:
            if bold_run == 0:
                bold_run_start = b.start_line
            bold_run += 1
        else:
            flush_bold_run()
    flush_bold_run()

    total_prose_and_bullets = len(para_blocks) + len(bullet_blocks)
    bullet_ratio = len(bullet_blocks) / max(total_prose_and_bullets, 1)
    if total_prose_and_bullets >= 8 and bullet_ratio > cfg["max_bullet_ratio"]:
        issues.append(
            Issue(
                severity="warn",
                category="list-overload",
                line=1,
                message=f"{bullet_ratio*100:.0f}% of body blocks are bullets (target <= {cfg['max_bullet_ratio']*100:.0f}% in {mode} mode); write connected paragraphs instead of list-dumping.",
            )
        )

    # 5. Sentence Rhythm, Flat Runs & Repeated Openers (prose paragraphs only; respect sections)
    para_sentences = [x for x in all_sentences if x[3] == "paragraph"]
    rhythm_pool = para_sentences if len(para_sentences) >= 6 else all_sentences
    sent_lengths = [wc for _, _, wc, _, _ in rhythm_pool]
    avg_sent = statistics.mean(sent_lengths) if sent_lengths else 0.0
    std_sent = statistics.pstdev(sent_lengths) if len(sent_lengths) >= 4 else 0.0

    if len(sent_lengths) >= 8 and std_sent < cfg["min_sentence_std"]:
        issues.append(
            Issue(
                severity="warn",
                category="flat-rhythm",
                line=1,
                message=f"Monotonous sentence rhythm (mean {avg_sent:.1f}w, std dev {std_sent:.1f}w < {cfg['min_sentence_std']}w). Mix short crisp hits with longer cumulative sentences.",
            )
        )

    by_section: dict[int, list[tuple[int, str, int, str, int]]] = {}
    for item in para_sentences:
        by_section.setdefault(item[4], []).append(item)

    for sec_sents in by_section.values():
        i = 0
        while i <= len(sec_sents) - 4:
            window = sec_sents[i : i + 4]
            lens = [w[2] for w in window]
            if max(lens) - min(lens) <= 3 and min(lens) >= 8:
                issues.append(
                    Issue(
                        severity="warn",
                        category="uniform-run",
                        line=window[0][0],
                        message=f"4 consecutive prose sentences of nearly identical length ({lens} words); break the metronome.",
                        excerpt=window[0][1][:85],
                    )
                )
                i += 4
            else:
                i += 1

        i = 0
        while i <= len(sec_sents) - 3:
            openers = []
            for k in range(i, i + 3):
                toks = re.findall(r"[A-Za-z']+", sec_sents[k][1])
                openers.append(toks[0].lower() if toks else "")
            if (
                openers[0]
                and openers[0] not in ("code", "link", "url", "quote", "math")
                and openers[0] == openers[1] == openers[2]
            ):
                issues.append(
                    Issue(
                        severity="warn",
                        category="repeated-opener",
                        line=sec_sents[i][0],
                        message=f"3 consecutive prose sentences start with '{openers[0]}'; vary openings unless deliberate anaphora.",
                        excerpt=sec_sents[i][1][:85],
                    )
                )
                i += 3
            else:
                i += 1

    # 6. Nominalization & Expletive Density (mode-aware)
    nom_per_100 = (nominalization_hits / max(all_words, 1)) * 100.0
    if all_words >= 150 and nom_per_100 > cfg["max_nom_per_100w"]:
        issues.append(
            Issue(
                severity="warn",
                category="nominalization-bloat",
                line=1,
                message=f"High abstract noun density ({nom_per_100:.1f} -tion/-ment/-ity words per 100w > {cfg['max_nom_per_100w']}); turn abstract actions back into active verbs.",
            )
        )

    if len(all_sentences) >= 8 and (expletive_hits / len(all_sentences)) > 0.15:
        issues.append(
            Issue(
                severity="warn",
                category="expletive-openers",
                line=1,
                message=f"{expletive_hits}/{len(all_sentences)} sentences open with 'There is/are' or 'It is important...'; put real actors in the subject slot.",
            )
        )

    errors = [vars(x) for x in issues if x.severity == "error"]
    warnings = [vars(x) for x in issues if x.severity == "warn"]
    status = "FAIL" if errors else ("WARN" if warnings else "CLEAN")

    return {
        "mode": mode,
        "status": status,
        "stats": {
            "words": all_words,
            "paragraphs": len(para_blocks),
            "bullets": len(bullet_blocks),
            "headings": len(headings),
            "sentences": len(all_sentences),
            "avg_sentence_words": round(avg_sent, 1),
            "sentence_len_stddev": round(std_sent, 1),
            "em_dashes": emdash_total,
            "em_dashes_per_100w": round(em_per_100, 2),
            "front_transitions": front_transition_hits,
            "qualifier_leeches": qualifier_hits,
            "tier2_crutches": tier2_hits,
            "nominalizations_per_100w": round(nom_per_100, 2),
        },
        "errors": errors,
        "warnings": warnings,
    }


def format_report(path_label: str, result: dict[str, Any]) -> str:
    st = result["stats"]
    lines = [
        f"PROSE AUDIT [{result['status']}] -- {path_label} (mode: {result['mode']})",
        (
            f"Stats: {st['words']} words | {st['paragraphs']} paras, {st['bullets']} bullets | "
            f"{st['sentences']} sents (avg {st['avg_sentence_words']}w, std {st['sentence_len_stddev']}w) | "
            f"em-dashes: {st['em_dashes']} ({st['em_dashes_per_100w']}/100w)"
        ),
    ]
    if result["errors"]:
        lines.append(f"\nERRORS ({len(result['errors'])}) -- Fix before saving:")
        for e in result["errors"]:
            ex = f' -> "{e["excerpt"]}"' if e["excerpt"] else ""
            lines.append(f"  L{e['line']} [{e['category']}] {e['message']}{ex}")
    if result["warnings"]:
        lines.append(f"\nWARNINGS ({len(result['warnings'])}) -- Review with judgment:")
        for w in result["warnings"]:
            ex = f' -> "{w["excerpt"]}"' if w["excerpt"] else ""
            lines.append(f"  L{w['line']} [{w['category']}] {w['message']}{ex}")
    if not result["errors"] and not result["warnings"]:
        lines.append("\nNo mechanical AI-slop, cadence, or clutter flags detected. Do a quick inner-ear P/N pass and ship.")
    return "\n".join(lines)


def main() -> int:
    # Ensure safe UTF-8 handling on Windows consoles and redirected stdin/stdout/stderr pipes
    for stream in (sys.stdout, sys.stderr, sys.stdin):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass

    parser = argparse.ArgumentParser(
        description="Diagnostic prose auditor for simple-english (zero dependencies)."
    )
    parser.add_argument("file", help="Path to Markdown or text file (use '-' for stdin).")
    parser.add_argument(
        "--mode",
        choices=sorted(MODE_CONFIG.keys()),
        default="report",
        help="Document genre mode controlling cadence and list thresholds (default: report).",
    )
    parser.add_argument("--json", action="store_true", help="Output structured JSON.")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with code 1 on warnings as well as errors.",
    )
    args = parser.parse_args()

    if args.file == "-":
        raw = sys.stdin.read()
        label = "<stdin>"
    else:
        p = Path(args.file)
        if not p.is_file():
            print(f"Error: file not found or not a regular file: {p}", file=sys.stderr)
            return 2
        try:
            raw = p.read_text(encoding="utf-8-sig", errors="replace")
        except OSError as exc:
            print(f"Error: could not read file {p}: {exc}", file=sys.stderr)
            return 2
        label = str(p)

    result = audit_document(raw, mode=args.mode)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(format_report(label, result))

    if result["errors"]:
        return 1
    if args.strict and result["warnings"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
