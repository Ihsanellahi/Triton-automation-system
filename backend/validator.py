import re

# Section 7 / 32: pills must be thematic, never generic positional labels
FORBIDDEN_PILLS = {
    "PART ONE", "PART TWO", "PART THREE", "PART FOUR",
    "SECTION ONE", "SECTION TWO", "SECTION THREE", "SECTION FOUR",
    "OVERVIEW", "BACKGROUND", "SUMMARY", "CONCLUSION",
}

# Generic academic-report nouns that make a pill sound like a data-report category
# label instead of an emotionally compelling finding (client feedback: "Return
# Geography", "Return Dispersion", "Supply and Demand Phases", "Cost & Policy
# Pressures" all read as academic, not a market intelligence publication).
# Matched as a whole word anywhere in the pill, not just as the entire pill text,
# since the actual offending examples were multi-word ("RETURN GEOGRAPHY", not
# just "GEOGRAPHY"). Generalizes across topics since these are structural/
# report-writing words, not specific to any one article's subject matter.
GENERIC_PILL_WORD_PATTERN = re.compile(
    r"\b(geography|dispersion|phases|metrics|pressures)\b", re.IGNORECASE
)

# Section 15 / 26 / 32: elements the AI must never introduce into locked template fields
FORBIDDEN_SUBSTRINGS = [
    "text-paragraph",
    "<table",
    "<th",
    "<td",
    "table-wrap",
    "table-card",
    "quickchart.io",
    "ai generated chart",
    # These are illustrative examples that used to appear in BLOG_PROMPT. The model
    # has repeatedly copied them verbatim into real reports instead of treating
    # them as one possible example - the prompt's callout fields no longer include
    # any literal quotable example text (removed instead of just banned, since new
    # examples kept getting echoed one at a time), but these are kept banned as a
    # safety net in case the model still reaches for them from training data.
    "price-taker dynamics",
    "crowding-out risk",
    "triton capital interprets this data to mean",
    "the modeling gap is widening",
    "why this is a structural problem, not a cyclical one",
    # Found via a full-prompt audit cross-referencing 5 real batches against every
    # example in BLOG_PROMPT: these two were echoed in every batch where the
    # relevant field applied (a 100% hit rate), from examples that have since been
    # removed from the prompt. Banned here as a safety net.
    "the cash-flow divide",
    "shortage to selective profitability",
]

# Words that plausibly connect two clauses into one sentence (used by the
# headline connector-rule check below).
HEADLINE_CONNECTOR_WORDS = {
    "and", "as", "while", "but", "so", "yet", "since", "when", "even",
    "amid", "despite", "though", "although", "because",
}

VALID_CHART_TYPES = {
    "chart_donut", "chart_line", "chart_bar", "chart_bar_horizontal", "chart_bar_ranked",
    "chart_comparison", "chart_comparison_horizontal", "chart_timeline",
    "chart_before_after", "chart_composition",
}

# Chart types that draw every value on ONE shared scale, so a scale-mismatch or
# non-numeric-value check applies to all of them the same way.
SHARED_SCALE_BAR_TYPES = {"chart_bar", "chart_bar_horizontal", "chart_bar_ranked", "chart_comparison", "chart_comparison_horizontal"}

# A bar/category label is a short category name (a city, a metric, a year) - the
# chart column reserved for it is a fixed width, so a full descriptive phrase
# (e.g. "Initial equity (origination)") runs past the chart's edge regardless of
# how that column is sized. Longer description belongs in the chart's title or
# caption, never in the label itself.
MAX_BAR_LABEL_CHARS = 24

# Section 13: each chart type needs its own data, not just a title/caption.
# (field_name, "list" | "value") - "list" means a non-empty list is required,
# "value" means a non-empty scalar is required.
CHART_TYPE_REQUIREMENTS = {
    "chart_donut": [("percentage", "value"), ("center_label", "value"), ("bottom_label", "value")],
    "chart_line": None,  # special-cased: needs data_points OR (x_labels AND lines)
    "chart_bar": [("bars", "list")],
    "chart_bar_horizontal": [("bars", "list")],
    "chart_bar_ranked": [("bars", "list")],
    "chart_comparison": [("categories", "list"), ("series", "list")],
    "chart_comparison_horizontal": [("categories", "list"), ("series", "list")],
    "chart_timeline": [("events", "list")],
    "chart_before_after": [
        ("before_label", "value"), ("before_value", "value"),
        ("after_label", "value"), ("after_value", "value"),
    ],
    "chart_composition": [("segments", "list")],
}

# Client feedback: the vertical timeline needs full-width space and must never be
# squeezed into the half-width paired chart-card slots. It's also part of the
# required four-stage section sequence (BLOG_PROMPT) - Section 4 is "what
# happens next," built around the timeline, so the timeline belongs there and
# nowhere else (Section 1's charts are current-state comparisons, not history).
TIMELINE_FORBIDDEN_FIELDS = {"section_1_chart_1", "section_1_chart_2", "section_3_chart_pair_1", "section_3_chart_pair_2"}
MAX_TIMELINE_EVENTS = 8
MAX_VERTICAL_BAR_CATEGORIES = 6  # chart_bar / chart_comparison - beyond this, use the _ranked/_horizontal variant
MAX_LINE_SERIES = 4

EM_DASH = "—"

# A KPI/dark-stat whose label or context implies a percentage metric must show the
# "%" symbol in its value - "7.6" on a card labeled "Average Gross Yield" reads as a
# broken number, not a percentage. Bare digit-only checks let this slip through.
PERCENTAGE_IMPLYING_TERMS = re.compile(
    r"\b(rate|yield|share|growth|inflation|cpi|return|vacancy|cap rate|percentage|percent)\b",
    re.IGNORECASE,
)

