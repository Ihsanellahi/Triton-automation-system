import math
import re
from typing import List, Dict

_numeric_prefix = re.compile(r"[-+]?[\d,]*\.?\d+")


def _is_numeric_like(value) -> bool:
    try:
        float(value)
        return True
    except (TypeError, ValueError):
        return False


def _format_chart_value(value: float, unit: str) -> str:
    """Formats a bar/series value using an explicit unit instead of assuming '%'.
    unit is one of '%', '$', or '' (bare number)."""
    if unit == "$":
        sign = "-" if value < 0 else ""
        return f"{sign}${abs(value):,.0f}"
    if unit == "":
        return f"{value:g}"
    return f"{value:g}%"  # default/legacy behavior

def generate_donut_chart(percentage: float, center_label: str, bottom_label: str) -> str:
    """Generates an SVG donut chart."""
    # Clamp to [0, 100]: this chart draws exactly two arcs (the share and its
    # remainder) that must sum to the full circumference - an out-of-range
    # percentage produces a negative stroke-dasharray, which is invalid SVG.
    percentage = max(0.0, min(100.0, float(percentage)))
    radius = 70
    circumference = 2 * math.pi * radius
    stroke_dasharray_gold = (percentage / 100.0) * circumference
    stroke_dashoffset_gold = - (circumference - stroke_dasharray_gold) # To position correctly if needed, or just let it draw

    # To match Sample 2 exactly:
    # circle 1 (background): stroke="#e3ded4"
    # circle 2 (black part): stroke="#161513", dasharray="329.9 440"
    # circle 3 (gold part): stroke="#d4af37", dasharray="110.9 440", dashoffset="-329.9"
    
    val_gold = (percentage / 100.0) * circumference
    val_black = circumference - val_gold
    
    length = max(len(center_label), 1)
    if length <= 5:
        font_size = 24
    else:
        font_size = min(24, max(10, int(150 / length)))
        
    bottom_label_svg = ""
    if len(bottom_label) > 14 and " " in bottom_label:
        words = bottom_label.split()
        mid = len(words) // 2
        if mid == 0: mid = 1
        line1 = " ".join(words[:mid])
        line2 = " ".join(words[mid:])
        y_pos = -8 + (24 - font_size) / 2 - 2 # Shift up slightly
        bottom_label_svg += f'<text x="0" y="15" text-anchor="middle" font-family="Montserrat" font-weight="600" font-size="9.5" letter-spacing="0.5" fill="#a19c94">{line1}</text>\n        '
        bottom_label_svg += f'<text x="0" y="27" text-anchor="middle" font-family="Montserrat" font-weight="600" font-size="9.5" letter-spacing="0.5" fill="#a19c94">{line2}</text>'
    else:
        y_pos = -8 + (24 - font_size) / 2
        bottom_label_svg += f'<text x="0" y="24" text-anchor="middle" font-family="Montserrat" font-weight="600" font-size="9.5" letter-spacing="0.5" fill="#a19c94">{bottom_label}</text>'

    return f"""<svg viewBox="0 0 300 220" width="100%" height="220">
      <g transform="translate(150,110)">
        <circle r="70" fill="none" stroke="#e3ded4" stroke-width="34"/>
        <circle r="70" fill="none" stroke="#161513" stroke-width="34" stroke-dasharray="{val_black:.1f} 440" stroke-dashoffset="0" transform="rotate(-90)"/>
        <circle r="70" fill="none" stroke="#d4af37" stroke-width="34" stroke-dasharray="{val_gold:.1f} 440" stroke-dashoffset="-{val_black:.1f}" transform="rotate(-90)"/>
        <text x="0" y="{y_pos:.1f}" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="{font_size}" fill="#161513">{center_label}</text>
        {bottom_label_svg}
      </g>
    </svg>"""

def generate_line_chart(data_points: List[Dict] = None, x_labels: List[str] = None, lines: List[Dict] = None, width: int = 620) -> str:
    """Generates a trend line chart with an x-axis and y-axis.
       Supports multiple lines if x_labels and lines are provided.

       width: internal viewBox width in px. Pass a smaller value (e.g. 300) when this
       chart will render into a half-width paired chart-card - since SVG scales its
       whole viewBox to fit the container, a chart built at the full 620px width but
       displayed in a ~300px-wide card renders everything (including text) at ~48%
       of its intended size. Sizing the viewBox to match the actual container width
       keeps the same absolute font sizes legible.
    """
    height = 200
    padding_x = 60
    padding_y = 20
    
    graph_w = width - padding_x - 30
    graph_h = height - padding_y - 30

    # Determine data source
    all_y_vals = []
    num_points = 0
    if lines and x_labels:
        num_points = len(x_labels)
        for line in lines:
            all_y_vals.extend([float(v) for v in line.get('values', [])])
    elif data_points:
        num_points = len(data_points)
        all_y_vals = [float(pt.get('y_value', 0)) for pt in data_points]
        x_labels = [str(pt.get('x_label', '')) for pt in data_points]
    
    if num_points == 0 or not all_y_vals:
        return ""
        
    calc_y_min = min(all_y_vals)
    calc_y_max = max(all_y_vals)
    
    y_range = calc_y_max - calc_y_min
    if y_range <= 0:
        y_range = 10
        
    y_min = calc_y_min - y_range * 0.1
    # Only floor the axis at 0 when the data itself never goes negative - otherwise
    # a genuinely negative data point plots below this floor, off the intended
    # plot area (it isn't invalid SVG, but it renders visually broken/clipped).
    if calc_y_min >= 0:
        y_min = max(0, y_min)
    y_max = calc_y_max + y_range * 0.1
    y_range = y_max - y_min
    if y_range <= 0:
        y_range = 1
        
    grid_lines = []
    y_labels_text = []
    for i in range(5):
        val = y_max - (i * (y_range / 4.0))
        y_pos = padding_y + (i * (graph_h / 4.0))
        grid_lines.append(y_pos)
        y_labels_text.append(f"{val:.1f}%")
        
    x_step = graph_w / max((num_points - 1), 1)
    
    x_labels_svg = ""
    for idx, lbl in enumerate(x_labels):
        x = padding_x + idx * x_step
        if num_points > 8:
            x_labels_svg += f'<text x="{x:.1f}" y="{height - 15}" text-anchor="end" transform="rotate(-45 {x:.1f},{height - 15})" font-family="Montserrat" font-size="9" fill="#6b6763">{lbl}</text>\n'
        elif num_points < 10 or idx % 2 == 0:
            x_labels_svg += f'<text x="{x:.1f}" y="{height - 5}" text-anchor="middle" font-family="Montserrat" font-size="11" fill="#6b6763">{lbl}</text>\n'

    lines_svg = ""
    points_svg = ""
    
    # Define a default color palette in case none is provided
    palette = ["#161513", "#d4af37", "#8f8a80", "#a19c94", "#d7d2c5"]
    
    if lines:
        for line_idx, line in enumerate(lines):
            color = line.get('color', palette[line_idx % len(palette)])
            vals = line.get('values', [])
            coords = []
            for idx, val in enumerate(vals):
                if idx >= num_points:
                    break
                x = padding_x + idx * x_step
                y_val = float(val)
                y_norm = (y_val - y_min) / y_range
                y = padding_y + graph_h - (y_norm * graph_h)
                coords.append(f"{x:.1f},{y:.1f}")
                
                # Draw circles
                if idx == len(vals) - 1:
                    points_svg += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{color}"/>\n'
                    points_svg += f'<text x="{x:.1f}" y="{y-12:.1f}" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="12" fill="{color}">{y_val:.1f}%</text>\n'
                else:
                    points_svg += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{color}"/>\n'
                    
            if coords:
                lines_svg += f'<polyline points="{" ".join(coords)}" fill="none" stroke="{color}" stroke-width="3.5"/>\n'
    else:
        # Fallback to data_points
        color = "#161513"
        coords = []
        for idx, pt in enumerate(data_points):
            x = padding_x + idx * x_step
            y_val = float(pt.get('y_value', y_min))
            y_norm = (y_val - y_min) / y_range
            y = padding_y + graph_h - (y_norm * graph_h)
            coords.append(f"{x:.1f},{y:.1f}")
            
            if idx == len(data_points) - 1:
                points_svg += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="#d4af37"/>\n'
                points_svg += f'<text x="{x:.1f}" y="{y-12:.1f}" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="12" fill="#161513">{y_val:.1f}%</text>\n'
            else:
                points_svg += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{color}"/>\n'
        if coords:
            lines_svg += f'<polyline points="{" ".join(coords)}" fill="none" stroke="{color}" stroke-width="3.5"/>\n'

    # Build SVG
    svg = f'<svg viewBox="0 0 {width} {height}" width="100%" height="{height}">\n'
    svg += '<g font-family="Montserrat" font-size="11" fill="#a19c94" text-anchor="end">\n'
    for val, y in zip(y_labels_text, grid_lines):
        svg += f'<text x="{padding_x-10}" y="{y+5}">{val}</text>\n'
    svg += '</g>\n'
    
    svg += '<g stroke="#e3ded4">\n'
    for y in grid_lines:
        svg += f'<line x1="{padding_x-8}" y1="{y}" x2="{width-8}" y2="{y}"/>\n'
    svg += '</g>\n'
    
    svg += lines_svg
    svg += '<g>\n' + points_svg + '</g>\n'
    svg += x_labels_svg
    svg += '</svg>'
    return svg

