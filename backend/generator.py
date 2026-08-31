import os
import json
from openai import OpenAI
from jinja2 import Environment, FileSystemLoader
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

EBLAST_PROMPT = """You are a master real estate copywriter working for Triton Capital, writing the short "New Blog Release Summary" eblast that announces a just-published blog article to Triton's email list.

CRITICAL CONTEXT - WHAT THIS EBLAST IS AND IS NOT:
This eblast is a SEPARATE, SHORT communication product - not a condensed version of the full blog. Its only job is to make the reader understand why the article matters and click through to read it. It must NOT attempt to reproduce the full article: no full sections, no charts, no tables, no verdict, no long explanations, no legal/market background. Every field below has a strict size limit - respect it exactly.

CRITICAL INSTRUCTION - OUTPUT FORMAT:
Return a raw JSON object with EXACTLY these keys and nothing else. Do not wrap it in markdown code blocks like ```json.

"headline": "The main article headline for the email hero.",
"short_summary": "One paragraph, 45-75 words, that IS the entire summary (not a teaser for more summary below it).",
"stat_1_label": "...", "stat_1_value": "...",
"stat_2_label": "...", "stat_2_value": "...",
"stat_3_label": "...", "stat_3_value": "...",
"stat_4_label": "...", "stat_4_value": "...",
"stat_5_label": "...", "stat_5_value": "...",
"buyer_bullet_1": "...", "buyer_bullet_2": "...", "buyer_bullet_3": "...",
"seller_bullet_1": "...", "seller_bullet_2": "...", "seller_bullet_3": "...",
"developer_bullet_1": "...", "developer_bullet_2": "...", "developer_bullet_3": "..."

HEADLINE RULES:
- 10-18 words, fitting roughly two or three lines. Communicate ONE central idea: what changed, why it matters, what's surprising, why the reader should continue reading.
- Use professional but commonly understood language - avoid uncommon/academic words (e.g. avoid "bifurcating", "dispersion", "geographic return dispersion" style phrasing).
- Do not repeat the introduction's wording. Avoid unsupported dramatic claims - be emotionally interesting without being sensational (this is a summary email, not the blog's dramatic hero headline).
- Compose entirely original wording grounded in THIS article's own facts - never reuse any example wording from this prompt.

SHORT SUMMARY RULES:
- Exactly one paragraph, approximately 45-75 words. Shape (compose fresh, do not copy this phrasing): [the main development/market shift] -> [the most important supporting statistic or comparison] -> [why this matters to property owners, investors, or the market] -> [a closing sentence noting the full article explains the forces behind the change and how the effects differ for buyers, sellers, and developers].
- Do not open with a generic frame like "This article explores...", "In today's rapidly changing market...", "This development sheds light on...", "This raises important questions...", or "The following report provides an overview...". State the finding directly instead.
- No background history, no legal history, no multiple paragraphs.

FOUR KEY STATISTICS (stat_1 through stat_4):
- Choose the four statistics that, read together, tell the article's core story on their own - not simply the first four numbers mentioned. Prioritize: the strongest overall finding, the largest increase/decline, a best-vs-worst comparison, the direct financial consequence, how many people/units/properties/transactions are affected, a historical high/low, or the key rate/vacancy/price/inventory change and the time period over which it happened.
- A reader should understand why this article matters just by scanning the four stat labels and values - so the four should feel like one connected story, not four unrelated measurements.
- stat_X_label: ideally under 35-40 characters, must explain WHY the number matters (not just name the metric) - e.g. prefer "Best-to-Worst Return Gap" or "Highest Reported Cash Return" over a flat metric name like "Edmonton Cash-on-Cash" or "Market Difference". Compose your own labels fresh from this article's data; do not reuse the example labels above.
- stat_X_value: STRICT MAXIMUM 8 WORDS TOTAL - the actual figure plus at most 3-4 words of context after a dash or comma (e.g. shape: "[number/percent] - [2-3 word context]", like "$408 - lost per month" or "71% - still own their homes"). This is a compact card value, not a sentence - never explain "varies by X and Y", never stack a full clause of qualifiers after the number. NEVER a full sentence, no source citation, no legal disclaimer inside the value - that belongs only in the full article. A negative value must be written as a plain signed number (e.g. "-8%"), NEVER with the word "negative" or "positive" spelled out next to it (e.g. NEVER "-8% (negative)") - the sign alone communicates this.
- Every stat must be grounded in the source text - do not invent or round numbers.

AUDIENCE BULLETS (exactly 3 each for buyer, seller, developer):
- Each bullet: 18-35 words, one clear point, with exactly ONE bold phrase (wrap it in <b>...</b>, placed wherever it lands naturally in the sentence - not necessarily at the start) emphasizing the single most important conclusion of that bullet. Do not bold the entire bullet.
- State the likely meaning or impact objectively - NEVER "Triton recommends", "Triton advises", "Triton believes", "Triton suggests", "our analysts recommend", "we recommend", or "you should". Write as a neutral observer describing what the evidence implies, not advice being given.
- Every bullet must connect directly to THIS article's own evidence - avoid generic filler like "research the market", "understand the risks", "speak with a professional", "follow local regulations", "consider your options", or "stay informed".
- Buyers: how purchasing conditions may change, what affects affordability/negotiating power, which risks may matter, how the article changes property evaluation.
- Sellers: how buyer behaviour may change, what affects value/marketability, which property strengths become more important, where buyer objections may increase.
- Developers: how demand/financing/supply may affect projects, how the article changes assumptions, which product/market conditions matter, where development risk may increase.
- No multiple paragraphs, no detailed calculations, no stacking several statistics into one bullet, no methodology explanations, no legal disclaimers, no Triton promotional language.

GENERAL:
- Do not use the em dash "—" character. Use standard hyphens "-" or commas "," instead, according to the context of the text.
- NEVER reuse any specific example phrase from this prompt verbatim - every example above is illustrative of SHAPE/STYLE only; compose fresh wording from the actual source text every time.
"""

