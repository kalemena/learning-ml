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

## Bench

### unsloth/Qwen3.5-122B-A10B-GGUF Qwen3.5-122B-A10B-UD-IQ2_XXS.gguf 

```bash
# Test 1

llama-bench -m ~/models/qwen35-122b/Qwen3.5-122B-A10B-UD-IQ2_XXS.gguf -ngl 99 -fa 1 -p 512,2048 -n 128
...
| model                          |       size |     params | backend    | threads |  fa |            test |                  t/s |
| ------------------------------ | ---------: | ---------: | ---------- | ------: | --: | --------------: | -------------------: |
| qwen35moe 122B.A10B IQ2_XXS - 2.0625 bpw |  34.11 GiB |   122.11 B | BLAS,MTL   |      10 |   1 |           pp512 |        265.16 ± 2.90 |
| qwen35moe 122B.A10B IQ2_XXS - 2.0625 bpw |  34.11 GiB |   122.11 B | BLAS,MTL   |      10 |   1 |          pp2048 |        262.76 ± 0.38 |
| qwen35moe 122B.A10B IQ2_XXS - 2.0625 bpw |  34.11 GiB |   122.11 B | BLAS,MTL   |      10 |   1 |           tg128 |         29.36 ± 0.31 |

# Test 2

llama-bench -m ~/models/qwen35-122b/Qwen3.5-122B-A10B-UD-IQ2_XXS.gguf -ngl 99 -fa 1 -n 512 -r 5
| model                          |       size |     params | backend    | threads |  fa |            test |                  t/s |
| ------------------------------ | ---------: | ---------: | ---------- | ------: | --: | --------------: | -------------------: |
| qwen35moe 122B.A10B IQ2_XXS - 2.0625 bpw |  34.11 GiB |   122.11 B | BLAS,MTL   |      10 |   1 |           pp512 |        261.62 ± 2.29 |
| qwen35moe 122B.A10B IQ2_XXS - 2.0625 bpw |  34.11 GiB |   122.11 B | BLAS,MTL   |      10 |   1 |           tg512 |         29.53 ± 0.12 |
```


### unsloth/Muse-Glimmer-30B-GGUF

```bash
llama-bench -m ~/models/muse-glimmer-30b/Muse-Glimmer-30B-UD-Q4_K_XL.gguf -ngl 99 -fa 1 -p 512,2048 -n 128
...
```

## Run Server

### Qwen 3 coder next

```bash
llama-server \
  -m ~/models/qwen3-coder-30b-a3b-instruct-q8_0.gguf \
  --alias "qwen3-coder-30b" \
  --port 8000 \
  --ctx-size 32000 \
  -ngl 99 \
  --flash-attn on \
  --cache-type-k q8_0 --cache-type-v q8_0 \
  --batch-size 1024 --ubatch-size 256 \
  --threads 8
```

### Qwen 3.5 - 122B

```bash
llama-server \
  -m ~/models/qwen35-122b/Qwen3.5-122B-A10B-UD-IQ2_XXS.gguf \
  -ngl 99 -fa on -c 32768 -np 1 \
  --cache-type-k q8_0 --cache-type-v q8_0 \
  --jinja --alias local-model \
  --host 127.0.0.1 --port 8080

# Patched
llama-server \
  -m ~/models/qwen35-122b/Qwen3.5-122B-A10B-UD-IQ2_XXS.gguf \
  -ngl 99 -fa on -c 65536 -np 1 \
  --cache-type-k q8_0 --cache-type-v q8_0 \
  --jinja --chat-template-file ~/models/qwen35-122b/template-patched.jinja \
  --cache-type-k q8_0 --cache-type-v q4_0 -ub 256 \
  --alias local-model --host 127.0.0.1 --port 8080
```

### Qwen 3.6 - 35B

```bash
llama-server \
  -m ~/models/qwen36-35b/Qwen3.6-35B-A3B-UD-Q4_K_XL.gguf \
  -ngl 99 -fa on -c 131072 -np 1 -ub 1024 \
  --cache-type-k q8_0 --cache-type-v q8_0 \
  --jinja --alias local-model \
  --host 127.0.0.1 --port 8080
```

### Qwen 4 - 35B

https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF

```bash
llama-server \
  -m ~/models/qwen4-35b/UD-Q4_K_XL/Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf \
  --ple ~/models/qwen4-35b/engram/Qwen4-35B-A3B-engram-IQ4_NL.gguf_file \
  -lzm on \
  -ngl 99 -fa on -c 131072 -np 1 -ub 1024 \
  --cache-type-k q8_0 --cache-type-v q8_0 \
  --jinja --alias local-model \
  --host 127.0.0.1 --port 8080
```

### Muse Glimmer 1.5

https://huggingface.co/unsloth/Muse-Glimmer-30B-GGUF

```bash
llama-server \
  -m ~/models/muse-glimmer-30b/Muse-Glimmer-30B-UD-Q4_K_XL.gguf \
  -ngl 99 -fa on -c 131072 -np 1 -ub 1024 \
  --cache-type-k q8_0 --cache-type-v q8_0 \
  --temp 1.0 \
  --top-p 0.95 \
  --top-k 64 \
  --jinja --alias local-model \
  --host 127.0.0.1 --port 8080
```

## Test

```bash
# True reasoning:

curl -s http://127.0.0.1:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"A bat and a ball cost $1.10 total. The bat costs $1 more than the ball. What does the ball cost? Then explain why most people get it wrong."}],"max_tokens":3000,"temperature":0}' \
  | jq -r '.choices[0].finish_reason, "--- THINKING ---", .choices[0].message.reasoning_content, "--- ANSWER ---", .choices[0].message.content, "--- SPEED ---", .timings.predicted_per_second, .timings.predicted_n'

...
The ball costs **5 cents**.
...
--- SPEED ---
28.337791876846655
1471

```


## Claude usage

```bash
export ANTHROPIC_BASE_URL=http://127.0.0.1:8080
export ANTHROPIC_AUTH_TOKEN=local
export ANTHROPIC_MODEL=local-model
export CLAUDE_CODE_MAX_CONTEXT_TOKENS=131072
claude
```

Memory Settings (tokens = 2x memory):
- 32768
- 65536
- 131072


