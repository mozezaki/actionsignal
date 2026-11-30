# Local model setup
Recommended first generator: Qwen2.5 7B Q4_K_M through Ollama. Its published download is about 4.7 GB; runtime memory is higher. Your detected 16 GB RTX 5070 Ti is a reasonable starting configuration, but verify actual GPU use and quality before scaling.

1. Install the current Windows Ollama release from https://ollama.com/download/windows and open it.
2. In a new PowerShell window run:
```powershell
ollama pull qwen2.5:7b
ollama run qwen2.5:7b "Return only JSON: {\"ready\": true}"
ollama ps
ollama --version
ollama list
```
Check ollama ps while a request is active for GPU use. Save version/model digest in the experiment log. No paid API key is needed for this local model.
3. Set LLM_BASE_URL and LLM_MODEL as shown in README, then generate two requests.
4. Inspect runs/api/*/response.json, any rejected.json, and the collected review CSV. Correct the prompt only on development batches, not the final test.
5. Train the linear baseline on CPU first. Add a small encoder classifier after the data/review/splits are sound. Fine-tuning a large LLM is not the first milestone.

Official sources checked 30 November 2026:
- https://docs.ollama.com/gpu explicitly lists RTX 5070 Ti support.
- https://ollama.com/library/qwen2.5:7b lists size and quantization.
- https://docs.ollama.com/api/openai-compatibility describes the local compatible endpoint.

If downloading or installing is blocked here, perform installation in your normal Windows session. Do not paste credentials into chat.

