$ErrorActionPreference='Stop'
New-Item -Force -ItemType Directory encoder | Out-Null
function Get-CloudMindModel($url,$file,$hash){
 if (!(Test-Path "encoder/$file")) {curl.exe -fLsS "https://huggingface.co/$url" -o "encoder/$file"}
 if((Get-FileHash "encoder/$file").Hash -ne $hash){throw "SHA256 incorrect $file"}
}
Get-CloudMindModel Xenova/all-MiniLM-L6-v2/resolve/main/onnx/model_quantized.onnx model.onnx AFDB6F1A0E45B715D0BB9B11772F032C399BABD23BFC31FED1C170AFC848BDB1
Get-CloudMindModel Xenova/all-MiniLM-L6-v2/resolve/main/tokenizer.json tokenizer.json DA0E79933B9ED51798A3AE27893D3C5FA4A201126CEF75586296DF9B4D2C62A0
Get-CloudMindModel Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf chat.gguf 74A4DA8C9FDBCD15BD1F6D01D621410D31C6FC00986F5EB687824E7B93D7A9DB