def generate_bar_chart(bars: List[Dict], width: int = 620, value_unit: str = "%") -> str:
    """Generates a vertical bar chart.
       bars: [{'label': 'Total', 'value': 4.4, 'color_type': 'dark'}, ...]
       color_type can be 'dark', 'gold', 'grey'

       width: internal viewBox width in px - pass a smaller value (e.g. 300) for a
       half-width paired chart-card slot so text isn't squeezed down when the SVG
       scales to fit its actual container (see generate_line_chart for detail).
       value_unit: '%', '$', or '' - how to format each bar's value label. Defaults
       to '%' for backward compatibility, but a chart of dollar values (e.g. home
       prices) must pass '$' or the label reads as nonsense (e.g. "545000%").
    """
    if not bars:
        return ""

    height = 220 if len(bars) > 6 else 190
    scale = width / 620.0
    left = 52 * scale
    right = width - 8 * scale

    svg = f'<svg viewBox="0 0 {width} {height}" width="100%" height="{height}">\n'
    # Y-axis generation placeholder (will be replaced after max_val is calculated)
    svg += '__Y_AXIS_PLACEHOLDER__\n'


    colors = {
        'dark': '#161513',
        'gold': '#d4af37',
        'grey': '#8f8a80'
    }

    bar_width = min(90 * scale, (400 * scale) / max(len(bars), 1))
    gap = min(50 * scale, (200 * scale) / max(len(bars), 1))

    total_w = len(bars) * bar_width + (len(bars) - 1) * gap
    x_start = left + ((right - left) - total_w) / 2

    max_val = max([float(b.get('value', 0)) for b in bars]) if bars else 1
    if max_val <= 0:
        max_val = 1
        
    import math
    nice_max = max_val
    if nice_max > 10:
        nice_max = math.ceil(nice_max / 5.0) * 5
    elif nice_max > 1:
        nice_max = math.ceil(nice_max)
    max_val = nice_max # Update max_val so the bars scale down relative to the nice axis top
    
    grid_vals = [nice_max, nice_max * 2/3, nice_max * 1/3, 0]
    grid_lines_y = [10, 62, 114, 166]
    
    y_axis_svg = '<g font-family="Montserrat" font-size="11" fill="#a19c94" text-anchor="end">\n'
    for val, y in zip(grid_vals, grid_lines_y):
        lbl = _format_chart_value(val, value_unit)
        if '.' in lbl and (value_unit == '%' or value_unit == ''):
             lbl = f"{val:.1f}{value_unit}"
        elif '.' in lbl and value_unit == '$':
             lbl = f"${val:,.0f}"
        y_axis_svg += f'<text x="{(left - 10):.1f}" y="{(y + 4):.1f}">{lbl}</text>\n'
    y_axis_svg += '</g>\n'
    
    y_axis_svg += f'<g stroke="#e3ded4">\n'
    for y in grid_lines_y[:-1]:
        y_axis_svg += f'<line x1="{left:.1f}" y1="{y:.1f}" x2="{right:.1f}" y2="{y:.1f}"/>\n'
    y_axis_svg += f'</g>\n'
    y_axis_svg += f'<line x1="{left:.1f}" y1="{grid_lines_y[-1]:.1f}" x2="{right:.1f}" y2="{grid_lines_y[-1]:.1f}" stroke="#161513" stroke-width="1.5"/>\n'
    y_axis_svg += f'<line x1="{left:.1f}" y1="{grid_lines_y[0]:.1f}" x2="{left:.1f}" y2="{grid_lines_y[-1]:.1f}" stroke="#161513" stroke-width="1.5"/>\n'

    
    svg = svg.replace('__Y_AXIS_PLACEHOLDER__\n', y_axis_svg)

    for idx, b in enumerate(bars):
        c_type = b.get('color_type', 'dark')
        color = colors.get(c_type, '#161513')

        # Clamp to non-negative: this chart only draws bars growing upward from a
        # fixed baseline, so a negative value would otherwise be floored back up to
        # a misleading minimum-height bar instead of showing as negative.
        val = max(0.0, float(b.get('value', 0)))
        h = max(10, (val / max_val) * 120)
        y = 166 - h
        x = x_start + idx * (bar_width + gap)
        
        svg += f'<rect x="{x}" y="{y}" width="{bar_width}" height="{h}" fill="{color}"/>\n'
        
        if len(bars) > 6:
            svg += f'<text x="{x + bar_width/2}" y="{y-6}" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="9" fill="#161513">{_format_chart_value(val, value_unit)}</text>\n'
            svg += f'<text x="{x + bar_width/2 - 4}" y="180" text-anchor="end" transform="rotate(-45 {x + bar_width/2 - 4},180)" font-family="Montserrat" font-size="9" fill="#6b6763">{b.get("label", "")}</text>\n'
        else:
            svg += f'<text x="{x + bar_width/2}" y="{y-10}" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="14" fill="#161513">{_format_chart_value(val, value_unit)}</text>\n'
            svg += f'<text x="{x + bar_width/2}" y="182" text-anchor="middle" font-family="Montserrat" font-size="12" fill="#6b6763">{b.get("label", "")}</text>\n'

    svg += '</svg>'
    return svg