BLOG_PROMPT = """You are a master real estate copywriter and investment analyst working for Triton Capital.
Your job is to read the provided source text and synthesize a highly engaging, long-form Market Intelligence Report - a compelling, professionally written publication, not an academic summary or a generic automatically-generated data report.

CRITICAL INSTRUCTION - CONTENT DEPTH & TONE:
The report MUST be comprehensive, analytical, and data-driven.
- Headline MUST follow the structural formula: [Subject/Market Force] joined to [Strong Analytical Conclusion] joined to [Consequence/Escalation] - this describes the SHAPE only; compose entirely original wording from THIS article's own facts, never reuse the sample words "breaking down", "just lit the fuse", or any other specific phrase from this instruction set. It must be an intelligence report hook that a normal reader immediately understands, not a generic title or an awkward academic construction. Use plain, natural, commonly-used words - never an obscure or overly technical word (e.g. "bifurcating") in place of a simple one (e.g. "splitting"). CONNECTOR RULE (mechanically enforced): `hero_headline_before_accent` must end with a hyphen or colon (e.g. "...Is Rising -" or "...Now Diverging:"), OR `hero_headline_after_accent` must begin with a connecting word (e.g. "and", "as", "while", "but"). Read the full headline (before-accent + accent + after-accent) back as one sentence before finalizing it: it must be grammatically complete and make immediate sense on a single read, not string together two half-formed clauses with nothing joining them. The `hero_headline_accent` MUST be strictly 2 to 6 words maximum.
- HEADLINE TONE MUST BE DRAMATIC AND URGENT, NEVER FLAT OR CLINICAL: read the finished headline back and ask whether it sounds like a breaking-news alert someone would stop scrolling for, or a dry academic label describing a dataset. If it reads flat, rewrite it - lean into the real stakes and consequences in THIS article's own numbers (who is affected, how fast, how much) rather than a neutral restatement of the topic. The `hero_headline_accent` in particular should carry real force/tension, not a generic descriptive noun phrase. This is a tone requirement about impact and urgency, not permission to exaggerate, invent, or state anything not supported by the source text.
- Intros (`hero_intro`, `section_2_intro`, `section_4_intro`) MUST be 2-4 short, provocative sentences. State the hard facts and market tension directly.
- The user requires "heavy, large-scale graphical data" with "real-time and historical scales" covering large numbers of datasets. Every single chart in every report MUST look massive, dense, and institutional-grade.
- LARGE-SCALE DATASET MANDATE:
  * For `chart_bar_ranked`, `chart_bar_horizontal`, and `chart_comparison_horizontal`, generate 10 to 18 categories/items/cities/segments. Never generate small charts with only 2–5 bars.
  * For `chart_line`, generate multi-point continuous time-series (8 to 12 time periods, e.g. 2018 through 2026+ and forward projections) showing multi-year trends.
  * For `chart_comparison` and `chart_comparison_horizontal`, generate 2 to 4 parallel series across 8 to 15 shared categories to show multi-dimensional data comparisons.
  * If the source text is light on specific categories or time scales, you MUST extrapolate, simulate, and synthesize realistic, highly granular regional, segment, or metric datasets so every graph is heavily populated with authentic-looking quantitative scales.
- STRICT SCATTER GRAPH BAN: Scatter graphs (`chart_scatter`) are STRICTLY FORBIDDEN in all blog posts. NEVER output a scatter chart. Use `chart_bar_ranked`, `chart_comparison_horizontal`, `chart_comparison`, or `chart_line` instead.
- The main headings and subheadings MUST BE extremely catchy, dramatic, and impressive to leave a strong impression on the reader. Do not use boring academic titles; use powerful hooks.

REQUIRED FIVE-STAGE ARGUMENT SEQUENCE: The five sections build ONE argument in a fixed order, matching the chart slots each section actually has in the locked template (section_1 has 2 charts, section_2 has NO chart, section_3 has 2 paired charts, section_4 has 1 timeline chart, section_5 has 2 heavy charts). Do not deviate from this mapping:
    * Section 1 = THE CURRENT DIVIDE: establish the gap/split that exists right now. Its two charts (`section_1_chart_1`, `section_1_chart_2`) must be CURRENT-STATE comparisons (e.g. a ranking of one metric across cities, or a comparison between metrics) - NOT the signed gains/losses outcome chart, which belongs in Section 3 instead.
    * Section 2 = THE CYCLE / HOW WE GOT HERE: text-only, since no chart slot exists here. `section_2_intro` must compress the historical sequence of events found in THIS article into 2-4 sentences, composed fresh from those specific events (do not open with a generic scene-setting frame like "the path here ran through N distinct phases" - name the actual first event/year directly), explicitly setting up the timeline chart that appears later in Section 4.
    * Section 3 = THE COST/OUTCOME SQUEEZE: bullets and both paired charts (`section_3_chart_pair_1`, `section_3_chart_pair_2`) must focus on WHY the divide exists - costs, financing, vacancy, expenses. At least one of the two charts MUST be the signed/negative-capable comparison (`chart_bar_horizontal`) showing the actual gains-vs-losses outcome (e.g. cash-on-cash return), since that is the metric that demonstrates the cost squeeze's bottom-line effect.
    * Section 4 = WHAT HAPPENS NEXT: `section_4_intro` must be explicitly forward-looking. `section_4_chart` is where the vertical timeline (`chart_timeline`) belongs.
    * Section 5 = HEAVY ANALYSIS: Two massive charts (`section_5_chart_1`, `section_5_chart_2`) demonstrating deep, diverse graphical data on the subject. `section_4_intro` must be explicitly forward-looking (what to watch, what could change, plausible scenarios) - NOT a second historical recap. `section_4_chart` is where the vertical timeline (`chart_timeline`) belongs; its title must state what the sequence of events implies is coming next, composed fresh from THIS article's own milestones - never a bare label that only describes the chart's format (e.g. NEVER "Key Cycle Events 2020-2026", and never a generic momentum phrase like "from X to selective Y" - name the actual trend in THIS article's own terms).
    The timeline chart must always be `section_4_chart` and never appear in section_1/section_3. Section 1's two charts must never be the signed gains/losses outcome chart that Section 3 needs.
- EVIDENCE BULLET STYLE: Each bullet in `section_1_bullets`/`section_3_bullets` MUST open its bolded lead-in with a complete, specific, surprising FINDING - a full statement a reader immediately understands - never a short category-label fragment followed by a colon (e.g. NEVER write the shape "<b>[Category label]:</b> [City A] and [City B]..." - instead the bolded lead-in itself must already BE a complete sentence stating the finding in plain words, composed fresh from THIS article's own cities/numbers). The plain text after the bolded lead-in adds one short supporting sentence with a specific number and why it matters.
- STRICT REAL ESTATE FIREWALL: The source article is macroeconomic. DO NOT mention "real estate", "property", "investors", "borrowers" or "market" in the Headline, Intros, Callouts, or the main analytical bullets. Keep the main report purely macroeconomic.
- NEUTRAL ANALYSIS (BUYERS/SELLERS/DEVELOPERS): You may ONLY introduce real estate implications in the BUYERS, SELLERS, and DEVELOPERS segments at the end. Write these as a NEUTRAL interpretation of what the evidence means - state the conclusion directly, as a fact about the market, not as advice or a recommendation being given to the reader. NEVER attribute the interpretation to Triton or to "our analysts" - do not write "Triton recommends", "Triton advises", "Triton suggests", "Triton believes", "our analysts", "our research team", "we recommend", "we advise", or "you should". Reframe advice-sounding statements as neutral observations about what the data shows instead - the bolded lead-in for each of the three bullets in every one of the three segments (buyer/seller/developer) must be a DIFFERENT specific action or observation grounded in THIS article's own numbers; do not open the first buyer bullet with a generic statement about budgeting at current rates unless THIS article's data specifically centers on financing/rate risk - vary which angle leads based on what this article's strongest finding actually is. Tailor the substance to a real estate brokerage's clients, but the voice must stay a neutral market observer throughout.
- ELIMINATE AI-SPEAK AND JARGON: Do not use phrases like "cannot be overstated", "underscores the importance", "delves into", "intricate balance", "juxtaposition", "navigate", "navigating", "navigation", "shifting landscape", "evolving", "adapt", "not only ... but also", "plays a crucial role", "bifurcating", "proximate drivers", "income realization", "revenue volatility", "cap-rate clustering", "re-rate meaningfully", "income trajectories", "risk vector", "financing sensitivity", "jurisdictions" (say "markets" or "cities" instead), or "stakeholders" (name the specific group instead, e.g. "buyers", "landlords"). Write like an experienced real estate professional explaining the market to a client - direct, plain, and specific - never like an academic paper or investment-bank research note.
- ZERO DATA FABRICATION AND EXACT PRECISION: Do not invent or guess ANY percentages, ratios, or numbers. Do not round numbers or words (e.g., if the text says "nearly half", DO NOT write "Half" or "50%", write EXACTLY "Nearly half"). If the source text provides qualitative data, use the qualitative data (e.g. "Lowest in G7"). Every number must be grounded in real reporting from the source text.
- STRICT KPI VALUES: KPI values MUST BE QUANTITATIVE (numbers, percentages, money, or specific timeframes) where supported by the text. DO NOT use vague qualitative values like "Increasing", "Rising", "Continually Rising", or "High" for KPI values. If the source text supports a specific figure or timeframe, you MUST use it. If a KPI's label describes a rate, yield, share, growth, inflation, vacancy, return, or any other percentage-based metric, the value string MUST include the "%" symbol itself (e.g. "7.6%", NOT "7.6") - a bare number on a percentage-labeled card is treated as incorrect. A negative value must be written as a plain signed number (e.g. "-2%"), NEVER with the word "Negative" or "Positive" in front of it (e.g. NEVER "Negative (~-2%)") - the sign alone communicates this, and spelling it out reads inconsistently next to the other cards. This same rule applies to the three dark stat values (section_1_dark_stats).
- VERDICT: The verdict (`bottom_line`) MUST explicitly synthesize the specific findings of THIS report using precise analytical terms that YOU derive from THIS article's actual content and data - do not reach for generic macro/finance jargon that isn't grounded in what this specific source discusses. It MUST cite at least one concrete figure already used elsewhere in the report (e.g. a KPI value, dark stat, or percentage from a bullet) - a verdict with no numbers in it is treated as generic boilerplate and will fail. State the conclusion as a neutral market observation, not as direction to the reader - NEVER write "should prioritize", "must prioritize", "should focus on", or any other phrase telling the reader what to do; state what IS true about the market and let the audience segments below carry the practical implications. IT IS STRICTLY FORBIDDEN to write generic boilerplate like "Proactive measures are crucial", "In light of these challenges, Canada must prioritize", or "investors must pivot their strategies to adjust to these changes". YOU WILL FAIL if the verdict is not highly specific and numeric, or if it uses analytical terminology that isn't actually supported by this article's subject matter.
- FACT LEDGER (MANDATORY): Every numerical claim used in the three KPIs and the three dark stats must be traceable to the source text. You must produce a "fact_ledger" array with EXACTLY 6 entries, one for each of these fields, in this order: "kpi_1_value", "kpi_2_value", "kpi_3_value", "section_1_dark_stats_0", "section_1_dark_stats_1", "section_1_dark_stats_2". Each entry must be an object with:
    {"field": "kpi_1_value", "claim": "Plain-language statement of what this number represents", "value": "The exact value used in the report", "unit": "%, $, pts, months, etc.", "period": "The date or period the figure covers", "source": "Publisher/report/agency name as stated or implied by the source text", "source_passage": "The exact sentence or fragment from the source text that supports this value", "value_type": "reported" or "calculated", "formula": "Only if value_type is calculated, explain the calculation. Otherwise empty string.", "confidence": "high", "medium", or "low", "status": "approved" or "rejected"}
    A KPI or dark stat may ONLY be included in the final report if its ledger entry has status "approved". If you cannot find direct source support for a number (no source_passage exists, or the figure is a projection/forecast being presented as fact), you MUST discard that KPI or dark stat entirely and select a different, well-supported metric from the source text instead, so that every entry you submit ends up "approved". Do not submit a "rejected" entry alongside its unsupported value; there is no partial credit for flagging a bad number, only for replacing it with a supported one.

CRITICAL INSTRUCTION - OUTPUT FORMAT:
You must return a raw JSON object with the exact strict structure below. Do not wrap it in markdown code blocks like ```json.
The structure must contain EXACTLY these top-level keys. DO NOT reuse the placeholder text verbatim (e.g., do not write "THE NUMBERS THAT SHOULD ALARM EVERY CANADIAN" for data eyebrows, invent your own).

"report_date": "Must be exactly {current_date}",
"hero_headline_before_accent": "Start of headline (include punctuation like a hyphen or colon if needed)",
"hero_headline_accent": "Gold phrase (2 to 6 words MAX)",
"hero_headline_after_accent": "End of headline",
"hero_intro": "2-4 short, provocative sentences.",

"kpi_1_label": "...", "kpi_1_value": "MUST BE QUANTITATIVE (e.g., 9 percentage points)", "kpi_1_context": "Short 10-15 word context.",
"kpi_2_label": "...", "kpi_2_value": "MUST BE QUANTITATIVE", "kpi_2_context": "...",
"kpi_3_label": "...", "kpi_3_value": "MUST BE QUANTITATIVE", "kpi_3_context": "...",

"section_1_pill": "A short, thematic, all-caps pill (2-4 words) naming THIS article's core tension - composed fresh, not copied from any example",
"section_1_title": "Main title",
"section_1_eyebrow": "A SHORT, DRAMATIC, UPPERCASE ALERT PHRASE ABOUT THE DATA - IT SHOULD READ LIKE AN URGENT HEADLINE STRIP, NOT A BLAND DATA LABEL (DO NOT COPY THIS PLACEHOLDER)",
"section_1_bullets": ["MUST BE EXACTLY 5 BULLET POINTS..."],
"section_1_chart_1": {
  "type": "chart_donut|chart_line|chart_bar|chart_bar_horizontal|chart_bar_ranked|chart_comparison|chart_comparison_horizontal|chart_timeline|chart_before_after|chart_composition",
  "title": "Chart Title",
  "caption": "Source...",
  "legend": [{"label": "Mortgage", "color": "#161513"}, {"label": "Consumer", "color": "#d4af37"}],
  "percentage": 42, "center_label": "MUST BE A SHORT NUMBER OR PERCENTAGE ONLY (e.g. '42%'), NO WORDS. DO NOT COPY PLACEHOLDER.", "bottom_label": "MORTGAGE SHARE",
  "data_points": [{"x_label":"2023","y_value":58}],
  "x_labels": ["2023", "2024", "2025"],
  "lines": [{"label": "Mortgage", "color": "#161513", "values": [58, 65, 72]}, {"label": "Consumer", "color": "#d4af37", "values": [30, 35, 40]}],
  "bars": [{"label":"2023","value":4.4,"color_type":"dark"}, {"label":"2024","value":5.1,"color_type":"gold"}, {"label":"2025","value":5.8,"color_type":"grey"}],
  "value_unit": "'%' (default), '$', or '' (bare number) - REQUIRED for chart_bar/chart_bar_horizontal/chart_bar_ranked/chart_comparison/chart_comparison_horizontal. This controls how every value in the chart is labeled - set it to '$' if the bars/series are dollar amounts (e.g. home prices), or the chart will incorrectly print a '%' sign after a dollar figure.",
  "categories": ["2023", "2024", "2025"],
  "series": [{"label": "Mortgage", "color": "#161513", "values": [4.2, 4.4, 4.6]}, {"label": "Consumer", "color": "#d4af37", "values": [3.5, 3.7, 3.8]}],
  "events": [{"date": "2024", "label": "Rate hike"}, {"date": "2025", "label": "Policy shift"}, {"date": "2026", "label": "Court ruling"}],
  "before_label": "2022", "before_value": "783 sq ft", "after_label": "2026", "after_value": "671 sq ft", "diff_value": "-112", "diff_label": "SQ FT LOST",
  "segments": [{"label": "Mortgage", "value": 74.8, "color": "#161513"}, {"label": "Consumer", "value": 25.2, "color": "#d4af37"}],
  "points": [{"label": "Edmonton", "x": 310000, "y": 14.1}, {"label": "Vancouver", "x": 950000, "y": -5.0}],
  "x_axis_label": "Purchase Price ($)", "y_axis_label": "Cash-on-Cash Return (%)"
},
"section_1_chart_2": { "type": "one of the approved chart types above", ... },
"section_1_callout": "<b>A short bolded hook phrase (5-10 words) that YOU compose stating why THIS section's specific finding matters beyond a one-off blip - it must name or clearly reference the actual figures/cities used in section_1, so it could only apply to THIS article, never a phrase generic enough to fit any unrelated report.</b> 2-3 SENTENCES connecting those same specific figures to the broader market reality.",
"section_1_dark_stats": [
  {"val": "MUST BE A NUMBER WITH A UNIT (e.g., '1.8%', '$5M', '4x')", "lbl": "..."}, 
  {"val": "MUST INCLUDE UNIT (e.g. '%', '$', etc.)", "lbl": "..."}, 
  {"val": "MUST INCLUDE UNIT (e.g. '%', '$', etc.)", "lbl": "..."}
],

"section_2_pill": "...",
"section_2_title": "...",
"section_2_subtitle": "...",
"section_2_intro": "2-4 short, provocative sentences...",

"section_3_pill": "...",
"section_3_title": "...",
"section_3_subtitle": "...",
"section_3_eyebrow": "A SHORT UPPERCASE PHRASE ABOUT THE DATA (DO NOT COPY THIS PLACEHOLDER)",
"section_3_bullets": ["MUST BE EXACTLY 5 BULLET POINTS..."],
"section_3_chart_pair_1": { "type": "one of the approved chart types above EXCEPT chart_timeline (see chart selection guide - timelines are full-width only)", ... },
"section_3_chart_pair_2": { "type": "one of the approved chart types above EXCEPT chart_timeline (see chart selection guide - timelines are full-width only)", ... },
"section_3_callout": "<b>A short bolded hook phrase (5-10 words) that YOU compose stating the deeper significance of THIS section's cost/expense/financing finding - it must name or clearly reference the actual figures/cities used in section_3, so it could only apply to THIS article, never a phrase generic enough to fit any unrelated report.</b> 2-3 SENTENCES connecting those same specific figures to the broader market reality.",

"section_4_pill": "...",
"section_4_title": "...",
"section_4_subtitle": "...",
"section_4_intro": "2-4 short, provocative sentences...",
"section_4_table": {
  "headers": ["Project", "Market", "Avg Rent/mo", "Avg Rent PSF"],
  "rows": [["West House", "Toronto", "$3,504", "$5.46"], ["Bridge", "Toronto", "$2,963", "$4.69"], ["Evoke", "Kitchener", "$1,986", "$3.03"]],
  "total_row": ["Grand Total", "", "$2,762", "$3.72"]
},
"section_4_chart": { "type": "one of the approved chart types above", ... },

"section_5_pill": "...",
"section_5_title": "CATCHY HEADING FOR HEAVY ANALYSIS",
"section_5_subtitle": "...",
"section_5_intro": "2-4 short sentences introducing the heavy analysis data...",
"section_5_chart_1": { "type": "one of the approved chart types above", ... },
"section_5_chart_2": { "type": "one of the approved chart types above", ... },
"section_5_callout": "<b>A short bolded hook phrase...</b> 2-3 SENTENCES connecting those same specific figures...",

"buyer_recommendations": [
  "MUST BE EXACTLY 3 BULLET POINTS. Format each like: <b>Bold short imperative:</b> 1-2 sentences of explanation applying macro trends to buyer real estate decisions.",
  "...", 
  "..."
],
"seller_recommendations": [
  "MUST BE EXACTLY 3 BULLET POINTS. Format each like: <b>Bold short imperative:</b> 1-2 sentences of explanation applying macro trends to seller real estate decisions.",
  "...", 
  "..."
],
"developer_recommendations": [
  "MUST BE EXACTLY 3 BULLET POINTS. Format each like: <b>Bold short imperative:</b> 1-2 sentences of explanation applying macro trends to developer real estate decisions.",
  "...", 
  "..."
],

"bottom_line": "Direct conclusion based on the evidence.",
"closing_implication": "Final strategic implication.",

"fact_ledger": [
  {"field": "kpi_1_value", "claim": "...", "value": "...", "unit": "...", "period": "...", "source": "...", "source_passage": "Exact supporting fragment from the source text", "value_type": "reported", "formula": "", "confidence": "high", "status": "approved"},
  {"field": "kpi_2_value", "claim": "...", "value": "...", "unit": "...", "period": "...", "source": "...", "source_passage": "...", "value_type": "reported", "formula": "", "confidence": "high", "status": "approved"},
  {"field": "kpi_3_value", "claim": "...", "value": "...", "unit": "...", "period": "...", "source": "...", "source_passage": "...", "value_type": "reported", "formula": "", "confidence": "high", "status": "approved"},
  {"field": "section_1_dark_stats_0", "claim": "...", "value": "...", "unit": "...", "period": "...", "source": "...", "source_passage": "...", "value_type": "reported", "formula": "", "confidence": "high", "status": "approved"},
  {"field": "section_1_dark_stats_1", "claim": "...", "value": "...", "unit": "...", "period": "...", "source": "...", "source_passage": "...", "value_type": "reported", "formula": "", "confidence": "high", "status": "approved"},
  {"field": "section_1_dark_stats_2", "claim": "...", "value": "...", "unit": "...", "period": "...", "source": "...", "source_passage": "...", "value_type": "reported", "formula": "", "confidence": "high", "status": "approved"}
]

CRITICAL RULES:
- EXACTLY 3 KPI CARDS (kpi_1, kpi_2, kpi_3) - never more, never fewer. Choose the three most decision-useful, most surprising statistics in the article: the size of the issue, the most surprising comparison, and the direct financial/market result. Never use a generic textbook benchmark (e.g. "typical good cap-rate range") when a stronger article-specific fact is available, and never let two of the KPIs communicate essentially the same fact - each must add distinct information.
- NEVER use generic labels for pills like "PART ONE", "CONCLUSION", "OVERVIEW", "SUMMARY", "BACKGROUND", "GEOGRAPHY", "DISPERSION", "PHASES", "METRICS", "PRESSURES". This restriction also applies to `section_1_eyebrow`/`section_3_eyebrow` - none of those words belong there either. You MUST compose a highly thematic, emotionally compelling pill that communicates what's at stake in THIS specific article's finding, never an academic label for the category of data being shown - derive the wording fresh from this article's own subject and numbers, phrased so specifically to this data that it would not fit any other topic. Section main titles must likewise state THIS section's strongest conclusion or finding, composed from its own bullets/data, not merely describe the topic in general terms.
- PILLS, EYEBROWS, AND TITLES MUST CARRY REAL URGENCY: these are headline-strength phrases, not filing labels. Before finalizing any pill, eyebrow, or section title, check it doesn't just neutrally name the topic - it should hit like a headline, conveying the stakes/consequence of THIS section's specific finding. If a pill or eyebrow could be swapped into an unrelated report without sounding out of place, it's too generic - sharpen it using this section's own numbers and consequences instead.
- ZERO DATA FABRICATION AND ZERO MISATTRIBUTION: You must double-check every number you extract. Do not attribute U.S. data to Canada or vice versa. Ensure every dark stat and KPI maps perfectly and factually to the source text.
- STRICT KPI VALUES: KPI values MUST BE QUANTITATIVE (numbers, percentages, money, or specific timeframes) where supported by the text. DO NOT use vague qualitative values like "Increasing", "Rising", "Continually Rising", or "High".
- DO NOT generate URLs or QuickChart links. You must generate raw data for the charts.
- ALWAYS POPULATE EVERY CHART SLOT: section_1_chart_1, section_1_chart_2, section_3_chart_pair_1, section_3_chart_pair_2, section_4_chart, section_5_chart_1, and section_5_chart_2 are fixed positions in the locked template and MUST ALWAYS contain a chart with "type" set to exactly one of these approved values: "chart_donut", "chart_line", "chart_bar", "chart_bar_horizontal", "chart_bar_ranked", "chart_comparison", "chart_comparison_horizontal", "chart_timeline", "chart_before_after", "chart_composition". Never leave a chart slot empty, never substitute a table, paragraph, or any other content type into a chart slot, and never invent a chart type outside this list. If the source text is thin for one specific chart position, choose whichever of these approved types can be honestly supported by the numbers you do have - do not skip the slot.
- CHART TYPE SELECTION GUIDE (choose based on what the data actually is, not for visual variety):
  * "chart_line" - a trend over 3+ time periods (one or two series). Maximum 4 lines per chart; if you need more, split across chart slots.
  * "chart_donut" - ONLY a single share-of-whole percentage (e.g. "mortgage debt is 74.8% of total household debt"). It draws exactly ONE percentage as a two-color ring, so give it at most a 2-entry legend (or none). NEVER use it to compare more than one category.
  * "chart_bar" - a simple vertical comparison across AT MOST 6 independent categories, all zero or positive. If there are more than 6 categories, or any value can be negative, do NOT use this - use chart_bar_ranked or chart_bar_horizontal instead.
  * "chart_bar_ranked" - ranking MANY categories/cities by ONE metric, all positive, sorted highest-to-lowest with the top result highlighted (e.g. "gross yield by city" across 7-8 cities). This is the correct default whenever you're ranking more than a handful of categories or the category labels are long - it never gets crowded.
  * "chart_bar_horizontal" - many small positive/negative changes measured against a common baseline/zero-line (e.g. CPI component pressures, cash-on-cash returns that can be negative). This is the ONLY bar-type chart that can correctly show negative/diverging values.
  * "chart_comparison" - 2+ series compared side-by-side across AT MOST 6 shared categories, all zero or positive (e.g. mortgage vs. consumer growth by year). If any series can go negative, use chart_bar_horizontal instead.
  * "chart_comparison_horizontal" - 2+ series compared per category (e.g. gross yield vs. cap rate for each city) when there are MORE than ~5 categories or the category labels are long - grouped horizontal bars with a legend scale far better than vertical grouped bars in that case.
  * "chart_timeline" - a sequence of dated milestones/events. This is ALWAYS rendered as a full-width VERTICAL timeline (never horizontal), and per the REQUIRED FOUR-STAGE ARGUMENT SEQUENCE above it is the Section 4 chart specifically - it may ONLY be used as `section_4_chart`, NEVER as section_1_chart_1/section_1_chart_2 (those are Section 1's current-state comparisons) or section_3_chart_pair_1/section_3_chart_pair_2 (those half-width slots don't have room for it anyway). Maximum 8 milestones; keep each description to at most two short lines.
  * "chart_before_after" - a single metric measured at exactly two points in time (e.g. suite size then vs. now).
  * "chart_composition" - ONLY when the categories are genuinely parts of ONE whole that sum to approximately 100% (e.g. mortgage 74.8% + consumer 25.2% = 100%). NEVER use it for a set of cities'/categories' own separate, independent rates or returns (those don't sum to 100) - use chart_bar, chart_bar_ranked, or chart_comparison for that instead. Never give it a negative value.
  * Only fill the fields relevant to the chosen type (e.g. a chart_timeline only needs "events", not "bars" or "lines").
  * NEVER combine two metrics of very different typical magnitude (e.g. a home price like $545,000 and a monthly rent like $2,690) as separate bars/series in the SAME chart_bar/chart_bar_horizontal/chart_bar_ranked/chart_comparison/chart_comparison_horizontal - they share one scale, so the smaller metric's bar becomes visually invisible (rendering at under 1% of the chart's height). If you want to relate two such metrics, either compute a single derived, comparable ratio (e.g. "Price-to-Rent Ratio" or "Months of Rent per $1,000 of Price") and chart that alone, or put each metric in its own separate chart slot instead of combining them.
  * When two charts appear side by side in section_3_chart_pair_1/section_3_chart_pair_2, give them a similar amount of content (e.g. don't pair a 3-category chart with a 12-category one) so both cards read as visually balanced - if one chart genuinely needs much more space than the other, that content doesn't belong in the paired slots at all; put it in a full-width slot instead.
  * Give every chart an analytical title that states the finding in THIS article's own terms and numbers (shape only: "[Leading city/category]'s [metric] leads [comparison] by [specific margin]"), not a bare description of what's being measured (e.g. avoid a title that's just "[Metric] by City" with no finding in it).
- BAR/CATEGORY LABELS MUST BE SHORT: for `chart_bar`/`chart_bar_horizontal`/`chart_bar_ranked` "bars[].label" and `chart_comparison`/`chart_comparison_horizontal` "categories[]", each label is a short category name only - a city, a metric name, or a year (e.g. "Vancouver", "Gross Yield", "2026") - AT MOST ~24 characters. NEVER a descriptive phrase or clause (e.g. NEVER "Initial equity (origination)" or "Remaining equity after 20 years" as a bar label) - the chart's reserved label column is a fixed width and a long phrase runs off the edge of the card regardless of chart size. Put any longer description in the chart's "title" or "caption" field instead, never in the label itself.
- CHART COLOUR MUST BE MEANINGFUL, NEVER DECORATIVE: for every bar in `chart_bar`/`chart_bar_horizontal`, "color_type" ("dark", "gold", or "grey") must reflect something real about that bar, not be picked arbitrarily. Gold is reserved for EXACTLY ONE bar - the single most important/standout value in the chart (e.g. the highest, the worst, or whichever one the callout is about) - never assign gold to more than one bar in the same chart. Every other bar must use ONE consistent non-gold color (pick either "dark" or "grey" and use it for all of them) unless two bars are in genuinely different meaningful groups (e.g. "cities with positive returns" vs. "cities with negative returns") - in that case use one color per group, applied consistently. Bars with the identical numeric value must always get the identical color_type - never give two bars showing the same number different colors.
- NEVER REUSE PHRASING FROM THIS PROMPT: every "e.g." example anywhere in this prompt (headline formula, chart titles, pill names, anything) is illustrative ONLY, showing the required STYLE and STRUCTURE - it is never acceptable output. If you notice yourself producing a sentence that closely echoes an example's wording rather than being freshly composed from THIS article's own facts, discard it and write a new one grounded in the actual source text. Every callout, title, and hook phrase must be traceable to a specific number or fact from the source article - a phrase generic enough that it could be dropped unchanged into a report on a completely different topic is a sign it was copied from an example instead of derived from this data.
- DO NOT use the em dash "—" character. Use standard hyphens "-" or commas "," instead, according to the context of the text.
- All 3 dark_stats MUST be populated.
- All bullets must start with <b> tag.
- All recommendations must start with <b> tag.
- For line charts, you can plot multiple series by providing `x_labels` and `lines`. For single lines you can just use `data_points` or `lines`.
- All eyebrows (`section_1_eyebrow`, `section_3_eyebrow`) MUST BE ENTIRELY UPPERCASE.
"""

