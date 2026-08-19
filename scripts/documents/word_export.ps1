param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('convert-template', 'export-pdf')]
    [string]$Mode,
    [Parameter(Mandatory = $true)]
    [string]$InputPath,
    [Parameter(Mandatory = $true)]
    [string]$OutputPath
)

$ErrorActionPreference = 'Stop'
$inputFile = (Resolve-Path -LiteralPath $InputPath).Path
$outputFile = [System.IO.Path]::GetFullPath($OutputPath)
$outputDir = [System.IO.Path]::GetDirectoryName($outputFile)
if (-not [System.IO.Directory]::Exists($outputDir)) {
    [System.IO.Directory]::CreateDirectory($outputDir) | Out-Null
}
if ([string]::Equals($inputFile, $outputFile, [System.StringComparison]::OrdinalIgnoreCase)) {
    throw 'Input and output paths must differ.'
}

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$word.AutomationSecurity = 3
$document = $null
try {
    if ($Mode -eq 'convert-template') {
        $document = $word.Documents.Open($inputFile, $false, $true)
        $document.SaveAs2($outputFile, 16)
    }
    else {
        $document = $word.Documents.Open($inputFile, $false, $false)
        foreach ($story in $document.StoryRanges) {
            try { $story.Fields.Update() | Out-Null } catch { }
        }
        try { $document.Fields.Update() | Out-Null } catch { }
        $document.Save()
        $document.ExportAsFixedFormat($outputFile, 17)
    }
}
finally {
    if ($null -ne $document) {
        $document.Close($false)
        [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($document)
    }
    $word.Quit()
    [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($word)
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}

Get-Item -LiteralPath $outputFile | Select-Object FullName, Length