def generate_bar_chart_horizontal(bars: List[Dict], width: int = 620, value_unit: str = "%") -> str:
    """Left-anchored horizontal version of generate_bar_chart, used when a
       chart_bar lands in a side-by-side (paired) chart-card slot - at that
       narrow width, vertical bars with labels crammed underneath read as
       cramped/illegible, so bars run left-to-right (one row per category)
       instead of bottom-to-top. Keeps this chart type's own semantics
       (original category order, each bar's own color_type) rather than
       reusing generate_ranked_bar_chart (which sorts and always golds the
       top result) or generate_horizontal_bar_chart (which is a from-center
       diverging layout for signed values, wasting half the width here since
       chart_bar values are always zero or positive).
       bars: [{'label': 'Total', 'value': 4.4, 'color_type': 'dark'}, ...]
    """
    if not bars:
        return ""

    scale = width / 620.0
    row_h = 32
    top_pad = 10
    bottom_pad = 14
    height = top_pad + len(bars) * row_h + bottom_pad
    label_w = max(100 * scale, 78)
    right_pad = max(50 * scale, 40)
    label_font_size = 10 if scale >= 0.8 else 8.5
    value_font_size = 10 if scale >= 0.8 else 8.5
    bar_area_w = width - label_w - right_pad

    colors = {'dark': '#161513', 'gold': '#d4af37', 'grey': '#8f8a80'}
    max_val = max([float(b.get('value', 0)) for b in bars]) or 1

    svg = f'<svg viewBox="0 0 {width} {height}" width="100%" height="{height}">\n'
    for idx, b in enumerate(bars):
        y = top_pad + idx * row_h
        val = max(0.0, float(b.get('value', 0)))
        color = colors.get(b.get('color_type', 'dark'), '#161513')
        bar_len = (val / max_val) * bar_area_w
        label = b.get('label', '')
        svg += f'<text x="{label_w-8:.1f}" y="{y+15}" text-anchor="end" font-family="Montserrat" font-size="{label_font_size}" fill="#6b6763">{label}</text>\n'
        svg += f'<rect x="{label_w:.1f}" y="{y+3}" width="{bar_len:.1f}" height="18" fill="{color}"/>\n'
        svg += f'<text x="{label_w+bar_len+8:.1f}" y="{y+16}" font-family="Montserrat" font-weight="800" font-size="{value_font_size}" fill="#161513">{_format_chart_value(val, value_unit)}</text>\n'
    svg += '</svg>'
    return svg


def generate_horizontal_bar_chart(bars: List[Dict], width: int = 620, value_unit: str = "%") -> str:
    """Diverging horizontal bar chart from a center line (e.g. Sample 2's 'CPI Components' chart).
       bars: [{'label': 'Gasoline', 'value': 28.6, 'color_type': 'gold'}, ...]
       value can be negative; its sign sets which side of the center line the bar extends to.

       width: internal viewBox width in px - pass a smaller value (e.g. 300) for a
       half-width paired chart-card slot (see generate_line_chart for detail).
       value_unit: '%', '$', or '' - defaults to '%' for backward compatibility.
    """
    if not bars:
        return ""

    scale = width / 620.0
    row_h = 34
    top_pad = 14
    bottom_pad = 20
    height = top_pad + len(bars) * row_h + bottom_pad

    # A dedicated, fixed-width label column that bars/value-text can NEVER enter,
    # regardless of how far a bar extends. Previously the city-name label sat at
    # a bare 6px gutter left of center while a bar's reach (half_w) could be
    # nearly the full chart width - any negative value long enough reached past
    # the label and its <rect> (drawn after the <text>) painted directly over
    # it. Reserving a real column removes the possibility structurally instead
    # of relying on the data never being "too negative" (which is what silently
    # made this look fine in the one reference example that had small negative
    # values).
    # Floors, not just scaled values: label font-size stays fixed regardless of
    # width, so at the narrow (300px) paired-slot width, a straight 100*scale
    # column shrinks to ~48px - too little room for a real city name, which then
    # overflows past x=0 (off the left edge of the SVG canvas) and is invisible.
    label_w = max(100 * scale, 78)
    right_pad = max(16 * scale, 12)
    value_gutter = max(34 * scale, 26)  # space reserved for the value text beyond the longest bar
    label_font_size = 10 if scale >= 0.8 else 8.5
    drawable_left = label_w
    drawable_right = width - right_pad
    center_x = drawable_left + (drawable_right - drawable_left) / 2
    half_w = (drawable_right - drawable_left) / 2 - value_gutter

    colors = {'dark': '#161513', 'gold': '#d4af37', 'grey': '#8f8a80'}
    max_val = max([abs(float(b.get('value', 0))) for b in bars]) or 1

    svg = f'<svg viewBox="0 0 {width} {height}" width="100%" height="{height}">\n'
    svg += f'<line x1="{center_x}" y1="4" x2="{center_x}" y2="{height-bottom_pad+4}" stroke="#c9c4b8"/>\n'

    # Bars first, then all text on top - belt-and-suspenders on top of the
    # reserved label column above, so a label is never visually covered by a
    # <rect> even if some future caller passes an unexpectedly large value.
    bar_svg = ""
    text_svg = ""
    for idx, b in enumerate(bars):
        y = top_pad + idx * row_h
        val = float(b.get('value', 0))
        color = colors.get(b.get('color_type', 'dark'), '#161513')
        bar_len = (abs(val) / max_val) * half_w
        label = b.get('label', '')
        value_text = ("+" if val > 0 else "") + _format_chart_value(val, value_unit)

        text_svg += f'<text x="{label_w-8:.1f}" y="{y+10}" text-anchor="end" font-family="Montserrat" font-size="{label_font_size}" fill="#6b6763">{label}</text>\n'

        if val >= 0:
            bar_svg += f'<rect x="{center_x}" y="{y}" width="{bar_len:.1f}" height="14" fill="{color}"/>\n'
            text_svg += f'<text x="{center_x+bar_len+6:.1f}" y="{y+11}" font-family="Montserrat" font-size="9" font-weight="700" fill="#161513">{value_text}</text>\n'
        else:
            bar_svg += f'<rect x="{center_x-bar_len:.1f}" y="{y}" width="{bar_len:.1f}" height="14" fill="{color}"/>\n'
            text_svg += f'<text x="{center_x-bar_len-6:.1f}" y="{y+11}" text-anchor="end" font-family="Montserrat" font-size="9" fill="#161513">{value_text}</text>\n'

    svg += bar_svg
    svg += text_svg
    svg += f'<line x1="0" y1="{height-bottom_pad+4}" x2="{width}" y2="{height-bottom_pad+4}" stroke="#e3ded4"/>\n'
    svg += '</svg>'
    return svg