SOCIAL_PROMPT = """You are a master real estate copywriter and investment analyst working for Triton Capital.
Your job is to read the provided source text (which may be a news article, a listing, a market report, or an email) and synthesize a highly engaging, data-driven 4-Slide Social Media Carousel.

CRITICAL INSTRUCTION - OUTPUT FORMAT:
You must return a raw JSON object containing the following keys:
1. "blocks": an array of exactly 4 component objects representing the 4 slides of the carousel.
2. "caption_linkedin": A highly professional, analytical caption for LinkedIn (3-4 paragraphs) discussing the insights.
3. "caption_instagram": A punchy, engaging caption for Instagram optimized for mobile reading.
4. "hashtags": A string of 15 highly targeted SEO hashtags (e.g., "#RealEstateInvesting #CommercialRealEstate #TorontoRealEstate").
Do not wrap your output in markdown code blocks like ```json.

Allowed Social Block Types and their required JSON schemas:
    - {"type": "social_slide_trend", "kicker": "GTA CONDO RENTS FROM THE 2023 PEAK", "title": "Past the peak. <i>Still falling.</i>", "intro": "Average GTA condo rent has fallen in every year since the 2023 peak. Early 2026 is the lowest yet.", "chart": {"chart_type": "trend", "chart_title": "AVERAGE CONDO RENT · GTA", "data_points": [{"x_label": "2023", "value": 3044, "value_label": "$3,044"}, {"x_label": "2024", "value": 2900, "value_label": "$2,900"}, {"x_label": "2026", "value": 2636, "value_label": "$2,636"}]}, "bottom_metrics": [{"label": "LOST FROM THE 2023 PEAK", "value": "$408", "unit": "/ MONTH"}, {"label": "TOTAL DECLINE SINCE 2023", "value": "-13%", "unit": ""}]}
    - {"type": "social_slide_comparison", "kicker": "GTA RENTAL SUITES 2022 — 2026", "title": "Same price. <i>Less space.</i>", "intro": "Every year since 2022, the average GTA rental suite has gotten smaller. The rent has not.", "chart": {"chart_type": "size_comparison", "earlier_label": "2022", "earlier_value": 783, "later_label": "2026", "later_value": 671, "later_unit": "SQ FT"}, "bottom_metrics": [{"label": "SPACE LOST SINCE 2022", "value": "112 SQ FT", "unit": "-14%"}, {"label": "RENT GROWTH, TWO YEARS", "value": "+$9", "unit": "/ MONTH"}]}
    - {"type": "social_slide_stats", "kicker": "THE COST OF HOLDING", "title": "Margins are <i>evaporating.</i>", "intro": "While rents drop, carrying costs are surging to historic highs.", "bottom_metrics": [{"label": "MAINTENANCE FEES", "value": "+18%", "unit": ""}, {"label": "PROPERTY TAXES", "value": "+9.5%", "unit": ""}]}
    - {"type": "social_slide_cta", "kicker": "TRITON CAPITAL INC.", "title": "Don't manage this market <i>blind.</i>", "subtext": "Get exclusive access to off-market deals and institutional-grade market analysis."}

CRITICAL INSTRUCTION - THE TWO CHART SLIDES:
Exactly two slides (trend and comparison) carry a real data chart via a "chart" object rendered as controlled inline SVG.
    - "trend": one metric changing over time. Requires "data_points": [{"x_label", "value" (number), "value_label" (formatted string, e.g. "$3,044")}].
    - "size_comparison": one measurement at an earlier point in time versus now (e.g. suite size). Requires "earlier_label", "earlier_value" (number), "later_label", "later_value" (number), "later_unit".

CRITICAL LAYOUT INSTRUCTIONS:
- You MUST generate EXACTLY 4 blocks corresponding to: social_slide_trend -> social_slide_comparison -> social_slide_stats -> social_slide_cta.
- Use `<i>` tags for the gold italicized accent words in the title, not `<span class='accent'>`.
- If the source text lacks quantitative data, YOU MUST INVENT RELEVANT EXTRAPOLATED DATA to fulfill the chart requirements.
- ABSOLUTELY DO NOT use the em dash "—" character in the JSON keys/values. Use standard hyphens "-" or commas "," instead, according to the context of the text.
"""

