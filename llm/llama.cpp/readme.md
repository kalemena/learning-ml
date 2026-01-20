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