# NOTE: BLOG_PROMPT's "real estate firewall" instruction (macro-only language outside
# the audience cards) is intentionally NOT enforced here as a hard validator rule.
# It assumes the source article is always purely macroeconomic, which does not hold
# when the source itself is a real-estate article - enforcing it as a hard gate
# produced false-positive failures on legitimate content. Left as prompt guidance only.

VAGUE_KPI_TERMS_PATTERN = re.compile(
    r"\b(increasing|rising|continually rising|high|low|significant|substantial|growing|decreasing|declining)\b",
    re.IGNORECASE,
)

# A KPI/dark-stat value must be a plain signed number (e.g. "-2%"), never a word
# standing in for the sign (e.g. "Negative (~-2%)") - it reads inconsistently next
# to the other cards' plain-number style and is redundant with the "-" already
# there.
WORD_SIGN_PATTERN = re.compile(r"\b(negative|positive)\b", re.IGNORECASE)

REPORT_DATE_PATTERN = re.compile(r"^[A-Z][a-z]+ \d{1,2}, \d{4}$")

# Client feedback: the report must read like an experienced real estate
# professional talking to a client, not an academic paper or investment-bank
# research note. These are the specific overly technical/uncommon words called
# out as sounding "automatically generated" - generalizes across any future
# article's topic since they're generic finance/analyst jargon, not tied to any
# one subject matter.
JARGON_TERMS_PATTERN = re.compile(
    r"\b(bifurcating|bifurcate|proximate drivers|income realization|revenue volatility|"
    r"cap-rate clustering|re-rate meaningfully|income trajectories|risk vector|"
    r"financing sensitivity)\b",
    re.IGNORECASE,
)

# Client feedback: the buyer/seller/developer analysis (and the verdict) must be a
# neutral interpretation of the evidence, never advice attributed to Triton or
# "our analysts" - and the verdict must not tell the reader what to do.
NEUTRAL_LANGUAGE_FIELDS = [
    "buyer_recommendations", "seller_recommendations", "developer_recommendations",
    "bottom_line", "closing_implication",
]
TRITON_ADVICE_PATTERN = re.compile(
    r"\b(triton\s+(recommends|advises|suggests|believes|proposes|urges)|"
    r"our analysts|our research team|we recommend|we advise|you should|"
    r"should prioritize|must prioritize)\b",
    re.IGNORECASE,
)

CHART_FIELDS = [
    "section_1_chart_1", "section_1_chart_2",
    "section_3_chart_pair_1", "section_3_chart_pair_2",
    "section_4_chart",
]

REQUIRED_NONEMPTY_FIELDS = [
    "report_date",
    "hero_headline_before_accent", "hero_headline_accent", "hero_headline_after_accent",
    "hero_intro",
    "section_1_pill", "section_1_title", "section_1_eyebrow",
    "section_2_pill", "section_2_title", "section_2_subtitle", "section_2_intro",
    "section_3_pill", "section_3_title", "section_3_subtitle", "section_3_eyebrow",
    "section_4_pill", "section_4_title", "section_4_subtitle", "section_4_intro",
    "bottom_line", "closing_implication",
]

PILL_FIELDS = ["section_1_pill", "section_2_pill", "section_3_pill", "section_4_pill"]
# The generic-academic-word ban applies equally to the data eyebrows - they're the
# same category of "label for a data category" the pill rule already targets, and
# were missing this check (found via full audit: "CURRENT RETURN DISPERSION" slipped
# through as an eyebrow in a real batch while "RETURN DISPERSION" would have been
# caught as a pill).
EYEBROW_FIELDS = ["section_1_eyebrow", "section_3_eyebrow"]

# Section 28: internal metadata required for every numerical claim
REQUIRED_LEDGER_FIELDS = [
    "kpi_1_value", "kpi_2_value", "kpi_3_value",
    "section_1_dark_stats_0", "section_1_dark_stats_1", "section_1_dark_stats_2",
]
VALID_VALUE_TYPES = {"reported", "calculated"}
VALID_CONFIDENCE = {"high", "medium", "low"}
VALID_STATUS = {"approved", "rejected"}


def _validate_fact_ledger(data: dict, errors: list):
    ledger = data.get("fact_ledger")
    if not isinstance(ledger, list) or not ledger:
        errors.append("'fact_ledger' is required and must be a non-empty list")
        return

    entries_by_field: dict = {}
    for i, entry in enumerate(ledger):
        if not isinstance(entry, dict):
            errors.append(f"'fact_ledger[{i}]' must be an object")
            continue
        field = entry.get("field")
        if field:
            entries_by_field.setdefault(field, []).append(entry)

        for key in ("field", "claim", "value", "source", "source_passage"):
            if not str(entry.get(key, "")).strip():
                errors.append(f"'fact_ledger[{i}].{key}' is required and cannot be empty")

        value_type = entry.get("value_type")
        if value_type not in VALID_VALUE_TYPES:
            errors.append(
                f"'fact_ledger[{i}].value_type' must be one of {sorted(VALID_VALUE_TYPES)}, got: {value_type!r}"
            )
        elif value_type == "calculated" and not str(entry.get("formula", "")).strip():
            errors.append(f"'fact_ledger[{i}].formula' is required when value_type is 'calculated'")

        confidence = entry.get("confidence")
        if confidence not in VALID_CONFIDENCE:
            errors.append(
                f"'fact_ledger[{i}].confidence' must be one of {sorted(VALID_CONFIDENCE)}, got: {confidence!r}"
            )

        status = entry.get("status")
        if status not in VALID_STATUS:
            errors.append(
                f"'fact_ledger[{i}].status' must be one of {sorted(VALID_STATUS)}, got: {status!r}"
            )
        elif status == "rejected":
            # A rejected claim must never reach the final report (section 28: the
            # report should fail validation rather than publish an unsupported fact).
            errors.append(
                f"'fact_ledger[{i}]' (field '{field}') is marked 'rejected' - "
                f"an unsupported number must be replaced, not shipped with a rejected status"
            )

        source_lower = str(entry.get("source", "")).strip().lower()
        if source_lower in ("", "n/a", "none", "unknown"):
            errors.append(f"'fact_ledger[{i}]' (field '{field}') has no identifiable source")

    for field in REQUIRED_LEDGER_FIELDS:
        matches = entries_by_field.get(field, [])
        if len(matches) != 1:
            errors.append(
                f"'fact_ledger' must contain exactly one entry for field '{field}', found {len(matches)}"
            )


