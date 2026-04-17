#!/usr/bin/env python3

from __future__ import annotations

from dataclasses import dataclass
from html import escape
from pathlib import Path
from textwrap import wrap


OUTPUT_SVG_PATH = Path("charts/journal_hypothesis_groups.svg")
OUTPUT_SUMMARY_PATH = Path("charts/journal_hypothesis_groups_summary.md")

OUTCOME_COLORS = {
    "successful": ("#22c55e", "#166534"),
    "neutral": ("#9ca3af", "#4b5563"),
    "unsuccessful": ("#ef4444", "#991b1b"),
}

GROUP_ORDER = [
    "Prompt & Interpretation",
    "Selector & Aggregation",
    "Search Budget & Scheduling",
    "Verification & Adjudication",
    "Format, Recovery & Hygiene",
    "Specialists & Helpers",
    "Task-Specific Heuristics",
]

GROUP_DESCRIPTIONS = {
    "Prompt & Interpretation": (
        "Experiments that changed how the model reads the problem statement, audits assumptions, "
        "or receives wording-specific guidance."
    ),
    "Selector & Aggregation": (
        "Experiments that changed how multiple attempts, tool evidence, or ambiguity signals were scored, "
        "clustered, or selected into the final answer."
    ),
    "Search Budget & Scheduling": (
        "Experiments that changed the search budget or attempt orchestration, such as early-stop policy, "
        "temperature diversity, challenger waves, timeout budget, or attempt count."
    ),
    "Verification & Adjudication": (
        "Experiments that added extra verification, falsification, or candidate adjudication to break ties "
        "between plausible answer clusters."
    ),
    "Format, Recovery & Hygiene": (
        "Experiments that tried to recover from execution failures, malformed outputs, contradictory finals, "
        "or polluted tool context, including retry and clipping paths."
    ),
    "Specialists & Helpers": (
        "Experiments that reserved specialist attempts, added skill catalogs or helper libraries, or changed "
        "the control flow that forces exact-tool checks inside those specialist attempts."
    ),
    "Task-Specific Heuristics": (
        "Narrow deterministic shortcuts aimed at a specific puzzle pattern rather than the general solver."
    ),
}


@dataclass(frozen=True)
class Hypothesis:
    label: str
    commit: str
    group: str
    outcome: str
    note: str


