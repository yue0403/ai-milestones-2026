"""Self-contained, deterministic SVGs for GitHub and the offline reader."""
from html import escape
from collections import Counter
from math import cos, sin, radians

SANS = "Inter, -apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif"
SERIF = "Georgia, Times New Roman, Songti SC, Noto Serif CJK SC, serif"
INK = "#0b3735"
GREEN = "#117868"
GOLD = "#ffbe75"


def svg(w, h, content, title=""):
    label = f"<title>{escape(title)}</title>" if title else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" fill="none" font-family="{SANS}">\n'
            + label + "\n".join(content) + "\n</svg>")


def text(x, y, string, size, color, weight=500, anchor="start", more=""):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'fill="{color}" font-weight="{weight}" {more}>{escape(str(string))}</text>')


def cover(data, years, url_count):
    """A human profile with echoing contours and an arc marked with the years."""
    title, subtitle = data["title"]
    lines = ['''<defs>
<linearGradient id="ink" x1="0" y1="0" x2="1" y2="0.3">
<stop stop-color="#092e30"/><stop offset=".64" stop-color="#0c4240"/><stop offset="1" stop-color="#146054"/>
</linearGradient>
<linearGradient id="copper" x1="0" x2="0.8" y1="0.9" y2="0">
<stop stop-color="#d57344"/><stop offset="1" stop-color="#ffcf89"/>
</linearGradient>
<pattern id="grid" width="19" height="19" patternUnits="userSpaceOnUse">
<circle cx="1" cy="1" r="1.1" fill="#afddd0" opacity=".27"/>
</pattern>
<clipPath id="page"><rect width="1120" height="354" rx="17"/></clipPath>
</defs>
<g clip-path="url(#page)">
<rect width="1120" height="354" fill="url(#ink)"/>
<rect x="624" width="496" height="354" fill="url(#grid)"/>
<circle cx="927" cy="177" r="141" fill="url(#copper)"/>
<g stroke="#e7dcc0" opacity=".48">
<circle cx="927" cy="177" r="159"/><circle cx="927" cy="177" r="214" stroke-dasharray="2 6"/>
<path d="M688 177h460M927 -5v380" opacity=".6"/></g>''']
    ticks = int(data["asOf"][:4]) - int(data["events"][0]["date"][:4]) + 1
    for i in range(ticks):
        angle = radians(185 + i * 270 / ticks)
        end = 182 if i % 7 == 0 else 174
        x, y = cos(angle), sin(angle)
        lines.append(f'<path d="M{927+165*x:.1f} {177+165*y:.1f}L{927+end*x:.1f} {177+end*y:.1f}" stroke="#a9d1bb" opacity=".64" stroke-width="1.4"/>')
    # Profiles are offset in space, like successive impressions of one print.
    contour = ("M767 370C808 335 852 333 863 293C868 273 871 261 854 261"
               "C836 261 815 264 814 250Q814 245 817 239Q821 232 813 230"
               "Q805 226 812 220L817 216Q808 214 807 210Q807 205 811 199"
               "Q812 193 806 193L795 191Q786 189 791 181C801 165 812 155 815 145"
               "C819 137 810 126 816 105C838 29 940 16 998 69"
               "C1044 112 1031 176 1007 211Q972 256 997 296Q1016 326 1100 346L1140 370")
    for shift, tone in [(0, "#f9efcf"), (34, "#9ccfba"), (68, "#0f504c")]:
        lines.append(f'<path d="{contour}" transform="translate({shift} 0)" fill="{tone}" stroke="#174642" stroke-width="1.8"/>')
    for i in range(19):
        lines.append(f'<path d="{contour}" transform="translate({72+6*i} 0)" stroke="#8bd6bc" opacity=".67" stroke-width="1.25"/>')
    lines.append('''<path d="M684 315Q879 286 1086 65M752 54Q952 86 1111 245" stroke="#f6deac" stroke-width="1.5" stroke-dasharray="3 6"/>
<g fill="#ffbf78" stroke="#0c4542" stroke-width="3">
<circle cx="751" cy="54" r="6"/><circle cx="935" cy="104" r="6"/><circle cx="960" cy="183" r="7"/><circle cx="1086" cy="65" r="6"/><circle cx="724" cy="307" r="6"/></g>
<g transform="translate(48 43)" stroke="#85d8bf" stroke-width="2.6" stroke-linecap="round">
<path d="M0 0C10 0 16 10 23 10S38 0 46 0M0 8C10 8 16 18 23 18S38 8 46 8M0 16C10 16 16 26 23 26S38 16 46 16"/>
<circle cx="23" cy="0" r="3.4" stroke="none" fill="#ffbf78"/></g>''')
    lines.extend([
        text(118, 67, years.replace("–","   —   "), 27, GOLD, 650, more='letter-spacing="4"'),
        text(44, 165, title, 66, "#fff9e9", 700, more=f'font-family="{SERIF}" letter-spacing="1"'),
        text(48, 216, subtitle, 34, "#c1e5d8", 400, more=f'font-family="{SERIF}" font-style="italic"'),
        '<path d="M48 254H655" stroke="#83b9a9" opacity=".55"/>'
    ])
    for i, (value, label) in enumerate(((len(data["events"]), "件大事"),
                                        (len(data["themes"]), "个领域"), (url_count, "个来源链接"))):
        x = [48, 255, 434][i]
        lines.append(text(x, 313, value, 40, GOLD, 650, more=f'font-family="{SERIF}"'))
        lines.append(text(x + 14 + 21*len(str(value)), 310, label, 23, "#f0f6ec", 500))
    lines.append('</g>')
    return svg(1120, 354, lines, title + " · " + subtitle)