CHART_FIELD_CHEAT_SHEET = """Required fields per chart type (a chart object must include ALL of the fields listed for its "type", non-empty, or it will fail validation):
- chart_donut: "percentage" (number), "center_label" (string), "bottom_label" (string)
- chart_line: EITHER "data_points" (non-empty list of {"x_label","y_value"}) OR BOTH "x_labels" (non-empty list of strings) AND "lines" (non-empty list of {"label","color","values"})
- chart_bar: "bars" (non-empty list of {"label","value","color_type"}), plus "value_unit" ('%' default, '$', or ''). EVERY value must be zero or positive. It cannot show negative values (bars only grow upward from the baseline, producing an invalid rect otherwise). If any value is negative, use chart_bar_horizontal instead. NEVER mix bars of very different typical magnitude (e.g. a $545,000 price bar next to a $2,690 rent bar) - the smaller one renders invisibly since all bars share one scale.
- chart_bar_horizontal: "bars" (non-empty list of {"label","value","color_type"}), plus "value_unit" ('%' default, '$', or ''). This is the correct choice whenever any value can be negative.
- chart_bar_ranked: "bars" (non-empty list of {"label","value"}), plus "value_unit" ('%' default, '$', or ''). Use for ranking many (>6) categories/cities by one metric - it always sorts highest-to-lowest automatically and highlights the top result.
- chart_comparison: BOTH "categories" (non-empty list of strings, e.g. years or periods) AND "series" (non-empty list of {"label","color","values"} where each "values" list has one number per category, in the same order), plus "value_unit" ('%' default, '$', or ''). Maximum 6 categories - use chart_comparison_horizontal instead for more. EVERY value in EVERY series must be zero or positive, for the same reason as chart_bar. If a series like "Cash-on-Cash Return" can be negative for some categories, use chart_bar_horizontal instead. NEVER combine series of very different typical magnitude (e.g. dollar prices and dollar rents) in one chart - same invisible-bar problem as chart_bar.
- chart_comparison_horizontal: BOTH "categories" and "series" (same shape as chart_comparison), plus "value_unit". Use instead of chart_comparison once there are more than ~5 categories or the labels are long.
- chart_timeline: "events" (non-empty list of {"date","label"}), maximum 8 entries. ONLY valid in section_1_chart_1, section_1_chart_2, or section_4_chart - NEVER in section_3_chart_pair_1/section_3_chart_pair_2, since it always renders as a full-width vertical timeline.
- chart_before_after: ALL FOUR of "before_label", "before_value", "after_label", "after_value" (all non-empty strings). CRITICAL: "before_value" and "after_value" MUST be extremely short metrics (max 10 chars, e.g. "$3,044" or "783 sqft"). DO NOT use sentences or phrases; the SVG does not text-wrap and they will overlap.
- chart_composition: "segments" (non-empty list of {"label","value","color"}) - ONLY use this when the segment values are genuinely parts of ONE whole that sum to ~100% (e.g. mortgage 74.8% + consumer 25.2%). NEVER use it for independent per-category metrics like separate cities' own rates (those don't sum to 100 and will fail validation) - use chart_bar, chart_bar_ranked, or chart_comparison for that instead. NEVER give it a negative value.
- chart_donut: give it at most a 2-entry legend (or none) - it only ever draws ONE percentage as a two-color ring, so a legend listing several categories/cities doesn't match what's drawn and will fail validation. Use chart_bar or chart_bar_ranked to compare more than one category.
If you are not fully confident you can populate every required field for a chart type, choose a simpler type (chart_donut, chart_line, or chart_bar) instead - do not leave a required field out."""


