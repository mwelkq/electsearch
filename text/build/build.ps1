# Повна збірка Курсова_робота.docx з text/*.md:
#   формули -> розміри картинок -> docx (node) -> Word: оновити зміст, порахувати сторінки, зберегти (+PDF для перевірки)
# Якщо кількість сторінок змінилась, вступ перезбирається з новим числом.
#   powershell -ExecutionPolicy Bypass -File text/build/build.ps1 [-Pdf шлях.pdf]
param([string]$Pdf = "", [string]$Out = "")
$ErrorActionPreference = "Stop"
$root = Resolve-Path (Join-Path $PSScriptRoot "..\..")
Set-Location $root
$env:PYTHONIOENCODING = "utf-8"
$env:NODE_PATH = (npm root -g)
python text/build/formulas.py | Out-Null
python text/build/sizes.py
$docx = if ($Out) { $Out } else { Join-Path $root "Курсова_робота.docx" }
# кириличний шлях у змінній середовища псується (Windows PowerShell 5) -> передаємо лише явний -Out
if ($Out) { $env:DOCX_OUT = $Out } else { Remove-Item Env:DOCX_OUT -ErrorAction SilentlyContinue }
$pagesFile = Join-Path $PSScriptRoot "pages.txt"

function WordPass {
  $word = New-Object -ComObject Word.Application
  $word.Visible = $false
  try {
    $d = $word.Documents.Open($docx)
    foreach ($t in $d.TablesOfContents) { $t.Update() }
    $d.Repaginate()
    $n = $d.ComputeStatistics(2)  # wdStatisticPages
    $d.Save()
    if ($Pdf) { $d.ExportAsFixedFormat($Pdf, 17) }
    $d.Close()
    return $n
  } finally { $word.Quit() }
}

for ($k = 0; $k -lt 3; $k++) {
  node text/build/make_docx.js
  if ($LASTEXITCODE -ne 0) { throw "make_docx.js failed" }
  $pages = WordPass
  $old = if (Test-Path $pagesFile) { (Get-Content $pagesFile -Raw).Trim() } else { "" }
  "pages: $pages (було: $old)"
  if ("$pages" -eq $old) { break }
  Set-Content -Path $pagesFile -Value $pages -Encoding ascii
}