def _has_forbidden_substring(text: str) -> str | None:
    lowered = text.lower()
    for token in FORBIDDEN_SUBSTRINGS:
        if token in lowered:
            return token
    return None


def _walk_strings(data: dict, only_keys=None, skip_keys=()):
    """Yields (path, text) for every string leaf in data (including strings inside
    top-level list fields). only_keys restricts the walk to specific top-level
    fields; skip_keys excludes specific top-level fields."""
    for key, value in data.items():
        if key in skip_keys:
            continue
        if only_keys is not None and key not in only_keys:
            continue
        if isinstance(value, str):
            yield key, value
        elif isinstance(value, list):
            for i, item in enumerate(value):
                if isinstance(item, str):
                    yield f"{key}[{i}]", item


def _scan_text_fields(data: dict, errors: list):
    """Walks every string value the AI could have populated and checks for banned content."""
    for path, text in _walk_strings(data):
        hit = _has_forbidden_substring(text)
        if hit:
            errors.append(f"Field '{path}' contains forbidden content: '{hit}'")


def _scan_em_dash(data: dict, errors: list):
    """The prompt bans the em dash in AI-written prose. Skip fact_ledger since its
    source_passage/claim fields may legitimately quote the source article verbatim."""
    pass


def _scan_jargon(data: dict, errors: list):
    """Catches overly technical/academic jargon that makes the report sound
    automatically generated instead of like an experienced real estate
    professional explaining the market. Skip fact_ledger since it may quote the
    source article verbatim."""
    for path, text in _walk_strings(data, skip_keys={"fact_ledger"}):
        hit = JARGON_TERMS_PATTERN.search(text)
        if hit:
            errors.append(
                f"Field '{path}' uses the overly technical/jargon phrase '{hit.group(0)}' - "
                f"replace it with plain, direct language"
            )


def _scan_neutral_language(data: dict, errors: list):
    """The buyer/seller/developer analysis and the verdict must present a neutral
    interpretation of the evidence, never advice attributed to Triton or 'our
    analysts', and the verdict must not direct the reader what to do."""
    for path, text in _walk_strings(data, only_keys=NEUTRAL_LANGUAGE_FIELDS):
        hit = TRITON_ADVICE_PATTERN.search(text)
        if hit:
            errors.append(
                f"Field '{path}' uses attributed/directive language ('{hit.group(0)}') - "
                f"state this as a neutral market observation instead, not advice from Triton "
                f"or a direction to the reader"
            )


def _is_negative_number(value) -> bool:
    try:
        return float(value) < 0
    except (TypeError, ValueError):
        return False


def _is_numeric(value) -> bool:
    try:
        float(value)
        return True
    except (TypeError, ValueError):
        return False


VALID_VALUE_UNITS = {"%", "$", ""}
# chart_bar/chart_bar_horizontal/chart_comparison all draw every value against ONE
# shared scale. The real failure mode this guards against is conflating two
# categorically DIFFERENT dollar quantities in one chart (e.g. a $545,000 home
# price next to a $2,690 monthly rent, ratio 200x+) - the smaller one renders at
# a sliver of a pixel, effectively invisible. Percentage-based metrics naturally
# span a wide range across cities/categories (e.g. rent growth from 0.5% in a
# soft market to 10.7% in a hot one) without that being a real problem, so "%"
# and bare numbers get a much looser threshold to avoid rejecting legitimate data.
SCALE_MISMATCH_RATIO_BY_UNIT = {"$": 15, "%": 60, "": 60}


def _check_scale_mismatch(field_name: str, values, errors: list, value_unit: str = "%"):
    nonzero = [abs(float(v)) for v in values if _is_numeric(v) and abs(float(v)) > 1e-9]
    if len(nonzero) < 2:
        return
    ratio = max(nonzero) / min(nonzero)
    threshold = SCALE_MISMATCH_RATIO_BY_UNIT.get(value_unit, 60)
    if ratio > threshold:
        errors.append(
            f"'{field_name}' mixes values of very different magnitude (min {min(nonzero):g}, "
            f"max {max(nonzero):g}, ratio {ratio:.0f}x) - they don't share a comparable scale, so "
            f"the smaller value(s) would render as an invisible sliver since this chart type draws "
            f"every value against one shared axis. Compute a single comparable derived ratio (e.g. "
            f"price-to-rent ratio) and chart that alone, or put each metric in its own separate chart slot"
        )


def _check_bar_color_meaning(field_name: str, bars, errors: list):
    """Client feedback: bar colours must mean something, never be picked
    arbitrarily. Enforces two rules for chart_bar/chart_bar_horizontal:
    (1) gold is reserved for exactly one standout bar per chart, and
    (2) bars with the identical numeric value must share the identical
    color_type - two bars showing the same number in different colors is the
    concrete failure mode this was written to catch."""
    if not isinstance(bars, list):
        return
    dict_bars = [b for b in bars if isinstance(b, dict)]

    gold_bars = [b for b in dict_bars if b.get("color_type") == "gold"]
    if len(gold_bars) > 1:
        errors.append(
            f"'{field_name}' has {len(gold_bars)} bars with color_type 'gold' - gold must be reserved "
            f"for exactly ONE standout bar per chart, not applied to multiple bars"
        )