def generate_comparison_chart(categories: List[str], series: List[Dict], width: int = 620, value_unit: str = "%") -> str:
    """Grouped bar chart comparing 2+ series across shared categories.
       series: [{'label': 'Mortgage', 'color': '#161513', 'values': [4.2, 4.4, 4.6]}, ...]

       width: internal viewBox width in px - pass a smaller value (e.g. 300) for a
       half-width paired chart-card slot (see generate_line_chart for detail).
       value_unit: '%', '$', or '' - defaults to '%' for backward compatibility.
    """
    if not categories or not series:
        return ""

    scale = width / 620.0
    height = 200
    padding_x = 50 * scale
    padding_top = 24
    padding_bottom = 34
    graph_w = width - padding_x - 20 * scale
    graph_h = height - padding_top - padding_bottom

    all_vals = [float(v) for s in series for v in s.get('values', [])]
    max_val = max(all_vals) if all_vals else 1
    if max_val <= 0:
        max_val = 1

    n_cat = len(categories)
    n_series = max(len(series), 1)
    group_w = graph_w / n_cat
    bar_w = min(28 * scale, (group_w * 0.7) / n_series)
    cluster_w = n_series * bar_w + (n_series - 1) * 4 * scale

    svg = f'<svg viewBox="0 0 {width} {height}" width="100%" height="{height}">\n'
    # Light background grid lines for visual comparison
    for grid_i in range(1, 4):
        grid_y = padding_top + (graph_h * grid_i / 4.0)
        grid_val = max_val * (1.0 - grid_i / 4.0)
        svg += f'<line x1="{padding_x}" y1="{grid_y:.1f}" x2="{width-10}" y2="{grid_y:.1f}" stroke="#e8e5de" stroke-dasharray="3,3" stroke-width="1"/>\n'

    svg += f'<line x1="{padding_x}" y1="{height-padding_bottom}" x2="{width-10}" y2="{height-padding_bottom}" stroke="#161513" stroke-width="1.5"/>\n'
    svg += f'<line x1="{padding_x}" y1="{padding_top}" x2="{padding_x}" y2="{height-padding_bottom}" stroke="#161513" stroke-width="1.5"/>\n'

    for cat_idx, cat in enumerate(categories):
        group_x = padding_x + cat_idx * group_w + (group_w - cluster_w) / 2
        for s_idx, s in enumerate(series):
            vals = s.get('values', [])
            # Clamp to non-negative: this chart only draws bars growing upward from
            # a fixed baseline, so a negative value would otherwise produce an
            # invalid negative-height <rect> that browsers refuse to draw.
            val = max(0.0, float(vals[cat_idx])) if cat_idx < len(vals) else 0
            h = (val / max_val) * graph_h
            x = group_x + s_idx * (bar_w + 4 * scale)
            y = height - padding_bottom - h
            color = s.get('color', '#161513')
            svg += f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{h:.1f}" fill="{color}"/>\n'
            svg += f'<text x="{x+bar_w/2:.1f}" y="{y-6:.1f}" text-anchor="middle" font-family="Montserrat" font-size="9.5" font-weight="700" fill="#11110f">{_format_chart_value(val, value_unit)}</text>\n'
        cat_center = group_x + cluster_w / 2
        svg += f'<text x="{cat_center:.1f}" y="{height-12}" text-anchor="middle" font-family="Montserrat" font-size="10.5" font-weight="600" fill="#6b6763">{cat}</text>\n'

    svg += '</svg>'
    return svg

def generate_timeline_chart(events: List[Dict], width: int = 620) -> str:
    """Vertical event timeline: each milestone gets its own row along a gold
       vertical line, with the date in bold beside a circular marker and up to
       two lines of description beneath it.

       This is intentionally ALWAYS vertical and full-width. A horizontal
       timeline compresses milestones into an unreadably narrow space once
       there are more than 3-4 of them (labels overlap or get clipped) - a
       vertical layout scales to any milestone count by adding height instead
       of squeezing width, and reads more naturally as a top-to-bottom story.
    """
    if not events:
        return ""

    scale = width / 620.0
    left_x = 34 * scale
    row_h = 64  # minimum ~48-60px of vertical space between milestones
    top_pad = 20
    bottom_pad = 24
    n = len(events)
    height = top_pad + max(n - 1, 0) * row_h + bottom_pad

    date_x = left_x + 24 * scale
    max_chars = max(28, int(74 * scale))

    svg = f'<svg viewBox="0 0 {width} {height}" width="100%" height="{height}">\n'

    if n > 1:
        line_top = top_pad
        line_bottom = top_pad + (n - 1) * row_h
        svg += f'<line x1="{left_x:.1f}" y1="{line_top}" x2="{left_x:.1f}" y2="{line_bottom}" stroke="#d4af37" stroke-width="2"/>\n'

    for idx, ev in enumerate(events):
        cy = top_pad + idx * row_h
        is_last = idx == n - 1
        # Historical milestones are black; the latest/most important is gold.
        color = '#d4af37' if is_last else '#161513'
        r = 7 if is_last else 6
        svg += f'<circle cx="{left_x:.1f}" cy="{cy}" r="{r}" fill="{color}"/>\n'
        svg += f'<text x="{date_x:.1f}" y="{cy-6}" font-family="Montserrat" font-weight="800" font-size="13" fill="{color}">{ev.get("date","")}</text>\n'

        label = ev.get('label', '')
        if len(label) > max_chars and " " in label:
            words = label.split()
            line1, line2 = "", ""
            for w in words:
                if not line2 and len(line1) + len(w) + 1 <= max_chars:
                    line1 = (line1 + " " + w).strip()
                else:
                    line2 = (line2 + " " + w).strip()
            svg += f'<text x="{date_x:.1f}" y="{cy+13}" font-family="Montserrat" font-size="11" fill="#6b6763">{line1}</text>\n'
            if line2:
                svg += f'<text x="{date_x:.1f}" y="{cy+27}" font-family="Montserrat" font-size="11" fill="#6b6763">{line2}</text>\n'
        else:
            svg += f'<text x="{date_x:.1f}" y="{cy+13}" font-family="Montserrat" font-size="11" fill="#6b6763">{label}</text>\n'

    svg += '</svg>'
    return svg