HYPOTHESES = [
    Hypothesis(
        label="initial_run",
        commit="initial_run",
        group="Prompt & Interpretation",
        outcome="successful",
        note="Added explicit constraint extraction and assumption-audit steps to the system prompt.",
    ),
    Hypothesis(
        label="mar31 a19eb28",
        commit="a19eb28",
        group="Prompt & Interpretation",
        outcome="neutral",
        note="Tried prompt-family diversification plus a slightly higher early-stop threshold.",
    ),
    Hypothesis(
        label="mar31 fa9a09f",
        commit="fa9a09f",
        group="Prompt & Interpretation",
        outcome="neutral",
        note="Used a tighter shared assumption-audit prompt for every attempt.",
    ),
    Hypothesis(
        label="mar31 ac1be8c",
        commit="ac1be8c",
        group="Prompt & Interpretation",
        outcome="unsuccessful",
        note="Added a global prompt reminder about leading-zero conventions.",
    ),
    Hypothesis(
        label="mar31 c896e64",
        commit="c896e64",
        group="Prompt & Interpretation",
        outcome="unsuccessful",
        note="Added narrow caution text for the digit-grid and line-concurrency wording traps.",
    ),
    Hypothesis(
        label="mar31 3c53723",
        commit="3c53723",
        group="Selector & Aggregation",
        outcome="successful",
        note="Added a selector fallback that improved answer aggregation.",
    ),
    Hypothesis(
        label="mar31 ebacc23",
        commit="ebacc23",
        group="Selector & Aggregation",
        outcome="neutral",
        note="Added a clean-verified bonus and zero-Python penalty into cluster scoring.",
    ),
    Hypothesis(
        label="mar31 e49e8ac",
        commit="e49e8ac",
        group="Selector & Aggregation",
        outcome="unsuccessful",
        note="Used replay-screened fallback to replace an error-tainted winner with a steadier challenger.",
    ),
    Hypothesis(
        label="mar31 3aaa597",
        commit="3aaa597",
        group="Selector & Aggregation",
        outcome="unsuccessful",
        note="Tried a narrower selector override for shallow or errorful winner clusters.",
    ),
    Hypothesis(
        label="mar31 d0ecef1",
        commit="d0ecef1",
        group="Search Budget & Scheduling",
        outcome="neutral",
        note="Made early stop stricter by requiring verified consensus.",
    ),
    Hypothesis(
        label="mar31 f69b4ac",
        commit="f69b4ac",
        group="Search Budget & Scheduling",
        outcome="unsuccessful",
        note="Cycled temperatures across attempts to increase decoding diversity.",
    ),
    Hypothesis(
        label="mar31 001cbfe",
        commit="001cbfe",
        group="Search Budget & Scheduling",
        outcome="unsuccessful",
        note="Split the schedule into standard attempts followed by challenger attempts.",
    ),
    Hypothesis(
        label="mar31 13b0601",
        commit="13b0601",
        group="Search Budget & Scheduling",
        outcome="unsuccessful",
        note="Increased ordinary attempts from 8 to 10 and raised the early-stop threshold.",
    ),
    Hypothesis(
        label="mar31 0e62036",
        commit="0e62036",
        group="Verification & Adjudication",
        outcome="neutral",
        note="Forced one verification turn before accepting a zero-Python final answer.",
    ),
    Hypothesis(
        label="mar31 8457d27",
        commit="8457d27",
        group="Verification & Adjudication",
        outcome="neutral",
        note="Forced a second falsification-oriented check for answers reached with fewer than two Python calls.",
    ),
    Hypothesis(
        label="mar31 2d80db6",
        commit="2d80db6",
        group="Format, Recovery & Hygiene",
        outcome="successful",
        note="Retried once when the model produced a boxed final that was not a valid integer.",
    ),
    Hypothesis(
        label="mar31 87b73db",
        commit="87b73db",
        group="Format, Recovery & Hygiene",
        outcome="unsuccessful",
        note="Prompted once for a proper boxed final when analysis mentioned an answer-like integer.",
    ),
    Hypothesis(
        label="mar31 ed2f6d1",
        commit="ed2f6d1",
        group="Format, Recovery & Hygiene",
        outcome="unsuccessful",
        note="Injected a timeout-recovery prompt after the first Python timeout in an attempt.",
    ),
    Hypothesis(
        label="mar31 172e798",
        commit="172e798",
        group="Format, Recovery & Hygiene",
        outcome="unsuccessful",
        note="Let early stop allow one extra assistant turn immediately after Python output.",
    ),
    Hypothesis(
        label="mar31 48bfa15",
        commit="48bfa15",
        group="Task-Specific Heuristics",
        outcome="neutral",
        note="Added a deterministic fallback for the digit-grid counting pattern.",
    ),
    Hypothesis(
        label="mar31 4ac0c5a",
        commit="4ac0c5a",
        group="Prompt & Interpretation",
        outcome="unsuccessful",
        note="Added a generation-side prompt reminder to verify formulas on a small brute-force case before extrapolating.",
    ),
    Hypothesis(
        label="mar31 671a1c0",
        commit="671a1c0",
        group="Format, Recovery & Hygiene",
        outcome="unsuccessful",
        note="Clipped oversized Python outputs before feeding them back into the conversation.",
    ),
    Hypothesis(
        label="mar31 7b627e3",
        commit="7b627e3",
        group="Selector & Aggregation",
        outcome="unsuccessful",
        note="Let answer selection harvest short answer-like integers from Python output as partial tool-side evidence.",
    ),
    Hypothesis(
        label="mar31 2fb4fbb",
        commit="2fb4fbb",
        group="Format, Recovery & Hygiene",
        outcome="unsuccessful",
        note="Added passive recovery for composite targets like m+n or m+n+p when prose already contained the needed values.",
    ),
    Hypothesis(
        label="mar31 447f4e2",
        commit="447f4e2",
        group="Verification & Adjudication",
        outcome="unsuccessful",
        note="Added a low-temperature verifier that woke up when the top answer clusters were close and plausible.",
    ),
    Hypothesis(
        label="mar31 285df5e",
        commit="285df5e",
        group="Verification & Adjudication",
        outcome="unsuccessful",
        note="Launched two extra candidate-conditioned adjudicator attempts when first-wave top clusters were close.",
    ),
    Hypothesis(
        label="mar31 abbab3f",
        commit="abbab3f",
        group="Prompt & Interpretation",
        outcome="unsuccessful",
        note="Prompted attempts that self-reported ambiguity or underdetermination to test the standard well-posed reading before finalizing.",
    ),
    Hypothesis(
        label="mar31 1ff4d46",
        commit="1ff4d46",
        group="Selector & Aggregation",
        outcome="unsuccessful",
        note="Moved ambiguity detection into the selector so self-reported underdetermined winners could lose to steadier alternatives.",
    ),
    Hypothesis(
        label="mar31 bc8fa2e",
        commit="bc8fa2e",
        group="Search Budget & Scheduling",
        outcome="unsuccessful",
        note="Raised the Python execution timeout from 6 seconds to 8 seconds.",
    ),
    Hypothesis(
        label="mar31 bfc3c68",
        commit="bfc3c68",
        group="Selector & Aggregation",
        outcome="unsuccessful",
        note="Added a narrow selector fallback that let a fully untainted 2-vote challenger override a mixed-support winner.",
    ),
    Hypothesis(
        label="mar31 7166f0c",
        commit="7166f0c",
        group="Selector & Aggregation",
        outcome="unsuccessful",
        note="Tightened the inherited zero-Python override so a challenger had to match or beat the winner on average confidence per vote.",
    ),
    Hypothesis(
        label="mar31 09a3028",
        commit="09a3028",
        group="Format, Recovery & Hygiene",
        outcome="unsuccessful",
        note="Added a contradictory-final retry for explicit integer-coercion or competing leading-zero count situations.",
    ),
    Hypothesis(
        label="mar31 332d3b9",
        commit="332d3b9",
        group="Format, Recovery & Hygiene",
        outcome="unsuccessful",
        note="Narrowed the contradictory-final retry to competing computed counts and gave repair attempts a short runway.",
    ),
    Hypothesis(
        label="mar31 0763117",
        commit="0763117",
        group="Selector & Aggregation",
        outcome="unsuccessful",
        note="Replaced the hard zero-Python override with a smooth zero-Python penalty inside answer ranking.",
    ),
    Hypothesis(
        label="mar31 c6573ed",
        commit="c6573ed",
        group="Format, Recovery & Hygiene",
        outcome="unsuccessful",
        note="Added a narrow recovery rule for blank counting attempts when clean Python and the assistant's last stated count agreed.",
    ),
    Hypothesis(
        label="mar31 b1d46ff",
        commit="b1d46ff",
        group="Selector & Aggregation",
        outcome="unsuccessful",
        note="Filtered the selector so attempts with more than 9 Python errors could not vote unless no candidates remained.",
    ),
    Hypothesis(
        label="mar31 e3f4b90",
        commit="e3f4b90",
        group="Selector & Aggregation",
        outcome="unsuccessful",
        note="Kept the noisy-attempt filter, removed the late zero-Python fallback, and folded a direct zero-Python penalty into the main selector score.",
    ),
    Hypothesis(
        label="mar31 ac67e5f",
        commit="ac67e5f",
        group="Search Budget & Scheduling",
        outcome="unsuccessful",
        note="Added a second wave of two normal attempts when the first wave produced a singleton top cluster and enough time remained.",
    ),
    Hypothesis(
        label="mar31 045aa2e",
        commit="045aa2e",
        group="Selector & Aggregation",
        outcome="unsuccessful",
        note="Added a guarded singleton-cluster fallback that could switch from an errorful winner to a much shorter Python-backed alternative.",
    ),
    Hypothesis(
        label="mar31 6e9f7dc",
        commit="6e9f7dc",
        group="Specialists & Helpers",
        outcome="unsuccessful",
        note="Replaced force-injected domain skill prompts with an on-demand skill catalog attempts could request explicitly.",
    ),
    Hypothesis(
        label="mar31 e391ebb",
        commit="e391ebb",
        group="Specialists & Helpers",
        outcome="unsuccessful",
        note="Added hard-coded counting and geometry domain skills to the last two specialist attempts only.",
    ),
    Hypothesis(
        label="mar31 3823292",
        commit="3823292",
        group="Specialists & Helpers",
        outcome="neutral",
        note="Forced specialist attempts to pause after their first reply and produce an explicit branch audit before continuing.",
    ),
    Hypothesis(
        label="mar31 1f4b03d",
        commit="1f4b03d",
        group="Specialists & Helpers",
        outcome="unsuccessful",
        note="Blocked specialist attempts from finalizing on their very first response so the branch audit would always happen.",
    ),
    Hypothesis(
        label="mar31 f1b855e",
        commit="f1b855e",
        group="Specialists & Helpers",
        outcome="unsuccessful",
        note="Preloaded a small exact-helper library into every sandbox and advertised those helpers globally in the prompts.",
    ),
    Hypothesis(
        label="mar31 1ddf805",
        commit="1ddf805",
        group="Specialists & Helpers",
        outcome="unsuccessful",
        note="Removed the global helper catalog and instead injected one targeted helper hint after shallow behavior on matching tasks.",
    ),
    Hypothesis(
        label="mar31 d5201fc",
        commit="d5201fc",
        group="Specialists & Helpers",
        outcome="unsuccessful",
        note="Moved helper guidance into only the last two specialist attempts on matching task families.",
    ),
    Hypothesis(
        label="mar31 ca57c51",
        commit="ca57c51",
        group="Specialists & Helpers",
        outcome="neutral",
        note="Forced specialist attempts to perform one explicit helper-backed Python check before they could stay textual or finalize.",
    ),
    Hypothesis(
        label="mar31 d01e58c",
        commit="d01e58c",
        group="Specialists & Helpers",
        outcome="unsuccessful",
        note="Gave helper specialists a short protected runway after the helper follow-up or after helper use.",
    ),
    Hypothesis(
        label="mar31 eca4302",
        commit="eca4302",
        group="Specialists & Helpers",
        outcome="unsuccessful",
        note="Narrowed helper specialists to the line-concurrency family and made them compare the two multiplicity mappings explicitly.",
    ),
    Hypothesis(
        label="mar31 4bb694c",
        commit="4bb694c",
        group="Specialists & Helpers",
        outcome="neutral",
        note="Added line-only helper-specialist control flow that forced the alternate mapping check and recovered the latest helper-backed integer when no explicit final appeared.",
    ),
    Hypothesis(
        label="mar31 83b9624",
        commit="83b9624",
        group="Specialists & Helpers",
        outcome="unsuccessful",
        note="Extended the ambiguity-specialist helper control flow to the digit-grid family with convention comparison and recovery.",
    ),
    Hypothesis(
        label="mar31 1c0bac3",
        commit="1c0bac3",
        group="Specialists & Helpers",
        outcome="unsuccessful",
        note="Fixed grid-specialist plumbing so one helper call could recognize both conventions, parse labeled outputs, and preserve repeated unrestricted tails.",
    ),
    Hypothesis(
        label="mar31 76ad91d",
        commit="76ad91d",
        group="Specialists & Helpers",
        outcome="unsuccessful",
        note="Fixed the grid recovery crash and reran the helper-specialist branch cleanly, exposing an unlabeled pair-order parsing issue.",
    ),
    Hypothesis(
        label="mar31 513a686",
        commit="513a686",
        group="Specialists & Helpers",
        outcome="unsuccessful",
        note="Used the last two attempts as scaling-check specialists for large-parameter counting problems with a protected runway.",
    ),
]


