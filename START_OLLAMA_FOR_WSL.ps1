# Run this in Windows PowerShell if the backend is running inside WSL.
# It listens on the Windows host interface so WSL can reach port 11434.
# Restrict Windows Firewall access to Private networks; never expose this port publicly.
Get-Process | Where-Object { $_.ProcessName -like "ollama*" } | Stop-Process -Force -ErrorAction SilentlyContinue
$env:OLLAMA_HOST = "0.0.0.0:11434"
$env:OLLAMA_VULKAN = "0"
$env:OLLAMA_LLM_LIBRARY = "cpu_avx2"
$env:CUDA_VISIBLE_DEVICES = "-1"
$env:GGML_VK_VISIBLE_DEVICES = "-1"
& "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe" serve
