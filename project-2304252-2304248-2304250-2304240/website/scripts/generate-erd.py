"""Generate the Mermaid physical ERD directly from the DDL."""
from pathlib import Path
import re

website = Path(__file__).resolve().parents[1]
ddl = (website.parent / "database_DDL.sql").read_text(encoding="utf-8")
tables = {}
edges = []
for table, definition in re.findall(r"CREATE TABLE (\w+) \(\n(.*?)\n\);", ddl, re.S):
    fields = {}
    keys = {}
    for line in definition.splitlines():
        line = line.strip().rstrip(",")
        match = re.match(r"(\w+) (BIGINT|INT|SMALLINT|BOOLEAN|VARCHAR|CHAR|TEXT|DECIMAL|DATETIME|ENUM|JSON)\b", line)
        if match:
            name, kind = match.groups()
            fields[name] = (kind.lower(), line)
            keys[name] = []
            if "PRIMARY KEY" in line:
                keys[name].append("PK")
            if " UNIQUE" in line:
                keys[name].append("UK")
        elif line.startswith("PRIMARY KEY"):
            for name in re.search(r"\((.*?)\)", line)[1].split(","):
                keys[name.strip()].append("PK")
        elif line.startswith("FOREIGN KEY"):
            name, parent, target = re.match(r"FOREIGN KEY \((\w+)\) REFERENCES (\w+)\((\w+)\)", line).groups()
            keys[name].append("FK")
            edges.append((parent, table, name))
    tables[table] = fields, keys

lines = ["erDiagram", "    direction LR"]
single_children = {
    ("users", "customer_profiles"), ("inventory_items", "stock"),
    ("customer_profiles", "carts"), ("orders", "payments"),
    ("orders", "promo_redemptions"), ("supplier_orders", "stock_movements"),
}
required_children = {("inventory_items", "stock"), ("customer_profiles", "carts"), ("orders", "payments")}
for parent, table, name in edges:
    fields, keys = tables[table]
    definition = fields[name][1]
    mandatory = "NOT NULL" in definition or "PK" in keys[name]
    parent_card = "||" if mandatory else "o|"
    child_card = ("||" if (parent, table) in required_children else
                  "o|" if (parent, table) in single_children else "o{")
    lines.append(f"    {parent.upper()} {parent_card}--{child_card} {table.upper()} : {name}")
for table, (fields, keys) in tables.items():
    lines.append(f"    {table.upper()} {{")
    for name, (kind, _) in fields.items():
        key = " " + ",".join(keys[name]) if keys[name] else ""
        lines.append(f"        {kind} {name}{key}")
    lines.append("    }")
(website / "docs/erd.mmd").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"Generated {len(tables)} entities and {len(edges)} foreign-key relationships.")