def svg_rect(x: float, y: float, width: float, height: float, **attrs: object) -> str:
    attr_text = " ".join(f'{key.replace("_", "-")}="{escape(str(value))}"' for key, value in attrs.items())
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{width:.2f}" height="{height:.2f}" {attr_text} />'


def svg_line(x1: float, y1: float, x2: float, y2: float, **attrs: object) -> str:
    attr_text = " ".join(f'{key.replace("_", "-")}="{escape(str(value))}"' for key, value in attrs.items())
    return f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" {attr_text} />'


def svg_text(x: float, y: float, text: str, **attrs: object) -> str:
    attr_text = " ".join(f'{key.replace("_", "-")}="{escape(str(value))}"' for key, value in attrs.items())
    return f'<text x="{x:.2f}" y="{y:.2f}" {attr_text}>{escape(text)}</text>'


def svg_multiline_text(x: float, y: float, lines: list[str], line_height: float = 18.0, **attrs: object) -> str:
    attr_text = " ".join(f'{key.replace("_", "-")}="{escape(str(value))}"' for key, value in attrs.items())
    pieces = [f'<text x="{x:.2f}" y="{y:.2f}" {attr_text}>']
    for index, line in enumerate(lines):
        dy = "0" if index == 0 else f"{line_height:.2f}"
        pieces.append(f'<tspan x="{x:.2f}" dy="{dy}">{escape(line)}</tspan>')
    pieces.append("</text>")
    return "".join(pieces)


