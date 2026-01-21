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