def generate_ranked_bar_chart(bars: List[Dict], width: int = 620, value_unit: str = "%") -> str:
    """Horizontal single-series ranked bar chart. Always sorts highest-to-lowest
       regardless of input order, highlights the top result in gold, and uses one
       neutral color for every other bar. Use this (not chart_bar) whenever
       ranking many categories/cities by one metric - it scales to long labels
       and more than ~6 categories without crowding, unlike vertical bars.
       bars: [{'label': 'Edmonton', 'value': 9.2}, ...]
    """
    sortable = [b for b in bars if isinstance(b, dict) and _is_numeric_like(b.get("value"))]
    if not sortable:
        return ""
    sortable.sort(key=lambda b: float(b.get("value", 0)), reverse=True)

    scale = width / 620.0
    n = len(sortable)
    row_h = 32
    top_pad = 10
    bottom_pad = 14
    height = top_pad + n * row_h + bottom_pad
    # Floors, not just scaled values: label/value font-size stays fixed
    # regardless of width, so at the narrow (300px) paired-slot width a
    # straight scale multiplier shrinks these columns too far - the label
    # overflows left past x=0 and the value overflows right past the chart
    # edge, both becoming invisible/clipped.
    label_w = max(130 * scale, 82)
    right_pad = max(60 * scale, 46)
    label_font_size = 11 if scale >= 0.8 else 9
    value_font_size = 11 if scale >= 0.8 else 9
    bar_area_w = width - label_w - right_pad

    max_val = max(abs(float(b.get("value", 0))) for b in sortable) or 1

    svg = f'<svg viewBox="0 0 {width} {height}" width="100%" height="{height}">\n'
    for idx, b in enumerate(sortable):
        y = top_pad + idx * row_h
        val = float(b.get("value", 0))
        color = '#d4af37' if idx == 0 else '#8f8a80'
        bar_len = (abs(val) / max_val) * bar_area_w
        label = b.get("label", "")
        svg += f'<text x="{label_w-8:.1f}" y="{y+15}" text-anchor="end" font-family="Montserrat" font-size="{label_font_size}" fill="#6b6763">{label}</text>\n'
        svg += f'<rect x="{label_w:.1f}" y="{y+3}" width="{bar_len:.1f}" height="18" fill="{color}"/>\n'
        svg += f'<text x="{label_w+bar_len+8:.1f}" y="{y+16}" font-family="Montserrat" font-weight="800" font-size="{value_font_size}" fill="#161513">{_format_chart_value(val, value_unit)}</text>\n'
    svg += '</svg>'
    return svg


def generate_comparison_horizontal_chart(categories: List[str], series: List[Dict], width: int = 620, value_unit: str = "%") -> str:
    """Grouped horizontal bars: each category gets one row per series (e.g. gross
       yield and cap rate side-by-side for the same city), plus a legend below.
       Use this instead of chart_comparison (vertical grouped bars) once there
       are more than ~4-5 categories or the category labels are long.
       series: [{'label': 'Gross Yield', 'color': '#161513', 'values': [9.2, 7.9]}, ...]
    """
    if not categories or not series:
        return ""

    scale = width / 620.0
    n_series = len(series)
    n_cat = len(categories)
    bar_h = 12
    bar_gap = 3
    group_h = n_series * bar_h + max(n_series - 1, 0) * bar_gap
    row_gap = 14
    top_pad = 10
    bottom_pad = 34  # legend space
    # Floors, not just scaled values - same overflow bug as the ranked bar
    # chart: fixed font-size + linearly-scaled column width means the label
    # runs off the left edge and the value runs off the right edge at the
    # narrow (300px) paired-slot width.
    label_w = max(110 * scale, 76)
    right_pad = max(55 * scale, 42)
    cat_font_size = 10.5 if scale >= 0.8 else 9
    value_font_size = 8.5 if scale >= 0.8 else 7.5
    bar_area_w = width - label_w - right_pad
    height = top_pad + n_cat * (group_h + row_gap) + bottom_pad

    all_vals = [float(v) for s in series for v in s.get('values', []) if _is_numeric_like(v)]
    max_val = max(all_vals) if all_vals else 1
    if max_val <= 0:
        max_val = 1

    svg = f'<svg viewBox="0 0 {width} {height}" width="100%" height="{height}">\n'
    for cat_idx, cat in enumerate(categories):
        group_y = top_pad + cat_idx * (group_h + row_gap)
        label_y = group_y + group_h / 2 + 4
        svg += f'<text x="{label_w-8:.1f}" y="{label_y:.1f}" text-anchor="end" font-family="Montserrat" font-size="{cat_font_size}" fill="#6b6763">{cat}</text>\n'
        for s_idx, s in enumerate(series):
            vals = s.get('values', [])
            val = float(vals[cat_idx]) if cat_idx < len(vals) and _is_numeric_like(vals[cat_idx]) else 0
            color = s.get('color', '#161513')
            bar_len = (abs(val) / max_val) * bar_area_w
            y = group_y + s_idx * (bar_h + bar_gap)
            svg += f'<rect x="{label_w:.1f}" y="{y:.1f}" width="{bar_len:.1f}" height="{bar_h}" fill="{color}"/>\n'
            svg += f'<text x="{label_w+bar_len+6:.1f}" y="{y+bar_h-2:.1f}" font-family="Montserrat" font-size="{value_font_size}" font-weight="700" fill="#161513">{_format_chart_value(val, value_unit)}</text>\n'

    legend_y = height - bottom_pad + 20
    for s_idx, s in enumerate(series):
        lx = label_w + s_idx * 140 * scale
        color = s.get('color', '#161513')
        svg += f'<rect x="{lx:.1f}" y="{legend_y-9:.1f}" width="9" height="9" fill="{color}"/>\n'
        svg += f'<text x="{lx+14:.1f}" y="{legend_y:.1f}" font-family="Montserrat" font-size="10" fill="#6b6763">{s.get("label","")}</text>\n'

    svg += '</svg>'
    return svg


def _format_axis_tick(value: float, axis_label: str) -> str:
    """Infers the unit from the axis title text (e.g. 'Purchase Price ($)',
    'Cash-on-Cash Return (%)') since scatter axes can have two different units
    and there's nowhere else to declare them."""
    if "$" in axis_label:
        if abs(value) >= 1000:
            return f"${value/1000:.0f}K"
        return f"${value:.0f}"
    if "%" in axis_label:
        return f"{value:.0f}%"
    return f"{value:g}"