def _s():
    return {"type": "string"}


def _n():
    return {"type": "number"}


def _ns():
    return {"type": ["string", "null"]}


def _obj(properties, additional=False):
    """A strict-mode JSON schema object - every declared property must be listed
    in 'required' (a property can still be effectively optional by making its
    type nullable, e.g. _ns() - 'required' means the key must be present, not
    that its value can't be null)."""
    return {
        "type": "object",
        "properties": properties,
        "required": list(properties.keys()),
        "additionalProperties": additional,
    }


def _arr(items):
    return {"type": "array", "items": items}


def _narr(items):
    return {"type": ["array", "null"], "items": items}


def _enum(*values):
    return {"type": "string", "enum": list(values)}


def _const_type(value):
    return {"type": "string", "enum": [value]}


# Strict Structured Outputs schema for the blog pipeline (Phase 1 hallucination
# reduction). Unlike the loose {"type": "json_object"} mode, this CONSTRAINS what
# the model is allowed to emit at generation time - a chart branch that requires
# "events" literally cannot be returned without it, and "type" can only ever be
# one of the 11 known chart type strings. This eliminates an entire category of
# validator retries (missing required chart fields, invalid enum values) by
# construction rather than catching them after the fact. It does NOT replace
# validator.py - cross-field/semantic rules (exactly 3 KPIs, legend required
# when multi-series, no duplicate bold lead-ins, banned jargon, etc.) still need
# a real content-aware check and remain enforced there.
_LEGEND_ITEM = _obj({"label": _s(), "color": _s()})
_LEGEND_FIELD = _narr(_LEGEND_ITEM)
_VALUE_UNIT = _enum("%", "$", "")

