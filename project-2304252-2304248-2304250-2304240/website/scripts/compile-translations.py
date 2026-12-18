from pathlib import Path
from babel.messages.pofile import read_po
from babel.messages.mofile import write_mo

root = Path(__file__).resolve().parent.parent / "finjan" / "translations"
for po in root.glob("*/LC_MESSAGES/messages.po"):
    with po.open("rb") as source, po.with_suffix(".mo").open("wb") as target:
        write_mo(target, read_po(source))