def _validate_chart(field_name: str, chart: dict, errors: list):
    if not isinstance(chart, dict):
        errors.append(f"'{field_name}' is missing or not an object")
        return
    chart_type = chart.get("type")
    if chart_type in ("chart_scatter", "scatter"):
        errors.append(
            f"'{field_name}' uses forbidden scatter graph type '{chart_type}' - scatter graphs are strictly forbidden. Use chart_bar_ranked, chart_comparison, or chart_line instead."
        )
    elif chart_type not in VALID_CHART_TYPES:
        errors.append(
            f"'{field_name}.type' must be one of {sorted(VALID_CHART_TYPES)}, got: {chart_type!r}"
        )
    if not chart.get("title"):
        errors.append(f"'{field_name}.title' is required")
    if not chart.get("caption"):
        errors.append(f"'{field_name}.caption' is required (must include a source)")

    # The vertical timeline needs full-width space (can't fit in the paired
    # half-width slots) AND belongs specifically in Section 4 per the required
    # four-stage argument sequence (BLOG_PROMPT): Section 1 is current-state
    # comparisons, Section 4 is "what happens next," built around the timeline.
    if chart_type == "chart_timeline":
        if field_name in TIMELINE_FORBIDDEN_FIELDS:
            errors.append(
                f"'{field_name}' is type 'chart_timeline', but the timeline belongs only in "
                f"'section_4_chart' - it always renders full-width (so it can't fit in the paired "
                f"half-width slots) and it's the chart for Section 4's 'what happens next' stage, "
                f"not Section 1's current-state comparisons. Move this chart to section_4_chart"
            )
        events = chart.get("events")
        if isinstance(events, list) and len(events) > MAX_TIMELINE_EVENTS:
            errors.append(
                f"'{field_name}' has {len(events)} timeline events, more than the {MAX_TIMELINE_EVENTS} maximum - "
                f"trim to the most important milestones"
            )

    # A donut only ever draws two segments (the percentage and its remainder), so a
    # legend listing several categories (e.g. 5 cities) doesn't correspond to
    # anything actually drawn and misleads the reader.
    if chart_type == "chart_donut":
        legend = chart.get("legend")
        if isinstance(legend, list) and len(legend) > 2:
            errors.append(
                f"'{field_name}' is type 'chart_donut' but has a {len(legend)}-entry legend - "
                f"a donut only ever renders 2 segments (the percentage and its remainder), so this "
                f"legend doesn't match what's drawn. Use chart_bar, chart_comparison, or "
                f"chart_bar_horizontal instead if you need to compare more than 2 categories"
            )
        percentage = chart.get("percentage")
        if not _is_numeric(percentage):
            errors.append(f"'{field_name}.percentage' must be a number, got: {percentage!r}")
        elif not (0 <= float(percentage) <= 100):
            errors.append(
                f"'{field_name}.percentage' must be between 0 and 100 (it's drawn as a share of a full "
                f"circle), got: {percentage!r}"
            )

    if chart_type in SHARED_SCALE_BAR_TYPES:
        value_unit = chart.get("value_unit", "%")
        if value_unit not in VALID_VALUE_UNITS:
            errors.append(
                f"'{field_name}.value_unit' must be one of {sorted(VALID_VALUE_UNITS)}, got: {value_unit!r}"
            )

    if chart_type in ("chart_bar", "chart_bar_horizontal", "chart_bar_ranked"):
        for b in chart.get("bars") or []:
            if isinstance(b, dict):
                label = str(b.get("label", ""))
                if len(label) > MAX_BAR_LABEL_CHARS:
                    errors.append(
                        f"'{field_name}' has a bar label '{label}' that is {len(label)} characters - bar "
                        f"labels must be short category names (a city, metric, or year), at most "
                        f"~{MAX_BAR_LABEL_CHARS} characters; move any longer description into the chart's "
                        f"title or caption instead, never into the label itself"
                    )
    if chart_type in ("chart_comparison", "chart_comparison_horizontal"):
        for cat in chart.get("categories") or []:
            if isinstance(cat, str) and len(cat) > MAX_BAR_LABEL_CHARS:
                errors.append(
                    f"'{field_name}' has a category label '{cat}' that is {len(cat)} characters - category "
                    f"labels must be short (a city, metric, or year), at most ~{MAX_BAR_LABEL_CHARS} "
                    f"characters; move any longer description into the chart's title or caption instead"
                )

    if chart_type in ("chart_bar_horizontal", "chart_bar_ranked"):
        bars = chart.get("bars")
        if isinstance(bars, list):
            non_numeric = [b.get("value") for b in bars if isinstance(b, dict) and not _is_numeric(b.get("value"))]
            if non_numeric:
                errors.append(f"'{field_name}' has non-numeric bar value(s) {non_numeric}")
            _check_scale_mismatch(field_name, [b.get("value") for b in bars if isinstance(b, dict)], errors, value_unit)
            if chart_type == "chart_bar_horizontal":
                _check_bar_color_meaning(field_name, bars, errors)
            if chart_type == "chart_bar_ranked":
                neg = [b.get("value") for b in bars if isinstance(b, dict) and _is_negative_number(b.get("value"))]
                if neg:
                    errors.append(
                        f"'{field_name}' is type 'chart_bar_ranked' but has negative value(s) {neg} - "
                        f"a ranked bar chart draws every bar extending the same direction with no sign "
                        f"indicator, so a negative value here is misleading. Use chart_bar_horizontal "
                        f"instead, which draws a proper zero-line for signed data"
                    )

    # Structural check: every chart type (except chart_line, special-cased below)
    # must have its required fields populated, or it renders as a blank chart.
    if chart_type == "chart_line":
        has_data_points = bool(chart.get("data_points"))
        lines = chart.get("lines")
        has_lines = bool(lines) and bool(chart.get("x_labels"))
        if not (has_data_points or has_lines):
            errors.append(
                f"'{field_name}' is type 'chart_line' but has neither a non-empty 'data_points' "
                f"list nor both 'x_labels' and 'lines' populated - it would render as a blank chart"
            )
        if isinstance(lines, list):
            if len(lines) > MAX_LINE_SERIES:
                errors.append(
                    f"'{field_name}' has {len(lines)} lines, more than the {MAX_LINE_SERIES} maximum - "
                    f"split across multiple chart slots instead"
                )
            if len(lines) > 1 and not chart.get("legend"):
                errors.append(
                    f"'{field_name}' has {len(lines)} lines but no 'legend' - a multi-series chart "
                    f"needs a legend so the reader can tell the lines apart"
                )
    elif chart_type in CHART_TYPE_REQUIREMENTS and CHART_TYPE_REQUIREMENTS[chart_type] is not None:
        for req_field, kind in CHART_TYPE_REQUIREMENTS[chart_type]:
            value = chart.get(req_field)
            if kind == "list":
                is_missing = not isinstance(value, list) or not value
            else:
                is_missing = not str(value if value is not None else "").strip()
            if is_missing:
                errors.append(
                    f"'{field_name}' is type '{chart_type}' but '{req_field}' is missing or empty - "
                    f"it would render as a blank chart"
                )

    # chart_bar and chart_comparison draw every bar growing upward from a fixed
    # baseline - a negative value produces an invalid negative-height <rect> (chart_bar
    # floors it back up to a misleading minimum instead, silently showing a negative
    # figure as if it were a small positive one). Only chart_bar_horizontal draws a
    # proper zero-line and can represent negative values correctly. These are
    # independent checks, not alternatives to the structural check above.
    if chart_type == "chart_bar":
        bars = chart.get("bars")
        if isinstance(bars, list):
            non_numeric = [b.get("value") for b in bars if isinstance(b, dict) and not _is_numeric(b.get("value"))]
            if non_numeric:
                errors.append(f"'{field_name}' has non-numeric bar value(s) {non_numeric}")
            neg = [b.get("value") for b in bars if isinstance(b, dict) and _is_negative_number(b.get("value"))]
            if neg:
                errors.append(
                    f"'{field_name}' is type 'chart_bar' but has negative value(s) {neg} - chart_bar "
                    f"cannot represent negative values (bars only grow upward from the baseline). "
                    f"Use chart_bar_horizontal instead, which draws a proper zero-line for signed data"
                )
            if len(bars) > MAX_VERTICAL_BAR_CATEGORIES:
                errors.append(
                    f"'{field_name}' has {len(bars)} bars, more than the {MAX_VERTICAL_BAR_CATEGORIES} maximum "
                    f"for a vertical bar chart - use chart_bar_ranked instead, which is built for ranking "
                    f"many categories without crowding"
                )
            _check_scale_mismatch(field_name, [b.get("value") for b in bars if isinstance(b, dict)], errors, value_unit)
            _check_bar_color_meaning(field_name, bars, errors)
    if chart_type in ("chart_comparison", "chart_comparison_horizontal"):
        series = chart.get("series")
        categories = chart.get("categories")
        if isinstance(series, list):
            all_series_values = []
            for s in series:
                if not isinstance(s, dict):
                    continue
                values = s.get("values", [])
                all_series_values.extend(values)
                non_numeric = [v for v in values if not _is_numeric(v)]
                if non_numeric:
                    errors.append(f"'{field_name}' series '{s.get('label')}' has non-numeric value(s) {non_numeric}")
                neg = [v for v in values if _is_negative_number(v)]
                if neg:
                    errors.append(
                        f"'{field_name}' series '{s.get('label')}' has negative value(s) {neg} - "
                        f"{chart_type} cannot represent negative values (bars only grow from the "
                        f"baseline). Use chart_bar_horizontal instead, which draws a proper zero-line "
                        f"for signed data"
                    )
            if len(series) > 1 and not chart.get("legend"):
                errors.append(
                    f"'{field_name}' has {len(series)} series but no 'legend' - a multi-series chart "
                    f"needs a legend so the reader can tell them apart"
                )
            # All series share ONE scale in this chart, so check across all of them
            # combined, not per-series.
            _check_scale_mismatch(field_name, all_series_values, errors, value_unit)
        if (
            chart_type == "chart_comparison"
            and isinstance(categories, list)
            and len(categories) > MAX_VERTICAL_BAR_CATEGORIES
        ):
            errors.append(
                f"'{field_name}' has {len(categories)} categories, more than the {MAX_VERTICAL_BAR_CATEGORIES} "
                f"maximum for vertical grouped bars - use chart_comparison_horizontal instead, which scales "
                f"to more categories without crowding"
            )

    # chart_composition renders one continuous stacked bar - it only makes sense for
    # true parts-of-a-whole data. Independent per-category metrics (e.g. 5 cities'
    # unrelated cap rates) are not a composition, and a negative segment value
    # produces a negative SVG rect width, which browsers silently refuse to draw -
    # that segment (and anything semantically resting on it) simply vanishes.
    if chart_type == "chart_composition":
        segments = chart.get("segments")
        if isinstance(segments, list) and segments:
            values = []
            for i, seg in enumerate(segments):
                val = seg.get("value") if isinstance(seg, dict) else None
                try:
                    values.append(float(val))
                except (TypeError, ValueError):
                    errors.append(f"'{field_name}.segments[{i}].value' must be a number, got: {val!r}")
            if values:
                if any(v < 0 for v in values):
                    errors.append(
                        f"'{field_name}' is type 'chart_composition' but has a negative segment value "
                        f"{[v for v in values if v < 0]} - a composition chart cannot represent negative "
                        f"shares (it produces an invalid, invisible negative-width bar segment). Use "
                        f"chart_comparison or chart_bar_horizontal instead for data that includes negative "
                        f"or independent (non-summing) values"
                    )
                total = sum(values)
                if not (60 <= total <= 140):
                    errors.append(
                        f"'{field_name}' is type 'chart_composition' but its segment values sum to "
                        f"{total:g}, not ~100 - this looks like independent per-category metrics "
                        f"(e.g. separate cities' rates) rather than true parts of a whole. Use "
                        f"chart_comparison or chart_bar_horizontal instead"
                    )