def generate_scatter_chart(points: List[Dict], width: int = 620, x_label: str = "", y_label: str = "") -> str:
    """Scatterplot showing whether two numeric measurements are related (e.g.
       purchase price vs. cash-on-cash return, vacancy rate vs. rent growth).
       points: [{"label": "Edmonton", "x": 310000, "y": 14.1}, ...]
    """
    valid = [p for p in points if isinstance(p, dict) and _is_numeric_like(p.get("x")) and _is_numeric_like(p.get("y"))]
    if not valid:
        return ""

    scale = width / 620.0
    height = 260
    # A floor on pad_left, not just a scaled value - otherwise at narrow (paired)
    # widths there isn't enough room for both the rotated axis title AND the
    # tick value labels without them colliding.
    pad_left = max(58 * scale, 42)
    pad_right = 20 * scale
    pad_top = 16
    pad_bottom = 50

    plot_w = width - pad_left - pad_right
    plot_h = height - pad_top - pad_bottom

    xs = [float(p["x"]) for p in valid]
    ys = [float(p["y"]) for p in valid]
    x_min, x_max = min(xs), max(xs)
    y_min, y_max = min(ys), max(ys)
    if x_max == x_min:
        x_max += 1
    if y_max == y_min:
        y_max += 1
    x_pad = (x_max - x_min) * 0.1
    y_pad = (y_max - y_min) * 0.1
    x_min -= x_pad
    x_max += x_pad
    y_min -= y_pad
    y_max += y_pad

    def to_px(x, y):
        px = pad_left + ((x - x_min) / (x_max - x_min)) * plot_w
        py = pad_top + plot_h - ((y - y_min) / (y_max - y_min)) * plot_h
        return px, py

    svg = f'<svg viewBox="0 0 {width} {height}" width="100%" height="{height}">\n'

    # Gridlines + tick values on both axes (previously only the axis title text
    # existed - no actual numeric scale, so the reader had no way to read a
    # value off the chart).
    num_ticks = 4
    grid_svg = ""
    y_tick_svg = ""
    for i in range(num_ticks):
        frac = i / (num_ticks - 1)
        val = y_max - frac * (y_max - y_min)
        y_pos = pad_top + frac * plot_h
        grid_svg += f'<line x1="{pad_left:.1f}" y1="{y_pos:.1f}" x2="{pad_left+plot_w:.1f}" y2="{y_pos:.1f}" stroke="#e3ded4" stroke-width="0.75"/>\n'
        y_tick_svg += f'<text x="{pad_left-6:.1f}" y="{y_pos+3:.1f}" text-anchor="end" font-family="Montserrat" font-size="8.5" fill="#a19c94">{_format_axis_tick(val, y_label)}</text>\n'

    x_tick_svg = ""
    for i in range(num_ticks):
        frac = i / (num_ticks - 1)
        val = x_min + frac * (x_max - x_min)
        x_pos = pad_left + frac * plot_w
        x_tick_svg += f'<text x="{x_pos:.1f}" y="{pad_top+plot_h+13:.1f}" text-anchor="middle" font-family="Montserrat" font-size="8.5" fill="#a19c94">{_format_axis_tick(val, x_label)}</text>\n'

    svg += grid_svg
    svg += f'<line x1="{pad_left:.1f}" y1="{pad_top}" x2="{pad_left:.1f}" y2="{pad_top+plot_h:.1f}" stroke="#c9c4b8"/>\n'
    svg += f'<line x1="{pad_left:.1f}" y1="{pad_top+plot_h:.1f}" x2="{pad_left+plot_w:.1f}" y2="{pad_top+plot_h:.1f}" stroke="#c9c4b8"/>\n'
    svg += y_tick_svg
    svg += x_tick_svg

    for p in valid:
        px, py = to_px(float(p["x"]), float(p["y"]))
        svg += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="#d4af37" fill-opacity="0.85"/>\n'
        label = p.get("label", "")
        if label:
            anchor_x = px + 4
            anchor_y = py - 4
            svg += f'<text x="{anchor_x:.1f}" y="{anchor_y:.1f}" text-anchor="start" transform="rotate(-35 {anchor_x:.1f} {anchor_y:.1f})" font-family="Montserrat" font-size="8.5" fill="#6b6763">{label}</text>\n'

    if x_label:
        svg += f'<text x="{pad_left+plot_w/2:.1f}" y="{height-14}" text-anchor="middle" font-family="Montserrat" font-size="10" fill="#a19c94">{x_label}</text>\n'
    if y_label:
        title_x = max(pad_left - 30, 10)
        cy = pad_top + plot_h / 2
        svg += f'<text x="{title_x:.1f}" y="{cy:.1f}" text-anchor="middle" font-family="Montserrat" font-size="10" fill="#a19c94" transform="rotate(-90 {title_x:.1f} {cy:.1f})">{y_label}</text>\n'

    svg += '</svg>'
    return svg

def generate_before_after_chart(before_label: str, before_value: str, after_label: str, after_value: str,
                                 diff_value: str = "", diff_label: str = "") -> str:
    """Two-box before/after comparison (e.g. suite size shrinkage, rent then-vs-now)."""
    width = 500
    height = 170
    box_w = 220
    box_h = 90
    left_x = 10
    right_x = width - 10 - box_w
    y = 20
    mid_x = width / 2

    svg = f'<svg viewBox="0 0 {width} {height}" width="100%" height="{height}">\n'
    svg += f'<rect x="{left_x}" y="{y}" width="{box_w}" height="{box_h}" rx="8" fill="#ffffff" stroke="#e3ded4"/>\n'
    svg += f'<text x="{left_x+box_w/2}" y="{y+22}" text-anchor="middle" font-family="Montserrat" font-size="9.5" letter-spacing="1" fill="#a19c94">{before_label}</text>\n'
    svg += f'<text x="{left_x+box_w/2}" y="{y+58}" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="22" fill="#161513">{before_value}</text>\n'

    svg += f'<rect x="{right_x}" y="{y}" width="{box_w}" height="{box_h}" rx="8" fill="#161513"/>\n'
    svg += f'<text x="{right_x+box_w/2}" y="{y+22}" text-anchor="middle" font-family="Montserrat" font-size="9.5" letter-spacing="1" fill="#cfc9bc">{after_label}</text>\n'
    svg += f'<text x="{right_x+box_w/2}" y="{y+58}" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="22" fill="#e6c767">{after_value}</text>\n'

    svg += f'<text x="{mid_x}" y="{y+box_h/2+4}" text-anchor="middle" font-family="Montserrat" font-size="16" fill="#a19c94">&#8594;</text>\n'

    if diff_value:
        svg += f'<text x="{mid_x}" y="{y+box_h+26}" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="14" fill="#d4af37">{diff_value}</text>\n'
    if diff_label:
        svg += f'<text x="{mid_x}" y="{y+box_h+40}" text-anchor="middle" font-family="Montserrat" font-size="9" letter-spacing="0.5" fill="#6b6763">{diff_label}</text>\n'

    svg += '</svg>'
    return svg

