# Run at the main checkout root. All private inputs and outputs stay outside Git.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Out,
    [string]$Python = "python",
    [string]$ToolsRoot = ".",
    [string]$RevisionFile = "docs/w2_dev_revisions.tsv",
    [string]$PoolRoot = "data/interim/private/replacements",
    [string]$Model = "data/interim/bge-m3-5617a9f",
    [switch]$Retrieve
)
$ErrorActionPreference = "Stop"
$oldPath = $env:PYTHONPATH
function Invoke-W2Python {
    & $Python -B -X utf8 @args
    if ($LASTEXITCODE -ne 0) { throw "W2 step failed with exit code $LASTEXITCODE" }
}
if (Test-Path -LiteralPath $Out) { throw "Choose a fresh output directory" }
$tools = "$ToolsRoot/scripts"
try {
    $env:PYTHONPATH = "$ToolsRoot/src;$oldPath"
    $verify = @()
    if ($Retrieve) {
        Invoke-W2Python "$tools/retrieve_w2_revisions.py" --revisions $RevisionFile --docs data/processed/w2/docs.jsonl --model $Model --out "$Out/replay"
        $verify = @("--replay", "$Out/replay")
    } else {
        New-Item -ItemType Directory -Path $Out | Out-Null
    }
    Invoke-W2Python "$tools/merge_judgments.py" data/eval/qrels_dev.txt data/interim/private/dev_supplement.tsv "$Out/first.txt" --expected-total 1141
    $inputs = @("--manifest", "scripts/w4_inputs.json", "--queries", "data/eval/queries_dev.tsv",
                "--first", "$Out/first.txt", "--runs", "data/interim", "--revisions", $RevisionFile,
                "--pool", "$PoolRoot/frozen", "--grades", "$PoolRoot/graded.tsv", "--out", "$Out/dev50")
    Invoke-W2Python "$tools/rebuild_w2_dev.py" @inputs @verify
    Invoke-W2Python -m lumen.eval.agreement "$Out/dev50/qrels_dev.txt" --expected-total 1135 --queries 10 --pairs 240 --template "$ToolsRoot/data/eval/dev_second_judge.tsv"
    $env:PYTHONPATH = "src;$oldPath"
    Invoke-W2Python scripts/report_w4_eval.py --dev-only --dev-dir "$Out/dev50"
} finally {
    $env:PYTHONPATH = $oldPath
}