def y_position(value: int, maximum: int, top: float, height: float) -> float:
    if maximum <= 0:
        return top + height
    return top + height - (value / maximum) * height


def build_group_counts() -> dict[str, dict[str, int]]:
    counts = {
        group: {"successful": 0, "neutral": 0, "unsuccessful": 0}
        for group in GROUP_ORDER
    }
    for hypothesis in HYPOTHESES:
        counts[hypothesis.group][hypothesis.outcome] += 1
    return counts


def build_chart() -> str:
    counts = build_group_counts()
    totals = {group: sum(outcome_counts.values()) for group, outcome_counts in counts.items()}
    max_total = max(totals.values())

    width = 1480
    height = 860
    left = 110.0
    right = 40.0
    top = 100.0
    bottom = 210.0
    plot_width = width - left - right
    plot_height = height - top - bottom
    bar_width = 140.0
    gap = (plot_width - bar_width * len(GROUP_ORDER)) / max(1, len(GROUP_ORDER) - 1)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        '<title id="title">Journal hypothesis groups</title>',
        '<desc id="desc">Stacked bar chart showing how many journal hypotheses fell into each group, split by successful, neutral, and unsuccessful outcomes.</desc>',
        f'<rect width="{width}" height="{height}" fill="#ffffff" />',
    ]

    for tick in range(0, max_total + 1):
        y = y_position(tick, max_total, top, plot_height)
        parts.append(svg_line(left, y, width - right, y, stroke="#e5e7eb", stroke_width="1"))
        parts.append(
            svg_text(
                left - 16,
                y + 5,
                str(tick),
                fill="#374151",
                font_size="24",
                text_anchor="end",
                font_family="Arial, sans-serif",
            )
        )

    parts.append(svg_line(left, top, left, height - bottom, stroke="#111827", stroke_width="1.2"))
    parts.append(svg_line(left, height - bottom, width - right, height - bottom, stroke="#111827", stroke_width="1.2"))

    for index, group in enumerate(GROUP_ORDER):
        x = left + index * (bar_width + gap)
        running_count = 0
        for outcome in ["successful", "neutral", "unsuccessful"]:
            count = counts[group][outcome]
            if count == 0:
                continue
            color, text_color = OUTCOME_COLORS[outcome]
            y_top = y_position(running_count + count, max_total, top, plot_height)
            y_bottom = y_position(running_count, max_total, top, plot_height)
            rect_height = y_bottom - y_top
            parts.append(
                svg_rect(
                    x,
                    y_top,
                    bar_width,
                    rect_height,
                    fill=color,
                    stroke="#ffffff",
                    stroke_width="2",
                )
            )
            if rect_height >= 30:
                parts.append(
                    svg_text(
                        x + bar_width / 2,
                        y_top + rect_height / 2 + 6,
                        str(count),
                        fill="#ffffff" if outcome != "neutral" else text_color,
                        font_size="24",
                        font_weight="700",
                        text_anchor="middle",
                        font_family="Arial, sans-serif",
                    )
                )
            running_count += count

        parts.append(
            svg_text(
                x + bar_width / 2,
                y_position(totals[group], max_total, top, plot_height) - 12,
                str(totals[group]),
                fill="#111827",
                font_size="24",
                font_weight="700",
                text_anchor="middle",
                font_family="Arial, sans-serif",
            )
        )
        label_lines = wrap(group, width=16)
        parts.append(
            svg_multiline_text(
                x + bar_width / 2,
                height - bottom + 34,
                label_lines,
                fill="#111827",
                font_size="22",
                text_anchor="middle",
                font_family="Arial, sans-serif",
            )
        )

    parts.append(
        svg_text(
            width / 2,
            50,
            "Hypothesis Groups From JOURNAL.md",
            fill="#111827",
            font_size="34",
            font_weight="700",
            text_anchor="middle",
            font_family="Arial, sans-serif",
        )
    )
    parts.append(
        svg_text(
            width / 2,
            82,
            f"{len(HYPOTHESES)} experiments grouped by intervention type; stacked colors show quality impact",
            fill="#6b7280",
            font_size="24",
            text_anchor="middle",
            font_family="Arial, sans-serif",
        )
    )
    parts.append(
        svg_text(
            width / 2,
            height - 36,
            "Group name",
            fill="#111827",
            font_size="30",
            text_anchor="middle",
            font_family="Arial, sans-serif",
        )
    )
    parts.append(
        svg_text(
            32,
            height / 2,
            "Tested hypotheses",
            fill="#111827",
            font_size="30",
            text_anchor="middle",
            font_family="Arial, sans-serif",
            transform=f"rotate(-90 32 {height / 2:.2f})",
        )
    )

    legend_x = width - 320
    legend_y = 118
    parts.append(svg_rect(legend_x, legend_y, 252, 126, fill="#ffffff", stroke="#d1d5db", stroke_width="1.2", rx="8"))
    for index, outcome in enumerate(["successful", "neutral", "unsuccessful"]):
        color, _ = OUTCOME_COLORS[outcome]
        row_y = legend_y + 24 + index * 32
        parts.append(svg_rect(legend_x + 16, row_y - 14, 18, 18, fill=color, stroke="none"))
        parts.append(
            svg_text(
                legend_x + 46,
                row_y,
                outcome.title(),
                fill="#111827",
                font_size="22",
                font_family="Arial, sans-serif",
            )
        )

    parts.append("</svg>")
    return "\n".join(parts)


def build_summary() -> str:
    counts = build_group_counts()
    lines = ["# Hypothesis Groups", ""]
    for group in GROUP_ORDER:
        outcome_counts = counts[group]
        total = sum(outcome_counts.values())
        lines.append(f"## {group}")
        lines.append("")
        lines.append(GROUP_DESCRIPTIONS[group])
        lines.append("")
        lines.append(
            f"- Total hypotheses: {total}"
        )
        lines.append(
            f"- Outcomes: successful={outcome_counts['successful']}, neutral={outcome_counts['neutral']}, unsuccessful={outcome_counts['unsuccessful']}"
        )
        lines.append("- Included experiments:")
        for hypothesis in HYPOTHESES:
            if hypothesis.group != group:
                continue
            lines.append(f"  - `{hypothesis.commit}`: {hypothesis.note}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    OUTPUT_SVG_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_SVG_PATH.write_text(build_chart(), encoding="utf-8")
    OUTPUT_SUMMARY_PATH.write_text(build_summary(), encoding="utf-8")
    print(f"Wrote {OUTPUT_SVG_PATH}")
    print(f"Wrote {OUTPUT_SUMMARY_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