# Each group has a single familiar object. The first topic supplies its opening question.
GROUPS = [
    (["work","income","business"], "#d9eee5","#106354",
     "M8 17h32v21H8zM17 17v-4a3 3 0 0 1 3-3h8a3 3 0 0 1 3 3v4M8 23q16 8 32 0M21 27v4h6v-4"),
    (["expertise","thinking","research"], "#e3eaf8","#355785",
     "M24 16Q17 11 7 12v22q10-1 17 4q7-5 17-4V12q-10-1-17 4v22M12 19l7 2m-7 4 7 2m10-6 7-2m-7 8 7-2"),
    (["health","mental-health","relations"], "#f9e3d8","#9d462b",
     "M24 39C18 33 6 26 7 17C8 8 19 6 24 14C29 6 40 8 41 17C42 26 30 33 24 39ZM11 23h7l3-5 4 11 4-8 2 2h6"),
    (["creation","information","meaning"], "#ede6f7","#674594",
     "M13 32L31 9l8 7-18 22-12 2 4-8ZM13 32l8 6m6-24 8 7M9 12h10m-10 6h6"),
    (["trust","power","geopolitics"], "#f9ebcc","#86511d",
     "M24 7Q30 12 39 13C39 29 34 35 24 41C14 35 9 29 9 13Q18 12 24 7ZM17 23l5 5 10-11"),
    (["climate","labor","economy"], "#e2efdb","#456939",
     "M14 34C2 11 27 15 38 7C42 29 28 42 14 34ZM9 40L31 18M21 28v-9m0 9h10"),
]


def groups():
    for ids, bg, fg, path in GROUPS:
        icon = svg(48,48,[f'<rect width="48" height="48" rx="12" fill="{bg}"/>',
                         f'<path d="{path}" stroke="{fg}" stroke-width="2.25" stroke-linecap="round" stroke-linejoin="round"/>'])
        yield {"ids":ids, "icon":icon}


def chronology(events, start, end, topic=None):
    """One square per entry. All years use the same scale, including empty years."""
    bins = Counter(e["date"][:4] for e in events)
    row = 9
    height = max(5,max(bins.values()))*row + 72
    width = 10*(end-start) + 86
    axis = height - 46
    def x(y):
        return 43 + (int(y)-start)*10
    parts = [f'<rect width="{width}" height="{height}" rx="13" fill="#f4f6f1"/>',
             f'<path d="M24 {axis}H{width-24}" stroke="#94aca3"/>']
    ticks = [start]+[y for y in range(start+6,end-5) if y%10==0]+[end]
    for y in ticks:
        parts.append(f'<path d="M{x(y)} 15V{axis+6}" stroke="#b7c9be" stroke-dasharray="3 4"/>')
        parts.append(text(x(y),height-14,y,20,INK,550,"middle"))
    if topic is None:
        peak = max(bins,key=bins.get)
        parts.append(text(x(peak)-20,30,f"{peak}  ·  {bins[peak]}",19,INK,650,"end"))
        parts.append(f'<path d="M{x(peak)-14} 24h10" stroke="{GREEN}" stroke-width="2"/>')
        parts.append('<rect x="25" y="20" width="417" height="101" rx="8" fill="#f4f6f1"/>')
        parts.append(text(40,52,"按年份看收录事件",27,INK,700))
        parts.append(text(40,82,"Events by year",22,INK,450,more=f'font-family="{SERIF}" font-style="italic"'))
        for left, color, label in [(40, GREEN, "已有观察  Observed"),(267, "#c16b24", "待观察  Pending")]:
            parts.append(f'<rect x="{left}" y="102" width="12" height="12" fill="{color}" rx="2"/>')
            parts.append(text(left+21,114,label,18,INK,500))
    filled = Counter()
    for e in events:
        y = e["date"][:4]
        color = GREEN if (topic in e["topics"] if topic else "now" in e) else "#c16b24"
        parts.append(f'<rect data-event="{e["id"]}" x="{x(y)-4}" y="{axis-12-row*filled[y]}" width="8" height="8" rx="1.4" fill="{color}"/>')
        filled[y] += 1
    return svg(width,height,parts,"年度收录分布 · Entries by year")


def evidence_strip(steps, en):
    """Compare successive publications about the same rollout, in chronological order."""
    parts = ['<rect width="960" height="230" rx="14" fill="#f6f1e5"/>',
             '<path d="M117 91H838" stroke="#bfb899" stroke-width="2"/>']
    for i, (year, zh, english) in enumerate(steps):
        x = 120 + 240*i
        color = "#9e4624" if i in (1,2) else GREEN
        head, line1, line2 = english if en else zh
        parts.extend([text(x,60,year,36,INK,600,'middle',f'font-family="{SERIF}"'),
                      f'<circle cx="{x}" cy="91" r="12" fill="#f6f1e5" stroke="{color}" stroke-width="2"/>',
                      f'<circle cx="{x}" cy="91" r="6" fill="{color}"/>',
                      text(x,141,head,24,color,700,'middle'),
                      text(x,177,line1,20,INK,500,'middle'),
                      text(x,204,line2,20,INK,500,'middle')])
    return svg(960,230,parts, "Customer support study" if en else "一项客服研究的历年资料")
