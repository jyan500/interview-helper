"""Builds a grading brief in the house style (simulation.BRIEF_HOUSE_STYLE, data/reference_briefs/*.md) from its
parts, so every coding-bank brief has the same sections in the same order."""
from __future__ import annotations


def make_brief(slug: str, title: str, testing: str, anchors: list[str], bad: str, good: str, great: str,
               brute: str, optimal: str, edges: str, entry: str, mid: str, senior: str) -> str:
    anchor_lines = "\n".join(f"- {anchor}" for anchor in anchors)
    return f"""# Reference brief — {slug}: "{title}"

## What this question is really testing
{testing}

## Concept anchors (demonstrated capability, not keywords)
{anchor_lines}

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** {bad}
- **Good (3–4):** {good}
- **Great (5):** {great}

## Brute-force approach
{brute}

## Optimal approach
{optimal}

## Edge cases a strong answer handles
{edges}

## Leveling bands
- **Entry:** {entry}
- **Mid:** {mid}
- **Senior:** {senior}
"""
