# Adds transitions and build animations in real PowerPoint, saves the final deck, exports slide PNGs.
# Shapes named a<step>_<name>: same step = one click. Suffix _wipeL = wipe from left, _wipeU = wipe from bottom,
# _after = plays after the previous effect (no extra click). Usage: animate.ps1 <in.pptx> <out.pptx> <pngDir>
param([string]$In, [string]$Out, [string]$Png)
$app = New-Object -ComObject PowerPoint.Application
$p = $app.Presentations.Open($In, $false, $false, $false)
foreach ($s in $p.Slides) {
    $s.SlideShowTransition.EntryEffect = 3849   # ppEffectFadeSmoothly
    $s.SlideShowTransition.Duration = 0.5
    $items = @()
    foreach ($sh in $s.Shapes) {
        if ($sh.Name -match '^a(\d+)_') { $items += [pscustomobject]@{ Step = [int]$Matches[1]; Shape = $sh; Z = $sh.ZOrderPosition } }
    }
    $prev = -1
    foreach ($it in ($items | Sort-Object Step, Z)) {
        $n = $it.Shape.Name
        $trigger = if ($it.Step -ne $prev) { 1 } elseif ($n -match '_after') { 3 } else { 2 }  # click / after / with
        $fx = if ($n -match '_wipe') { 22 } else { 10 }   # wipe / fade
        $e = $s.TimeLine.MainSequence.AddEffect($it.Shape, $fx, 0, $trigger)
        if ($n -match '_wipeL') { $e.EffectParameters.Direction = 4 }
        if ($n -match '_wipeU') { $e.EffectParameters.Direction = 3 }
        $e.Timing.Duration = if ($fx -eq 22) { 0.6 } else { 0.4 }
        $prev = $it.Step
    }
}
try { $p.SaveAs($Out) } catch { $p.Close(); if ($app.Presentations.Count -eq 0) { $app.Quit() }; throw }
if ($Png) {
    Remove-Item $Png -Recurse -Force -ErrorAction SilentlyContinue; New-Item -ItemType Directory $Png | Out-Null
    foreach ($s in $p.Slides) { $s.Export("$Png\s$($s.SlideIndex).png", "PNG", 1600, 900) }
}
"slides=$($p.Slides.Count) effects=" + (($p.Slides | ForEach-Object { $_.TimeLine.MainSequence.Count }) | Measure-Object -Sum).Sum
$p.Close()
# never close PowerPoint if the user has other decks open in it
if ($app.Presentations.Count -eq 0) { $app.Quit() }