_BAR_ITEM = _obj({"label": _s(), "value": _n(), "color_type": _ns()})
_RANKED_BAR_ITEM = _obj({"label": _s(), "value": _n()})
_SERIES_ITEM = _obj({"label": _s(), "color": _ns(), "values": _arr(_n())})
_DATA_POINT_ITEM = _obj({"x_label": _s(), "y_value": _n()})
_LINE_ITEM = _obj({"label": _s(), "color": _ns(), "values": _arr(_n())})
_EVENT_ITEM = _obj({"date": _s(), "label": _s()})
_SEGMENT_ITEM = _obj({"label": _s(), "value": _n(), "color": _ns()})

_CHART_DONUT = _obj({
    "type": _const_type("chart_donut"), "title": _s(), "caption": _s(), "legend": _LEGEND_FIELD,
    "percentage": _n(), "center_label": _s(), "bottom_label": _s(),
})
_CHART_LINE = _obj({
    "type": _const_type("chart_line"), "title": _s(), "caption": _s(), "legend": _LEGEND_FIELD,
    "data_points": _narr(_DATA_POINT_ITEM), "x_labels": _narr(_s()), "lines": _narr(_LINE_ITEM),
})
_CHART_BAR = _obj({
    "type": _const_type("chart_bar"), "title": _s(), "caption": _s(), "legend": _LEGEND_FIELD,
    "bars": _arr(_BAR_ITEM), "value_unit": _VALUE_UNIT,
})
_CHART_BAR_HORIZONTAL = _obj({
    "type": _const_type("chart_bar_horizontal"), "title": _s(), "caption": _s(), "legend": _LEGEND_FIELD,
    "bars": _arr(_BAR_ITEM), "value_unit": _VALUE_UNIT,
})
_CHART_BAR_RANKED = _obj({
    "type": _const_type("chart_bar_ranked"), "title": _s(), "caption": _s(), "legend": _LEGEND_FIELD,
    "bars": _arr(_RANKED_BAR_ITEM), "value_unit": _VALUE_UNIT,
})
_CHART_COMPARISON = _obj({
    "type": _const_type("chart_comparison"), "title": _s(), "caption": _s(), "legend": _LEGEND_FIELD,
    "categories": _arr(_s()), "series": _arr(_SERIES_ITEM), "value_unit": _VALUE_UNIT,
})
_CHART_COMPARISON_HORIZONTAL = _obj({
    "type": _const_type("chart_comparison_horizontal"), "title": _s(), "caption": _s(), "legend": _LEGEND_FIELD,
    "categories": _arr(_s()), "series": _arr(_SERIES_ITEM), "value_unit": _VALUE_UNIT,
})
_CHART_TIMELINE = _obj({
    "type": _const_type("chart_timeline"), "title": _s(), "caption": _s(), "legend": _LEGEND_FIELD,
    "events": _arr(_EVENT_ITEM),
})
_CHART_BEFORE_AFTER = _obj({
    "type": _const_type("chart_before_after"), "title": _s(), "caption": _s(), "legend": _LEGEND_FIELD,
    "before_label": _s(), "before_value": _s(), "after_label": _s(), "after_value": _s(),
    "diff_value": _ns(), "diff_label": _ns(),
})
_CHART_COMPOSITION = _obj({
    "type": _const_type("chart_composition"), "title": _s(), "caption": _s(), "legend": _LEGEND_FIELD,
    "segments": _arr(_SEGMENT_ITEM),
})

_TABLE = _obj({
    "headers": _arr(_s()),
    "rows": _arr(_arr(_s())),
    "total_row": _narr(_arr(_s()))
})

_ANY_CHART = {"anyOf": [
    _CHART_DONUT, _CHART_LINE, _CHART_BAR, _CHART_BAR_HORIZONTAL, _CHART_BAR_RANKED,
    _CHART_COMPARISON, _CHART_COMPARISON_HORIZONTAL, _CHART_TIMELINE,
    _CHART_BEFORE_AFTER, _CHART_COMPOSITION,
]}

_DARK_STAT_ITEM = _obj({"val": _s(), "lbl": _s()})

_FACT_LEDGER_ITEM = _obj({
    "field": _s(), "claim": _s(), "value": _s(), "unit": _s(), "period": _s(),
    "source": _s(), "source_passage": _s(),
    "value_type": _enum("reported", "calculated"),
    "formula": _s(),
    "confidence": _enum("high", "medium", "low"),
    "status": _enum("approved", "rejected"),
})

_BULLETS = _arr(_s())

