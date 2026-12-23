"""Copy StampAndNotify_v6.ts and UpgradeToV6.ts into the two ```ts blocks of pit-power-automate-walkthrough-v6.md,
then write the .docx with pandoc. Run after editing either script, before build_pit_tracker_v6.py."""
import os, re, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
md_p = os.path.join(HERE, "pit-power-automate-walkthrough-v6.md")
codes = [open(os.path.join(HERE, f)).read().rstrip("\n") + "\n" for f in ("StampAndNotify_v6.ts", "UpgradeToV6.ts")]
md = open(md_p).read()
parts = re.split(r"(```ts\n.*?```)", md, flags=re.S)
blocks = [i for i, p in enumerate(parts) if p.startswith("```ts\n")]
assert len(blocks) == 2, len(blocks)
for i, code in zip(blocks, codes):
    parts[i] = "```ts\n" + code + "```"
open(md_p, "w").write("".join(parts))
subprocess.run(["pandoc", md_p, "-o", os.path.join(HERE, "PIT Power Automate Walkthrough (v6).docx")], check=True)
print("synced + docx")