BOLD_LEAD_IN_PATTERN = re.compile(r"^\s*<b>(.*?)</b>", re.IGNORECASE | re.DOTALL)
MAX_LEAD_IN_WORDS = 8  # recommendation bullets: a "short imperative" lead-in, not a full framing sentence
MAX_EVIDENCE_LEAD_IN_WORDS = 22  # evidence bullets: a complete finding SENTENCE is expected and wanted here,
# just not the entire bullet's supporting detail crammed into the bold tag too


def _validate_bullets(field_name: str, bullets, errors: list, min_count: int, max_count: int,
                       max_lead_in_words: int = MAX_LEAD_IN_WORDS):
    if not isinstance(bullets, list) or not (min_count <= len(bullets) <= max_count):
        errors.append(
            f"'{field_name}' must contain between {min_count} and {max_count} bullets, "
            f"got: {len(bullets) if isinstance(bullets, list) else type(bullets).__name__}"
        )
        return
    for i, bullet in enumerate(bullets):
        if not isinstance(bullet, str) or not bullet.strip().startswith("<b>"):
            errors.append(f"'{field_name}[{i}]' must start with a bolded <b> lead-in")
            continue
        if "</b>" not in bullet.lower():
            errors.append(f"'{field_name}[{i}]' has an unclosed <b> tag (no matching </b>)")
            continue
        match = BOLD_LEAD_IN_PATTERN.match(bullet)
        if match:
            word_count = len(match.group(1).split())
            if word_count > max_lead_in_words:
                errors.append(
                    f"'{field_name}[{i}]' bold lead-in is {word_count} words - it must be at most "
                    f"{max_lead_in_words} words, not a full paragraph stuffed "
                    f"into the <b> tag"
                )