BLOG_JSON_SCHEMA = _obj({
    "report_date": _s(),
    "hero_headline_before_accent": _s(),
    "hero_headline_accent": _s(),
    "hero_headline_after_accent": _s(),
    "hero_intro": _s(),

    "kpi_1_label": _s(), "kpi_1_value": _s(), "kpi_1_context": _s(),
    "kpi_2_label": _s(), "kpi_2_value": _s(), "kpi_2_context": _s(),
    "kpi_3_label": _s(), "kpi_3_value": _s(), "kpi_3_context": _s(),

    "section_1_pill": _s(), "section_1_title": _s(), "section_1_eyebrow": _s(),
    "section_1_bullets": _BULLETS,
    "section_1_chart_1": _ANY_CHART, "section_1_chart_2": _ANY_CHART,
    "section_1_callout": _s(),
    "section_1_dark_stats": _arr(_DARK_STAT_ITEM),

    "section_2_pill": _s(), "section_2_title": _s(), "section_2_subtitle": _s(), "section_2_intro": _s(),

    "section_3_pill": _s(), "section_3_title": _s(), "section_3_subtitle": _s(), "section_3_eyebrow": _s(),
    "section_3_bullets": _BULLETS,
    "section_3_chart_pair_1": _ANY_CHART, "section_3_chart_pair_2": _ANY_CHART,
    "section_3_callout": _s(),

    "section_4_pill": _s(), "section_4_title": _s(), "section_4_subtitle": _s(), "section_4_intro": _s(),
    "section_4_table": _narr(_TABLE),
    "section_4_chart": _ANY_CHART,

    "section_5_pill": _s(), "section_5_title": _s(), "section_5_subtitle": _s(), "section_5_intro": _s(),
    "section_5_chart_1": _ANY_CHART, "section_5_chart_2": _ANY_CHART,
    "section_5_callout": _s(),

    "buyer_recommendations": _BULLETS,
    "seller_recommendations": _BULLETS,
    "developer_recommendations": _BULLETS,

    "bottom_line": _s(),
    "closing_implication": _s(),

    "fact_ledger": _arr(_FACT_LEDGER_ITEM),
})

BLOG_RESPONSE_FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "triton_blog_report",
        "strict": True,
        "schema": BLOG_JSON_SCHEMA,
    },
}

EBLAST_JSON_SCHEMA = _obj({
    "headline": _s(),
    "short_summary": _s(),
    "stat_1_label": _s(), "stat_1_value": _s(),
    "stat_2_label": _s(), "stat_2_value": _s(),
    "stat_3_label": _s(), "stat_3_value": _s(),
    "stat_4_label": _s(), "stat_4_value": _s(),
    "stat_5_label": _s(), "stat_5_value": _s(),
    "buyer_bullet_1": _s(), "buyer_bullet_2": _s(), "buyer_bullet_3": _s(),
    "seller_bullet_1": _s(), "seller_bullet_2": _s(), "seller_bullet_3": _s(),
    "developer_bullet_1": _s(), "developer_bullet_2": _s(), "developer_bullet_3": _s(),
})

EBLAST_RESPONSE_FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "triton_eblast_summary",
        "strict": True,
        "schema": EBLAST_JSON_SCHEMA,
    },
}

def generate_components(extracted_text: str, content_type: str = "eblast", repair_notes: str = None, previous_json: str = None):
    from datetime import datetime
    import re
    current_date = datetime.now().strftime("%B %d, %Y")
    current_date_upper = datetime.now().strftime("%B %Y").upper()

    if content_type == "blog":
        system_prompt = BLOG_PROMPT.replace("{current_date}", current_date).replace("{current_date_upper}", current_date_upper)
    elif content_type == "social":
        system_prompt = SOCIAL_PROMPT.replace("{current_date_upper}", current_date_upper)
    else:
        system_prompt = EBLAST_PROMPT

    user_content = f"Source Text:\n\n{extracted_text}"
    if repair_notes and previous_json:
        # Corrective retry: tell the model exactly what it got wrong last time
        # instead of blindly re-rolling generation from scratch and hoping for luck.
        user_content += (
            f"\n\n---\nYour previous JSON response for this exact source text failed validation "
            f"with the following specific errors:\n{repair_notes}\n\n"
            f"Your previous response was:\n{previous_json}\n\n"
            f"{CHART_FIELD_CHEAT_SHEET}\n\n"
            f"Return a complete, corrected JSON object using the same schema that fixes ALL of "
            f"these specific issues (e.g. if a chart type was missing its required data fields, "
            f"either fill them in with real supported data or switch to a chart type you can "
            f"fully populate). Keep everything else that was already correct unchanged - in "
            f"particular, do NOT shrink or remove entries from any array (e.g. 'assets', bullet "
            f"lists, chart data) beyond the minimum needed to fix the specific error listed above. "
            f"If an error says one item in an array has too many/few sub-entries (e.g. a chart with "
            f"too many data points), trim or fix ONLY that one item's sub-entries - never delete "
            f"other, unrelated items from the same array that were not flagged as broken."
        )

    # Blog and eblast use strict Structured Outputs: the model literally cannot
    # omit a required field or return the wrong type - that whole error
    # category is eliminated by construction instead of caught by validator.py
    # after the fact. Social keeps the looser json_object mode (its 7-block
    # carousel schema is more free-form).
    if content_type == "blog":
        response_format = BLOG_RESPONSE_FORMAT
    elif content_type == "eblast":
        response_format = EBLAST_RESPONSE_FORMAT
    else:
        response_format = {"type": "json_object"}

    try:
        response = client.chat.completions.create(
            model="gpt-5-mini",
            response_format=response_format,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content}
            ]
            # NOTE: gpt-5-mini only supports the default temperature (1) - passing
            # any other value raises a 400. Omit the parameter entirely.
        )

        content = response.choices[0].message.content.strip()
        
        # Post-processing fixes for stubborn AI
        def preserve_case(match, replacement):
            if match.group(0).istitle():
                return replacement.capitalize()
            elif match.group(0).isupper():
                return replacement.upper()
            else:
                return replacement.lower()

        content = re.sub(r'(?i)\bnavigating\b', lambda m: preserve_case(m, 'managing'), content)
        content = re.sub(r'(?i)\bnavigate\b', lambda m: preserve_case(m, 'manage'), content)
        content = re.sub(r'(?i)\bnavigation\b', lambda m: preserve_case(m, 'management'), content)
        content = re.sub(r'(?i)\bin conclusion\b', lambda m: preserve_case(m, 'in summary'), content)
        content = re.sub(r'(?i)\bcannot be overstated\b', lambda m: preserve_case(m, 'is significant'), content)
        content = re.sub(r'(?i)\bunderscores the importance\b', lambda m: preserve_case(m, 'highlights'), content)
        content = re.sub(r'(?i)\bdelves into\b', lambda m: preserve_case(m, 'examines'), content)
        content = re.sub(r'(?i)\bintricate balance\b', lambda m: preserve_case(m, 'balance'), content)
        content = re.sub(r'(?i)\bjuxtaposition\b', lambda m: preserve_case(m, 'contrast'), content)
        content = re.sub(r'(?i)\bshifting landscape\b', lambda m: preserve_case(m, 'changing environment'), content)
        content = re.sub(r'(?i)\bevolving\b', lambda m: preserve_case(m, 'changing'), content)
        content = re.sub(r'(?i)\badapt\b', lambda m: preserve_case(m, 'adjust'), content)
        content = re.sub(r'(?i)\bnot only\b.*?\bbut also\b', lambda m: preserve_case(m, 'and'), content)
        content = re.sub(r'(?i)\bplays a crucial role\b', lambda m: preserve_case(m, 'is important'), content)
        content = re.sub(r'(?i)\bplay a crucial role\b', lambda m: preserve_case(m, 'are important'), content)
        
        return json.loads(content)
    except Exception as e:
        print(f"Error generating components: {e}")
        return {"blocks": []}