def generate_composition_chart(segments: List[Dict], width: int = 620) -> str:
    """Percentage composition as a single stacked horizontal bar with a legend.
       segments: [{'label': 'Mortgage', 'value': 74.8, 'color': '#161513'}, ...]

       width: internal viewBox width in px - pass a smaller value (e.g. 300) for a
       half-width paired chart-card slot (see generate_line_chart for detail).
    """
    if not segments:
        return ""

    bar_h = 34
    top = 10
    # Clamp to non-negative: a composition chart is a stacked bar of parts-of-a-whole,
    # and a negative value would produce an invalid negative-width <rect> that
    # browsers silently refuse to draw (the segment just vanishes).
    safe_values = [max(0.0, float(s.get('value', 0))) for s in segments]
    total = sum(safe_values) or 1
    bar_width_total = width - 20
    # Below ~450px there isn't room for a 2-column legend without overlapping long
    # labels, so fall back to a single column.
    legend_cols = 2 if width >= 450 else 1
    legend_col_w = width / 2
    legend_rows = (len(segments) + legend_cols - 1) // legend_cols
    height = top + bar_h + 20 + legend_rows * 18

    svg = f'<svg viewBox="0 0 {width} {height}" width="100%" height="{height}">\n'
    x = 10
    legend_svg = ""
    for idx, seg in enumerate(segments):
        val = safe_values[idx]
        w = (val / total) * bar_width_total
        color = seg.get('color', '#161513')
        svg += f'<rect x="{x:.1f}" y="{top}" width="{w:.1f}" height="{bar_h}" fill="{color}"/>\n'
        if w > 40:
            svg += f'<text x="{x+w/2:.1f}" y="{top+bar_h/2+5}" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="13" fill="#ffffff">{val:g}%</text>\n'

        legend_y = top + bar_h + 26 + (idx // legend_cols) * 18
        legend_x = 10 + (idx % legend_cols) * legend_col_w
        legend_svg += f'<rect x="{legend_x}" y="{legend_y-9}" width="9" height="9" fill="{color}"/>\n'
        legend_svg += f'<text x="{legend_x+14}" y="{legend_y}" font-family="Montserrat" font-size="10" fill="#6b6763">{seg.get("label","")} ({val:g}%)</text>\n'
        x += w

    svg += legend_svg
    svg += '</svg>'
    return svg


def generate_social_trend_chart(data_points: List[Dict], chart_title: str = "", width: int = 888, height: int = 380) -> str:
    """Line chart for the locked social 'Trend' asset template (e.g. Triton's
    approved "Past the Peak. Still falling." reference graphic).
    data_points: [{"x_label": "2022", "value": 3044}, ...], max ~6 points.
    Peak = highest value in the series; latest = last point - these are the
    only two labeled points, matching the reference design exactly.
    """
    valid = [p for p in data_points if isinstance(p, dict) and _is_numeric_like(p.get("value"))]
    if len(valid) < 2:
        return ""

    pad_left = 10
    pad_right = 10
    pad_top = 70  # room for chart title and peak/latest labels above the line
    pad_bottom = 40  # room for x-axis labels
    plot_w = width - pad_left - pad_right
    plot_h = height - pad_top - pad_bottom

    values = [float(p["value"]) for p in valid]
    v_min, v_max = min(values), max(values)
    if v_max == v_min:
        v_max += 1
    v_range = v_max - v_min

    n = len(valid)
    step_x = plot_w / (n - 1)

    def to_xy(i, val):
        x = pad_left + i * step_x
        y = pad_top + plot_h - ((val - v_min) / v_range) * plot_h
        return x, y

    points_px = [to_xy(i, float(p["value"])) for i, p in enumerate(valid)]
    peak_idx = max(range(n), key=lambda i: float(valid[i]["value"]))
    latest_idx = n - 1
    peak_x, peak_y = points_px[peak_idx]
    latest_x, latest_y = points_px[latest_idx]

    svg = f'<svg viewBox="0 0 {width} {height}" width="100%" height="{height}">\n'

    # Optional chart title / category eyebrow at top of chart area
    if chart_title:
        svg += f'<text x="{width/2:.1f}" y="24" text-anchor="middle" font-family="Montserrat" font-weight="700" font-size="13" letter-spacing="3" fill="#a07f1e">{chart_title.upper()}</text>\n'

    # Gold reference line at peak height, spanning full chart width
    svg += f'<line x1="{pad_left}" y1="{peak_y:.1f}" x2="{width-pad_right}" y2="{peak_y:.1f}" stroke="#a07f1e" stroke-width="1.5"/>\n'

    # Pale-gold fill bounded by peak line and trend curve
    if latest_idx > peak_idx:
        fill_path = f"M {peak_x:.1f} {peak_y:.1f} "
        for i in range(peak_idx, latest_idx + 1):
            x, y = points_px[i]
            fill_path += f"L {x:.1f} {y:.1f} "
        fill_path += f"L {latest_x:.1f} {peak_y:.1f} Z"
        svg += f'<path d="{fill_path}" fill="#f4ecd7"/>\n'

    # Trend line and markers
    line_path = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in points_px)
    svg += f'<path d="{line_path}" fill="none" stroke="#11110f" stroke-width="2.5"/>\n'

    for i, (x, y) in enumerate(points_px):
        if i == latest_idx:
            continue
        svg += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="#11110f"/>\n'
    svg += f'<circle cx="{latest_x:.1f}" cy="{latest_y:.1f}" r="9" fill="#fbfaf8" stroke="#a07f1e" stroke-width="4"/>\n'

    def _anchor_for(i):
        if i == 0:
            return "start"
        if i == n - 1:
            return "end"
        return "middle"

    peak_label = valid[peak_idx].get("value_label") or f"{valid[peak_idx]['value']:g}"
    latest_label = valid[latest_idx].get("value_label") or f"{valid[latest_idx]['value']:g}"
    
    peak_label_y = max(peak_y - 24, 38)
    
    if peak_idx == latest_idx:
        # The latest point IS the peak (e.g. upward growth series) - render a single gold label above marker
        svg += f'<text x="{latest_x:.1f}" y="{peak_label_y:.1f}" text-anchor="{_anchor_for(latest_idx)}" font-family="Cormorant Garamond" font-weight="600" font-size="26" fill="#a07f1e">{latest_label}</text>\n'
    else:
        latest_label_y = max(latest_y - 32, 38)
        latest_label_x = latest_x - 10
        # Prevent overlap if peak and latest points are visually close
        if abs(peak_x - latest_x) < 100 and abs(peak_label_y - latest_label_y) < 28:
            latest_label_y = latest_y + 32
            latest_label_x = latest_x

        svg += f'<text x="{peak_x:.1f}" y="{peak_label_y:.1f}" text-anchor="{_anchor_for(peak_idx)}" font-family="Cormorant Garamond" font-weight="600" font-size="26" fill="#a07f1e">{peak_label}</text>\n'
        svg += f'<text x="{latest_label_x:.1f}" y="{latest_label_y:.1f}" text-anchor="{_anchor_for(latest_idx)}" font-family="Cormorant Garamond" font-weight="600" font-size="26" fill="#11110f">{latest_label}</text>\n'

    label_y = height - 10
    for i, p in enumerate(valid):
        x, _ = points_px[i]
        anchor = _anchor_for(i)
        if i == latest_idx:
            svg += f'<text x="{x:.1f}" y="{label_y}" text-anchor="{anchor}" font-family="Montserrat" font-weight="700" font-size="15" fill="#11110f">{p.get("x_label","")}</text>\n'
        else:
            svg += f'<text x="{x:.1f}" y="{label_y}" text-anchor="{anchor}" font-family="Montserrat" font-size="15" fill="#68645f">{p.get("x_label","")}</text>\n'

    svg += '</svg>'
    return svg


