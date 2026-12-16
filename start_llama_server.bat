@echo off
setlocal
set "LLAMA_SERVER=C:\Program Files\llama.cpp\llama-server.exe"
if not exist "%LLAMA_SERVER%" (
  echo llama-server.exe was not found at:
  echo %LLAMA_SERVER%
  echo Edit this script with the installed llama-server.exe path.
  pause
  exit /b 1
)
echo PRIME uses the OpenAI-compatible endpoint http://127.0.0.1:9931/v1
echo Choose the GGUF model you want PRIME to use.
set /p "MODEL_PATH=Full path to GGUF model: "
if not exist "%MODEL_PATH%" (
  echo Model file not found: %MODEL_PATH%
  pause
  exit /b 1
)
echo Starting llama-server with Jinja chat-template support and automatic GPU offload...
"%LLAMA_SERVER%" --model "%MODEL_PATH%" --host 127.0.0.1 --port 9931 --jinja --n-gpu-layers auto
pause