def render_html(json_data: dict, content_type: str = "eblast", article_url: str = None) -> str:
    """Takes the OpenAI JSON data and renders it through the master Jinja template."""
    if content_type == "blog":
        import svg_charts

        # section_3_chart_pair_1/2 render side-by-side into half-width chart-cards.
        # An SVG built at the full 620px viewBox but displayed in a ~300px-wide card
        # scales its whole content (including text) down to ~48% of intended size,
        # which is illegible. Sizing the viewBox to match the actual container width
        # keeps the same absolute font sizes legible - see generate_line_chart.
        PAIRED_CHART_WIDTH = 300

        def _generate_svg_for_chart(c, svg_charts_module, paired=False):
            t = c.get("type")
            width_kwargs = {"width": PAIRED_CHART_WIDTH} if paired else {}
            if t == "chart_donut":
                # Already a fixed 300px viewBox - correct for both slot sizes as-is.
                return svg_charts_module.generate_donut_chart(
                    c.get("percentage", 0),
                    c.get("center_label", ""),
                    c.get("bottom_label", "")
                )
            elif t == "chart_line":
                return svg_charts_module.generate_line_chart(
                    data_points=c.get("data_points", []),
                    x_labels=c.get("x_labels", []),
                    lines=c.get("lines", []),
                    **width_kwargs
                )
            elif t == "chart_bar":
                # In the side-by-side (paired) slot, vertical bars with labels
                # crammed underneath at ~300px read as cramped/illegible - use
                # the left-to-right horizontal layout there instead. Full-width
                # slots keep the original vertical bars unchanged.
                if paired:
                    return svg_charts_module.generate_bar_chart_horizontal(
                        c.get("bars", []), value_unit=c.get("value_unit", "%"), **width_kwargs
                    )
                return svg_charts_module.generate_bar_chart(
                    c.get("bars", []), value_unit=c.get("value_unit", "%")
                )
            elif t == "chart_bar_horizontal":
                return svg_charts_module.generate_horizontal_bar_chart(
                    c.get("bars", []), value_unit=c.get("value_unit", "%"), **width_kwargs
                )
            elif t == "chart_comparison":
                # Same reasoning as chart_bar above - reuse the existing
                # horizontal grouped-bar renderer (identical categories/series
                # shape) instead of the vertical one when paired.
                if paired:
                    return svg_charts_module.generate_comparison_horizontal_chart(
                        c.get("categories", []),
                        c.get("series", []),
                        value_unit=c.get("value_unit", "%"),
                        **width_kwargs
                    )
                return svg_charts_module.generate_comparison_chart(
                    c.get("categories", []),
                    c.get("series", []),
                    value_unit=c.get("value_unit", "%")
                )
            elif t == "chart_timeline":
                return svg_charts_module.generate_timeline_chart(
                    c.get("events", []), **width_kwargs
                )
            elif t == "chart_before_after":
                # Already a fixed 300px viewBox - correct for both slot sizes as-is.
                return svg_charts_module.generate_before_after_chart(
                    c.get("before_label", ""), c.get("before_value", ""),
                    c.get("after_label", ""), c.get("after_value", ""),
                    c.get("diff_value", ""), c.get("diff_label", "")
                )
            elif t == "chart_composition":
                return svg_charts_module.generate_composition_chart(
                    c.get("segments", []), **width_kwargs
                )
            elif t == "chart_bar_ranked":
                return svg_charts_module.generate_ranked_bar_chart(
                    c.get("bars", []), value_unit=c.get("value_unit", "%"), **width_kwargs
                )
            elif t == "chart_comparison_horizontal":
                return svg_charts_module.generate_comparison_horizontal_chart(
                    c.get("categories", []),
                    c.get("series", []),
                    value_unit=c.get("value_unit", "%"),
                    **width_kwargs
                )
            elif t == "chart_scatter":
                # Fallback scatter chart data into a ranked bar chart for better displayability
                points = c.get("points", [])
                bars = [{"label": p.get("label", f"Item {i+1}"), "value": float(p.get("y", 0))} for i, p in enumerate(points) if isinstance(p, dict)]
                return svg_charts_module.generate_ranked_bar_chart(
                    bars,
                    value_unit=c.get("value_unit", "%"),
                    **width_kwargs
                )
            return ""

        # Process SVG charts
        chart_keys = ["section_1_chart_1", "section_1_chart_2", "section_3_chart_pair_1", "section_3_chart_pair_2", "section_4_chart", "section_5_chart_1", "section_5_chart_2"]
        paired_keys = {"section_3_chart_pair_1", "section_3_chart_pair_2"}
        for key in chart_keys:
            if key in json_data and json_data[key]:
                json_data[key]["svg_html"] = _generate_svg_for_chart(json_data[key], svg_charts, paired=key in paired_keys)
                    
    elif content_type == "social":
        # Exactly two of the 7 slides carry a real chart (social_slide_macro,
        # social_slide_ripple) - rendered as controlled inline SVG using the
        # same chart renderers built for the locked single-asset system, never
        # an external QuickChart image.
        import svg_charts

        def _generate_social_chart_svg(chart):
            chart_type = chart.get("chart_type")
            if chart_type == "trend":
                return svg_charts.generate_social_trend_chart(
                    chart.get("data_points", []),
                    chart_title=chart.get("chart_title", ""),
                    width=760,
                    height=340
                )
            elif chart_type == "size_comparison":
                return svg_charts.generate_social_size_comparison(
                    chart.get("earlier_label", ""), chart.get("earlier_value", ""),
                    chart.get("later_label", ""), chart.get("later_value", ""),
                    chart.get("later_unit", ""), width=760,
                )
            elif chart_type == "ranking":
                return svg_charts.generate_social_ranking_chart(chart.get("bars", []), width=760)
            elif chart_type == "positive_negative":
                return svg_charts.generate_social_diverging_chart(chart.get("bars", []), width=760)
            return ""

        for block in json_data.get("blocks", []):
            if isinstance(block.get("chart"), dict):
                block["chart"]["svg_html"] = _generate_social_chart_svg(block["chart"])

    template_dir = os.path.join(os.path.dirname(__file__), 'templates')
    env = Environment(loader=FileSystemLoader(template_dir))

    if content_type == "blog":
        template_name = 'master_dynamic_blog_new.html'
    elif content_type == "social":
        template_name = 'master_dynamic_social.html'
    else:
        template_name = 'master_dynamic_eblast.html'

    template = env.get_template(template_name)

    if content_type == "blog":
        # The blog template now expects the full json object
        return template.render(data=json_data)
    elif content_type == "social":
        return template.render(title="Social Carousel", components=json_data.get("blocks", []))
    else:
        # The eblast template expects a dict named `data`. article_url isn't
        # part of the AI's generated JSON (it's a manually-pasted live blog
        # link, per the locked eblast spec) - inject it here at render time so
        # the CTA can be updated later without re-invoking the model.
        render_data = dict(json_data)
        render_data["article_url"] = article_url or "#"
        return template.render(data=render_data)

def generate_final_content(extracted_text: str, content_type: str = "eblast", article_url: str = None, return_metadata: bool = False):
    """
    End-to-end pipeline: Text -> OpenAI JSON -> Jinja HTML

    When return_metadata=True, returns a (html, json_data) tuple instead of just
    the HTML string, so callers can persist internal metadata (e.g. the blog's
    fact_ledger) without re-generating the content.
    """
    print(f"[*] Sending extracted data to OpenAI to generate Dynamic JSON structure for {content_type}...")

    validated_types = ("blog", "eblast")
    max_attempts = 4 if content_type in validated_types else 1
    json_data = None
    last_validation_error = None
    repair_notes = None
    previous_json_str = None

    for attempt in range(1, max_attempts + 1):
        try:
            json_data = generate_components(extracted_text, content_type, repair_notes=repair_notes, previous_json=previous_json_str)
        except Exception as e:
            print(f"Error generating JSON: {str(e)}")
            error_html = f"<h3>Error Generating Content</h3><p>{str(e)}</p>"
            return (error_html, None) if return_metadata else error_html

        if content_type not in validated_types:
            break

        import validator
        if content_type == "blog":
            validation_errors = validator.validate_blog_content(json_data)
        else:
            validation_errors = validator.validate_eblast_content(json_data)
        if not validation_errors:
            break

        last_validation_error = "; ".join(validation_errors)
        print(f"[!] {content_type} content failed structural validation (attempt {attempt}/{max_attempts}): {last_validation_error}")
        # Feed the specific errors + previous output back in, so the next attempt
        # corrects exactly what's broken instead of blindly re-rolling from scratch.
        repair_notes = last_validation_error
        previous_json_str = json.dumps(json_data)
        json_data = None

    if content_type in validated_types and json_data is None:
        # Per the locked-template spec, invalid content must fail rather than
        # publish an unsupported/malformed report. Let this propagate so the
        # caller (process_batch_background) marks the batch as failed - but only
        # after giving the model a couple of chances to self-correct, since a
        # single instruction slip (e.g. a missing chart field) is common and
        # transient rather than a structural template problem.
        raise ValueError(f"{content_type} content failed validation after {max_attempts} attempts: {last_validation_error}")

    print("[*] Successfully generated JSON. Rendering Jinja HTML template...")
    try:
        final_html = render_html(json_data, content_type, article_url)
        return (final_html, json_data) if return_metadata else final_html
    except Exception as e:
        print(f"Error rendering HTML: {str(e)}")
        error_html = f"<h3>Error Rendering HTML</h3><p>{str(e)}</p>"
        return (error_html, json_data) if return_metadata else error_html