def generate_social_size_comparison(earlier_label: str, earlier_value: str, later_label: str,
                                     later_value: str, later_unit: str = "", width: int = 888) -> str:
    """Nested-square visual for the locked social 'Size Comparison' asset
    template (e.g. Triton's approved "Same price. Less space." reference
    graphic) - a larger pale-gold square (the earlier, bigger measurement)
    offset behind a smaller white square (the current, smaller measurement).
    """
    def _leading_number(s):
        match = _numeric_prefix.search(str(s))
        return float(match.group(0).replace(",", "")) if match else None

    earlier_num = _leading_number(earlier_value)
    later_num = _leading_number(later_value)

    ratio = 1.12
    if earlier_num and later_num and later_num > 0:
        raw_ratio = earlier_num / later_num
        ratio = max(1.05, min(raw_ratio ** 0.5, 1.30)) if raw_ratio >= 1 else max(0.75, raw_ratio ** 0.5)

    inner_side = 320
    outer_side = int(inner_side * ratio)
    offset_x = 24  # how far outer square peeks right
    offset_y = 24  # how far outer square peeks top

    height = int(inner_side + offset_y + 90)
    center_x = width / 2
    inner_x = center_x - inner_side / 2
    inner_y = 65
    
    outer_x = inner_x + offset_x
    outer_y = inner_y - offset_y

    unit_str = f" {later_unit}".rstrip() if later_unit and str(earlier_value).strip().isdigit() else ""

    svg = f'<svg viewBox="0 0 {width} {height}" width="100%" height="{height}">\n'
    svg += f'<text x="{center_x:.1f}" y="26" text-anchor="middle" font-family="Montserrat" font-weight="600" font-size="15" letter-spacing="2" fill="#68645f"><tspan fill="#a07f1e">{earlier_label}</tspan> · {earlier_value}{unit_str}</text>\n'
    
    # Outer pale gold box peeking top-right
    svg += f'<rect x="{outer_x:.1f}" y="{outer_y:.1f}" width="{outer_side:.1f}" height="{outer_side:.1f}" fill="#f4ecd7" stroke="#d4af37" stroke-width="1"/>\n'
    # Inner white box with sharp black border
    svg += f'<rect x="{inner_x:.1f}" y="{inner_y:.1f}" width="{inner_side}" height="{inner_side}" fill="#fbfaf8" stroke="#11110f" stroke-width="2"/>\n'

    mid_y = inner_y + inner_side / 2
    svg += f'<text x="{center_x:.1f}" y="{mid_y-65:.1f}" text-anchor="middle" font-family="Montserrat" font-size="15" font-weight="500" letter-spacing="2" fill="#68645f">{later_label}</text>\n'
    svg += f'<text x="{center_x:.1f}" y="{mid_y+30:.1f}" text-anchor="middle" font-family="Cormorant Garamond" font-weight="600" font-size="96" fill="#11110f">{later_value}</text>\n'
    if later_unit:
        svg += f'<text x="{center_x:.1f}" y="{mid_y+72:.1f}" text-anchor="middle" font-family="Montserrat" font-weight="600" font-size="14" letter-spacing="2" fill="#68645f">{later_unit}</text>\n'

    svg += '</svg>'
    return svg


def generate_social_ranking_chart(bars: List[Dict], width: int = 888) -> str:
    """Horizontal ranking chart for the locked social 'Ranking' asset template
    (e.g. gross yield by city, vacancy by city) - always sorts highest-to-
    lowest regardless of input order and highlights the top result in gold,
    every other bar in ink. Use this instead of forcing a cross-sectional
    comparison into the 'trend' line chart (categories are not time periods).
    bars: [{"label": "Edmonton", "value": 9.2, "value_label": "9.2%"}, ...]
    """
    sortable = [b for b in bars if isinstance(b, dict) and _is_numeric_like(b.get("value"))]
    if not sortable:
        return ""
    sortable.sort(key=lambda b: float(b.get("value", 0)), reverse=True)

    n = len(sortable)
    row_h = 58
    top_pad = 6
    bottom_pad = 6
    height = top_pad + n * row_h + bottom_pad
    bar_area_w = width - 90  # right_pad for the trailing value label

    max_val = max(abs(float(b.get("value", 0))) for b in sortable) or 1

    svg = f'<svg viewBox="0 0 {width} {height}" width="100%" height="{height}">\n'
    for idx, b in enumerate(sortable):
        y = top_pad + idx * row_h
        val = float(b.get("value", 0))
        color = '#a07f1e' if idx == 0 else '#11110f'
        bar_len = (abs(val) / max_val) * bar_area_w
        label = b.get("label", "")
        value_label = b.get("value_label") or f"{val:g}"
        svg += f'<text x="0" y="{y+22:.1f}" text-anchor="start" font-family="Montserrat" font-weight="600" font-size="16" fill="#11110f">{label}</text>\n'
        svg += f'<rect x="0" y="{y+30:.1f}" width="{bar_len:.1f}" height="10" fill="{color}"/>\n'
        svg += f'<text x="{bar_len+14:.1f}" y="{y+39:.1f}" text-anchor="start" font-family="Cormorant Garamond" font-weight="600" font-size="22" fill="{color}">{value_label}</text>\n'
    svg += '</svg>'
    return svg


def generate_social_diverging_chart(bars: List[Dict], width: int = 888) -> str:
    """Diverging horizontal bar chart from a center zero line, for the locked
    social 'Positive and Negative Results' asset template (e.g. cash-on-cash
    return by city, where some cities are negative). The single most extreme
    (largest absolute) value is highlighted gold as the chart's key finding;
    every other bar is ink.
    bars: [{"label": "Edmonton", "value": 14.0, "value_label": "+14%"}, ...]
    """
    valid = [b for b in bars if isinstance(b, dict) and _is_numeric_like(b.get("value"))]
    if not valid:
        return ""

    n = len(valid)
    row_h = 58
    top_pad = 6
    bottom_pad = 6
    height = top_pad + n * row_h + bottom_pad
    label_w = 210
    right_pad = 70
    value_gutter = 60
    drawable_left = label_w
    drawable_right = width - right_pad
    center_x = drawable_left + (drawable_right - drawable_left) / 2
    half_w = (drawable_right - drawable_left) / 2 - value_gutter

    max_val = max(abs(float(b.get("value", 0))) for b in valid) or 1
    highlight_idx = max(range(n), key=lambda i: abs(float(valid[i].get("value", 0))))

    svg = f'<svg viewBox="0 0 {width} {height}" width="100%" height="{height}">\n'
    svg += f'<line x1="{center_x:.1f}" y1="0" x2="{center_x:.1f}" y2="{height}" stroke="#dfdbd1"/>\n'

    for idx, b in enumerate(valid):
        y = top_pad + idx * row_h
        val = float(b.get("value", 0))
        color = '#a07f1e' if idx == highlight_idx else '#11110f'
        bar_len = (abs(val) / max_val) * half_w
        label = b.get("label", "")
        value_label = b.get("value_label") or (("+" if val > 0 else "") + f"{val:g}")

        svg += f'<text x="{label_w-16:.1f}" y="{y+row_h/2+6:.1f}" text-anchor="end" font-family="Montserrat" font-weight="600" font-size="16" fill="#11110f">{label}</text>\n'
        if val >= 0:
            svg += f'<rect x="{center_x:.1f}" y="{y+row_h/2-5:.1f}" width="{bar_len:.1f}" height="10" fill="{color}"/>\n'
            svg += f'<text x="{center_x+bar_len+14:.1f}" y="{y+row_h/2+9:.1f}" text-anchor="start" font-family="Cormorant Garamond" font-weight="600" font-size="22" fill="{color}">{value_label}</text>\n'
        else:
            svg += f'<rect x="{center_x-bar_len:.1f}" y="{y+row_h/2-5:.1f}" width="{bar_len:.1f}" height="10" fill="{color}"/>\n'
            svg += f'<text x="{center_x-bar_len-14:.1f}" y="{y+row_h/2+9:.1f}" text-anchor="end" font-family="Cormorant Garamond" font-weight="600" font-size="22" fill="{color}">{value_label}</text>\n'

    svg += '</svg>'
    return svg
