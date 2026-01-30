import sys
from gguf import GGUFReader

model = sys.argv[1]
f = GGUFReader(model).fields["tokenizer.chat_template"]
tpl = bytes(f.parts[f.data[0]]).decode()
open("template-original.jinja", "w").write(tpl)

old = "raise_exception('System message must be at the beginning.')"
if old not in tpl:
    print("Exact string not found. Lines containing raise_exception:")
    for i, line in enumerate(tpl.splitlines(), 1):
        if "raise_exception" in line:
            print(i, line.strip())
    sys.exit(1)

open("template-patched.jinja", "w").write(tpl.replace(old, "''"))
print("Wrote template-original.jinja and template-patched.jinja")
