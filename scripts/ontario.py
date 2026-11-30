"""Read the separate district and candidate tables in the 2025 official return."""
import re
from collections import defaultdict
from pypdf import PdfReader


def layout(page):
    return page.extract_text(extraction_mode='layout', layout_mode_space_vertically=False).splitlines()


def district_totals(pages):
    districts = {}
    for page in pages:
        code = None
        for line in layout(page):
            match = re.fullmatch(r'\s*(\d{3})\s+(.+?)\s+(\d+(?:\s+[\d,]+){11})\s+([\d.]+)\s*%\s*', line)
            if match:
                code, name, numbers, turnout = match.groups()
                values = [int(n.replace(',', '')) for n in numbers.split()]
                districts[code] = [name, values[0], values[7], float(turnout)]
            elif code and line.strip() and not line.strip().isdigit():
                districts[code][0] += ' ' + line.strip()
    for row in districts.values():
        row[0] = re.sub(r'\s+', ' ', row[0].split('/')[0]).strip()
        row[0] = re.sub('— +', '—', row[0])
    return districts


def ontario_2025(path):
    pdf = PdfReader(path)
    districts = district_totals(pdf.pages[27:31])
    if len(districts) != 124:
        raise ValueError(f'Expected 124 Elections Ontario districts, found {len(districts)}')
    parties = {}
    for line in layout(pdf.pages[49]):
        party = re.match(r'^([A-Z]{2,4})\s+(.+)', line)
        if party:
            parties[party[1]] = ' '.join(party[2].split('/')[0].split())
    candidates = defaultdict(list)
    code = None
    # These are the summary tables for the general election. The same PDF
    # also contains by-elections from 2023 and 2024, and poll-level returns.
    for page in pdf.pages[55:70]:
        name_column = None
        for line in layout(page):
            parts = list(re.finditer(r'\S(?:.*?\S)?(?= {2,}|$)', line))
            cells = [m.group().strip() for m in parts]
            result = re.search(r'\s([A-Z]{2,4})\s+([\d,]+)\s+([\d.]+)\s*%', line)
            if result:
                if re.fullmatch(r'\d{3}', cells[0]):
                    code = cells[0]
                before = line[:result.start()].rstrip()
                name = re.split(r' {2,}', before)[-1].strip()
                name_column = before.rfind(name)
                party, votes, share = result.groups()
                candidates[code].append([name, party, int(votes.replace(',', '')), float(share)])
            elif name_column is not None:
                # Long ballot names span two lines and share a row with the
                # separate electoral officer and legislative history columns.
                for field in parts:
                    if abs(field.start() - name_column) <= 2 and field.group().strip():
                        candidates[code][-1][0] += ' ' + field.group().strip()
    for code, (name, count, total, turnout) in districts.items():
        entries = sorted(candidates[code], key=lambda item: -item[2])
        if len(entries) != count or sum(row[2] for row in entries) != total:
            raise ValueError(f'Ontario {code} {name}: expected {count} candidates, {total} valid votes; got {len(entries)}, {sum(row[2] for row in entries)}')
        yield code, name, [[re.sub(r'\s+', ' ', n) + ' · ' + parties[party], votes, share] for n, party, votes, share in entries], turnout