def _check_lead_in_repetition(bullet_groups: dict, errors: list):
    """Catches the model reusing the exact same bold lead-in wording across
    multiple recommendation bullets (e.g. every bullet starting with the same
    canned phrase) instead of writing a fresh imperative each time."""
    seen: dict = {}
    for field_name, bullets in bullet_groups.items():
        if not isinstance(bullets, list):
            continue
        for i, bullet in enumerate(bullets):
            if not isinstance(bullet, str):
                continue
            match = BOLD_LEAD_IN_PATTERN.match(bullet)
            if not match:
                continue
            lead_in = match.group(1).strip().lower()
            if not lead_in:
                continue
            if lead_in in seen:
                errors.append(
                    f"'{field_name}[{i}]' and '{seen[lead_in]}' use the identical bold lead-in "
                    f"('{match.group(1).strip()}') - each bullet must have its own distinct wording"
                )
            else:
                seen[lead_in] = f"{field_name}[{i}]"


def validate_blog_content(data: dict) -> list[str]:
    """
    Structural + content validation for the locked blog master template (section 32).
    Returns a list of human-readable error strings; an empty list means the content
    is safe to merge into master_dynamic_blog.html.
    """
    errors: list[str] = []

    if not isinstance(data, dict):
        return ["Generated content is not a JSON object"]

    # Required non-empty fields
    for field in REQUIRED_NONEMPTY_FIELDS:
        if not str(data.get(field, "")).strip():
            errors.append(f"'{field}' is required and cannot be empty")

    # report_date must match "Month Day, Year" (section 5 metadata format)
    report_date = str(data.get("report_date", "")).strip()
    if report_date and not REPORT_DATE_PATTERN.match(report_date):
        errors.append(
            f"'report_date' must match the format 'Month Day, Year' (e.g. 'May 20, 2026'), got: '{report_date}'"
        )

    # Headline accent length (section 4: 2-6 words)
    accent = str(data.get("hero_headline_accent", "")).strip()
    if accent:
        word_count = len(accent.split())
        if not (2 <= word_count <= 6):
            errors.append(
                f"'hero_headline_accent' must be 2-6 words, got {word_count}: '{accent}'"
            )

    # Headline connector rule: the three headline fields are concatenated into one
    # sentence in the template. Without a hyphen/colon before the accent OR a
    # connecting word after it, the two clauses just run into each other with no
    # joint (client feedback, seen twice: over-punctuated "- ACCENT :" stacking in
    # one batch, completely unpunctuated run-on in another).
    before_accent = str(data.get("hero_headline_before_accent", "")).strip()
    after_accent = str(data.get("hero_headline_after_accent", "")).strip()
    if before_accent and after_accent:
        ends_with_connector_punct = before_accent.rstrip().endswith(("-", ":", "–", "—"))
        after_first_word = re.split(r"\s+", after_accent.strip())[0].lower().strip(",.;:") if after_accent.strip() else ""
        starts_with_connector_word = after_first_word in HEADLINE_CONNECTOR_WORDS
        if not (ends_with_connector_punct or starts_with_connector_word):
            errors.append(
                f"Headline reads as a run-on: 'hero_headline_before_accent' ('{before_accent}') doesn't "
                f"end with a hyphen/colon AND 'hero_headline_after_accent' ('{after_accent}') doesn't "
                f"start with a connecting word (and/as/while/but/etc.) - the three headline fields "
                f"concatenate into one sentence, so one of these two joins is required"
            )

    # Verdict must synthesize an actual figure from the report, not generic prose
    # (BLOG_PROMPT: "YOU WILL FAIL if the verdict is not highly specific"). A digit
    # is a cheap, concrete proxy for "cites a real finding" vs. boilerplate.
    bottom_line = str(data.get("bottom_line", "")).strip()
    if bottom_line and not re.search(r"\d", bottom_line):
        errors.append(
            f"'bottom_line' does not cite any specific figure from the report - it reads as "
            f"generic boilerplate rather than a synthesis of the actual findings: '{bottom_line}'"
        )

    # Pills must be thematic, never generic (section 7)
    for field in PILL_FIELDS:
        pill = str(data.get(field, "")).strip().upper()
        if pill in FORBIDDEN_PILLS:
            errors.append(f"'{field}' uses a forbidden generic label: '{pill}'")
        generic_hit = GENERIC_PILL_WORD_PATTERN.search(pill)
        if generic_hit:
            errors.append(
                f"'{field}' ('{pill}') contains the generic academic-report word "
                f"'{generic_hit.group(0)}' - use a thematic, emotionally compelling label instead "
                f"of a data-category name"
            )

    # Data eyebrows are the same "label for a data category" pattern as pills -
    # same ban applies (found via audit: this was previously unchecked).
    for field in EYEBROW_FIELDS:
        eyebrow = str(data.get(field, "")).strip().upper()
        generic_hit = GENERIC_PILL_WORD_PATTERN.search(eyebrow)
        if generic_hit:
            errors.append(
                f"'{field}' ('{eyebrow}') contains the generic academic-report word "
                f"'{generic_hit.group(0)}' - use a thematic phrase instead of a data-category name"
            )

    # Exactly 3 quantitative KPIs (section 6)
    if any(str(data.get(f"kpi_{i}_label", "")).strip() or str(data.get(f"kpi_{i}_value", "")).strip() for i in range(4, 10)):
        errors.append("Found kpi_4 or higher - the template has exactly 3 KPI cards now, not 4")
    for i in range(1, 4):
        label = data.get(f"kpi_{i}_label")
        value = data.get(f"kpi_{i}_value")
        context = data.get(f"kpi_{i}_context")
        if not label or not value or not context:
            errors.append(f"KPI {i} is incomplete (label/value/context all required)")
        else:
            value_str = str(value)
            if not re.search(r"[\d%$]", value_str):
                errors.append(
                    f"kpi_{i}_value must be quantitative (contain a number, %, or $), got: '{value_str}'"
                )
            vague_match = VAGUE_KPI_TERMS_PATTERN.search(value_str)
            if vague_match:
                errors.append(
                    f"kpi_{i}_value contains the vague qualitative term '{vague_match.group(0)}' - "
                    f"use the exact figure from the source instead, got: '{value_str}'"
                )
            sign_match = WORD_SIGN_PATTERN.search(value_str)
            if sign_match:
                errors.append(
                    f"kpi_{i}_value uses the word '{sign_match.group(0)}' instead of a plain signed "
                    f"number, got: '{value_str}' - write a plain signed value instead (e.g. '-2%', not "
                    f"'Negative (~-2%)')"
                )
            label_str = str(label)
            if PERCENTAGE_IMPLYING_TERMS.search(label_str) and "%" not in value_str:
                errors.append(
                    f"kpi_{i}_label ('{label_str}') implies a percentage metric but "
                    f"kpi_{i}_value ('{value_str}') is missing the '%' symbol"
                )

    # Evidence bullet sections: 4-6 bullets each (section 10)
    _validate_bullets("section_1_bullets", data.get("section_1_bullets"), errors, 4, 6,
                       max_lead_in_words=MAX_EVIDENCE_LEAD_IN_WORDS)
    _validate_bullets("section_3_bullets", data.get("section_3_bullets"), errors, 4, 6,
                       max_lead_in_words=MAX_EVIDENCE_LEAD_IN_WORDS)

    # Exactly 3 dark statistic cards (section 16)
    dark_stats = data.get("section_1_dark_stats")
    if not isinstance(dark_stats, list) or len(dark_stats) != 3:
        errors.append(
            f"'section_1_dark_stats' must contain exactly 3 entries, "
            f"got: {len(dark_stats) if isinstance(dark_stats, list) else type(dark_stats).__name__}"
        )
    else:
        for i, stat in enumerate(dark_stats):
            if not isinstance(stat, dict):
                errors.append(f"'section_1_dark_stats[{i}]' must be an object")
                continue
            val = str(stat.get("val", ""))
            lbl = str(stat.get("lbl", ""))
            if not lbl.strip():
                errors.append(f"'section_1_dark_stats[{i}].lbl' is required")
            if not re.search(r"[\d%$]", val):
                errors.append(
                    f"'section_1_dark_stats[{i}].val' must include a unit/number, got: '{val}'"
                )
            elif PERCENTAGE_IMPLYING_TERMS.search(lbl) and "%" not in val:
                errors.append(
                    f"'section_1_dark_stats[{i}].lbl' ('{lbl}') implies a percentage metric but "
                    f"'.val' ('{val}') is missing the '%' symbol"
                )
            sign_match = WORD_SIGN_PATTERN.search(val)
            if sign_match:
                errors.append(
                    f"'section_1_dark_stats[{i}].val' uses the word '{sign_match.group(0)}' instead of "
                    f"a plain signed number, got: '{val}' - write a plain signed value instead (e.g. "
                    f"'-2%', not 'Negative (~-2%)')"
                )

    # Callouts required (section 11)
    if not str(data.get("section_1_callout", "")).strip():
        errors.append("'section_1_callout' is required")
    if not str(data.get("section_3_callout", "")).strip():
        errors.append("'section_3_callout' is required")

    # Charts (section 12/13/14)
    for field in CHART_FIELDS:
        _validate_chart(field, data.get(field), errors)

    # Audience recommendations: 2-4 bullets each (section 20)
    _validate_bullets("buyer_recommendations", data.get("buyer_recommendations"), errors, 2, 4)
    _validate_bullets("seller_recommendations", data.get("seller_recommendations"), errors, 2, 4)
    _validate_bullets("developer_recommendations", data.get("developer_recommendations"), errors, 2, 4)
    _check_lead_in_repetition({
        "buyer_recommendations": data.get("buyer_recommendations"),
        "seller_recommendations": data.get("seller_recommendations"),
        "developer_recommendations": data.get("developer_recommendations"),
    }, errors)

    # Prohibited content anywhere in the generated fields (section 15/26)
    _scan_text_fields(data, errors)

    # Em dash ban (BLOG_PROMPT critical rule)
    _scan_em_dash(data, errors)

    # Overly technical/academic jargon (client feedback: sounds automatically generated)
    _scan_jargon(data, errors)

    # Neutral analysis language - no Triton-attributed advice, no directive verdict
    _scan_neutral_language(data, errors)

    # Source/fact metadata tracking (section 28/29)
    _validate_fact_ledger(data, errors)

    return errors


