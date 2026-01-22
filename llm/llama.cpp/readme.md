# Local LLMs review 

## Setup

```bash
# Install LLama.cpp and Hugging Face CLI
brew install llama.cpp hf
```

```bash
# Install (build mode)
# or build from source for the latest MoE/Metal fixes:
git clone https://github.com/ggml-org/llama.cpp && cd llama.cpp
cmake -B build && cmake --build build --config Release -j

# checks:
cmake -B build 2>&1 | grep -i metal
./build/bin/llama-cli --version
```

```bash
# (optional) Tune memory / resets at reboot
sudo sysctl iogpu.wired_limit_mb=40000
```

## Models

```bash
# Qwen3.5-122B-A10B
hf download unsloth/Qwen3.5-122B-A10B-GGUF Qwen3.5-122B-A10B-UD-IQ2_XXS.gguf --local-dir ~/models/qwen35-122b

# Qwen3.6-35B-A3B
hf download unsloth/Qwen3.6-35B-A3B-GGUF Qwen3.6-35B-A3B-UD-Q4_K_XL.gguf --local-dir ~/models/qwen36-35b

# Qwen3.8-Flash-Next
hf download unsloth/Qwen3.8-Flash-Next-GGUF Qwen3.8-Flash-Next-UD-IQ1_M.gguf --local-dir ~/models/qwen38-177b

# Qwen4-35B-A3B
hf download unsloth/Qwen4-35B-A3B-GGUF \
  --include "UD-Q4_K_XL/*" \
  --include "engram/*IQ4_NL*" \
  --exclude "UD-Q4_K_XL/*-00002-of-00002.gguf" \
  --local-dir ~/models/qwen4-35b

# Muse-Glimmer-30B-GGUF
hf download unsloth/Muse-Glimmer-30B-GGUF Muse-Glimmer-30B-UD-Q4_K_XL.gguf --local-dir ~/models/muse-glimmer-30b
```

## Models patches

### unsloth/Qwen3.5-122B-A10B-GGUF Qwen3.5-122B-A10B-UD-IQ2_XXS.gguf

```bash
# Prep
python3 -m venv .venv
source .venv/bin/activate

pip install --upgrade pip gguf

cat > patch_template.py <<'EOF'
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
EOF

# patch
python patch_template.py ~/models/qwen35-122b/Qwen3.5-122B-A10B-UD-IQ2_XXS.gguf

deactivate
```


