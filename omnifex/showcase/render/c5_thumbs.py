"""Assemble the contact sheet from the native renders produced by c1 through c4."""
from PIL import Image
import panel as P

sheet = Image.new('RGB', (1600, 1012), P.BG)
for i, name in enumerate(('hackberry', 'epaper', 'pifinder', 'pwrman')):
    with Image.open(P.OUT / f'thumb-{name}-01.png') as card:
        assert card.size == (800, 500)
        sheet.paste(card, ((i % 2) * 800, (i // 2) * 506))
out = P.save(sheet, 'thumb-sheet.png')
sheet.save(out.with_suffix('.jpg'), 'JPEG', quality=85, optimize=True)