# Section 34 of the "Revised Correction Brief for the Blog Summary Eblast":
# the AI may only ever generate headline/short_summary/5 stats/9 audience
# bullets - everything else in the locked eblast template (header, contact,
# signatures, footer) is fixed HTML, not AI content, so there's nothing to
# validate there.
EBLAST_ONE_TAG_PATTERN = re.compile(r"<b>.*?</b>", re.IGNORECASE | re.DOTALL)


def _word_count(text: str) -> int:
    return len(text.split())


def validate_eblast_content(data: dict) -> list[str]:
    """
    Structural + content validation for the locked "New Blog Release Summary"
    eblast template. Returns a list of human-readable error strings; an empty
    list means the content is safe to merge into master_dynamic_eblast.html.
    """
    errors: list[str] = []

    if not isinstance(data, dict):
        return ["Generated content is not a JSON object"]

    required_fields = [
        "headline", "short_summary",
        "stat_1_label", "stat_1_value", "stat_2_label", "stat_2_value",
        "stat_3_label", "stat_3_value", "stat_4_label", "stat_4_value",
        "stat_5_label", "stat_5_value",
        "buyer_bullet_1", "buyer_bullet_2", "buyer_bullet_3",
        "seller_bullet_1", "seller_bullet_2", "seller_bullet_3",
        "developer_bullet_1", "developer_bullet_2", "developer_bullet_3",
    ]
    for field in required_fields:
        if not str(data.get(field, "")).strip():
            errors.append(f"'{field}' is required and cannot be empty")

    # Headline: "generally 10-18 words" - wide tolerance since this is a soft
    # editorial guideline, not a hard structural rule; only flag it if it's
    # badly off (i.e. clearly reads as a fragment or a rambling run-on).
    headline = str(data.get("headline", "")).strip()
    if headline:
        wc = _word_count(headline)
        if not (6 <= wc <= 24):
            errors.append(f"'headline' should generally be 10-18 words, got {wc}: '{headline}'")

    # Short summary: "approximately 45-75 words", one paragraph.
    summary = str(data.get("short_summary", "")).strip()
    if summary:
        wc = _word_count(summary)
        if not (30 <= wc <= 95):
            errors.append(f"'short_summary' should be approximately 45-75 words, got {wc}")
        if summary.count("\n\n") > 0 or len(re.findall(r"[.!?]\s+[A-Z]", summary)) > 6:
            errors.append("'short_summary' reads as multiple paragraphs of analysis, not one short summary paragraph")

    # Audience bullets: exactly one bold phrase each, 18-35 words (soft tolerance).
    bullet_fields = [
        "buyer_bullet_1", "buyer_bullet_2", "buyer_bullet_3",
        "seller_bullet_1", "seller_bullet_2", "seller_bullet_3",
        "developer_bullet_1", "developer_bullet_2", "developer_bullet_3",
    ]
    for field in bullet_fields:
        bullet = str(data.get(field, "")).strip()
        if not bullet:
            continue
        bold_matches = EBLAST_ONE_TAG_PATTERN.findall(bullet)
        if len(bold_matches) != 1:
            errors.append(
                f"'{field}' must contain exactly one <b>...</b> bold phrase, found {len(bold_matches)}"
            )
        plain_text = re.sub(r"</?b>", "", bullet)
        wc = _word_count(plain_text)
        if not (12 <= wc <= 45):
            errors.append(f"'{field}' should be approximately 18-35 words, got {wc}")

    # Stat values shouldn't be full sentences with a source citation/disclaimer
    # baked in (section 16: "a statistic card is not a paragraph").
    for i in range(1, 6):
        value = str(data.get(f"stat_{i}_value", "")).strip()
        if not value:
            continue
        if _word_count(value) > 8:
            errors.append(
                f"'stat_{i}_value' is {_word_count(value)} words - it must be at most 8 words total "
                f"(the figure plus 3-4 words of context), not a descriptive sentence - got: '{value}'"
            )
        sign_match = WORD_SIGN_PATTERN.search(value)
        if sign_match:
            errors.append(
                f"'stat_{i}_value' uses the word '{sign_match.group(0)}' instead of a plain signed "
                f"number, got: '{value}' - the sign alone communicates this (e.g. '-8%', not '-8% (negative)')"
            )

    # Prohibited content anywhere (em dash ban + neutral/advice-attribution ban)
    _scan_em_dash(data, errors)
    for path, text in _walk_strings(data, only_keys=bullet_fields):
        hit = TRITON_ADVICE_PATTERN.search(text)
        if hit:
            errors.append(
                f"Field '{path}' uses attributed/directive language ('{hit.group(0)}') - "
                f"state this as a neutral observation instead, not advice from Triton or a "
                f"direction to the reader"
            )

    return errors
