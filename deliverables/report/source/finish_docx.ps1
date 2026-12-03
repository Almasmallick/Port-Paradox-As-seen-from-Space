# Finish the pandoc .docx in Microsoft Word: styles, page setup, contents field, footer, tables.
# Usage: pwsh -File finish_docx.ps1 <in.docx> <out.docx> <qa.pdf>
param([string]$In, [string]$Out, [string]$QaPdf)
$ErrorActionPreference = 'Stop'
function RGBc([int]$r, [int]$g, [int]$b) { return $r + 256 * $g + 65536 * $b }
$NAVY = RGBc 11 31 58; $TEAL = RGBc 14 124 123; $GREY = RGBc 91 102 117; $AMBER = RGBc 201 138 43
$TINT = RGBc 243 245 248; $WARM = RGBc 251 244 232; $GOLD = RGBc 245 213 138; $RULE = RGBc 213 218 225

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
  $doc = $word.Documents.Open($In)

  # page: A4, 2 cm margins, footer only from page 2
  $ps = $doc.PageSetup
  $ps.PageWidth = 595.3; $ps.PageHeight = 841.9
  $ps.TopMargin = 56.7; $ps.BottomMargin = 56.7; $ps.LeftMargin = 56.7; $ps.RightMargin = 56.7
  $ps.DifferentFirstPageHeaderFooter = $true

  function St($name) { try { return $doc.Styles.Item($name) } catch { return $null } }
  function SetFont($st, $font, $size, $color, $bold) {
    if ($st -eq $null) { return }
    $st.Font.Name = $font; $st.Font.Size = [double]$size; $st.Font.Color = $color; $st.Font.Bold = [int]$bold
  }
  foreach ($n in 'Normal', 'Body Text', 'First Paragraph', 'Compact') {
    $s = St $n; SetFont $s 'Segoe UI' 9.5 (RGBc 29 39 51) $false
    if ($s) { $s.ParagraphFormat.SpaceAfter = 5.0; $s.ParagraphFormat.SpaceBefore = 0.0; $s.ParagraphFormat.LineSpacingRule = 5; $s.ParagraphFormat.LineSpacing = 13.5 }
  }
  $s = St 'Compact'; if ($s) { $s.ParagraphFormat.SpaceAfter = 2.0 }
  $h = St 'Heading 1'; SetFont $h 'Georgia' 20 $NAVY $false
  $h.ParagraphFormat.PageBreakBefore = $true; $h.ParagraphFormat.SpaceAfter = 10.0; $h.ParagraphFormat.SpaceBefore = 0.0
  $h = St 'Heading 2'; SetFont $h 'Georgia' 13.5 $NAVY $false; $h.ParagraphFormat.SpaceBefore = 14.0; $h.ParagraphFormat.SpaceAfter = 4.0
  $h = St 'Heading 3'; SetFont $h 'Georgia' 11.5 $TEAL $false; $h.ParagraphFormat.SpaceBefore = 10.0; $h.ParagraphFormat.SpaceAfter = 3.0
  $h = St 'Heading 4'; if ($h) { SetFont $h 'Georgia' 11 $NAVY $false }

  $map = @{
    'Chapter Title'    = @('Georgia', 22, $NAVY, $false);
    'Lead Heading'     = @('Georgia', 17, $NAVY, $false);
    'Lead Paragraph'   = @('Georgia', 11, (RGBc 43 56 70), $false);
    'Exhibit Label'    = @('Segoe UI', 8, $TEAL, $true);
    'Exhibit Title'    = @('Georgia', 12, $NAVY, $false);
    'Exhibit Subtitle' = @('Segoe UI', 8, $GREY, $false);
    'Source Note'      = @('Segoe UI', 7.5, $GREY, $false);
    'Box Heading'      = @('Segoe UI', 9.5, $NAVY, $true);
    'Takeaway'         = @('Georgia', 10.5, $NAVY, $false);
    'Note Box'         = @('Segoe UI', 9, (RGBc 29 39 51), $false);
    'Side Box'         = @('Segoe UI', 9, (RGBc 29 39 51), $false);
    'Dark Box'         = @('Georgia', 10.5, (RGBc 255 255 255), $false);
    'Key Messages'     = @('Georgia', 10.5, $NAVY, $false);
    'Hero Number'      = @('Georgia', 20, $TEAL, $false);
    'Question Line'    = @('Segoe UI', 9.5, (RGBc 43 56 70), $false);
    'TOC Heading'      = @('Georgia', 20, $NAVY, $false);
    'Cover'            = @('Segoe UI', 9, $NAVY, $false)
  }
  foreach ($k in $map.Keys) { $s = St $k; $v = $map[$k]; SetFont $s $v[0] $v[1] $v[2] $v[3] }
  foreach ($k in 'Exhibit Label', 'Exhibit Title', 'Exhibit Subtitle', 'Box Heading', 'Lead Heading', 'Chapter Title') {
    $s = St $k; if ($s) { $s.ParagraphFormat.KeepWithNext = $true; $s.ParagraphFormat.SpaceAfter = 3.0 }
  }
  $s = St 'Exhibit Label'; if ($s) { $s.ParagraphFormat.SpaceBefore = 12.0; $b = $s.ParagraphFormat.Borders.Item(-1); $b.LineStyle = 1; $b.LineWidth = 4; $b.Color = $NAVY }
  $s = St 'Chapter Title'; if ($s) { $s.ParagraphFormat.SpaceAfter = 12.0 }
  $s = St 'Takeaway'; if ($s) { $s.ParagraphFormat.SpaceBefore = 10.0; $b = $s.ParagraphFormat.Borders.Item(-1); $b.LineStyle = 1; $b.LineWidth = 12; $b.Color = $TEAL }
  foreach ($pair in @(@('Note Box', $WARM), @('Side Box', $TINT), @('Dark Box', $NAVY))) {
    $s = St $pair[0]
    if ($s) {
      $s.ParagraphFormat.Shading.BackgroundPatternColor = $pair[1]
      $s.ParagraphFormat.LeftIndent = 6.0; $s.ParagraphFormat.RightIndent = 6.0; $s.ParagraphFormat.SpaceAfter = 4.0
      $b = $s.ParagraphFormat.Borders.Item(-2); $b.LineStyle = 1; $b.LineWidth = 18; $b.Color = $(if ($pair[0] -eq 'Dark Box') { $NAVY } else { $AMBER })
    }
  }
  $s = St 'Cover'; if ($s) { $s.ParagraphFormat.Alignment = 1 }
  $s = St 'Hyperlink'; if ($s) { $s.Font.Color = $TEAL }

  # cover on its own page
  $first = $doc.Paragraphs.Item(1).Range
  $first.InsertParagraphAfter()
  $after = $doc.Paragraphs.Item(2).Range
  $after.InsertBreak(7)

  # contents field
  $f = $doc.Content.Find
  $f.ClearFormatting()
  if ($f.Execute('[[TOC]]')) {
    $r = $doc.Content
    $r.Find.Execute('[[TOC]]') | Out-Null
    $r.Text = ''
    $doc.TablesOfContents.Add($r, $true, 1, 1) | Out-Null
  }

  # tables
  foreach ($t in $doc.Tables) {
    $t.AllowAutoFit = $true
    $t.AutoFitBehavior(2)
    $t.Range.Font.Size = 8.0
    $t.Range.ParagraphFormat.SpaceAfter = 1.0
    $t.TopPadding = 2.0; $t.BottomPadding = 2.0; $t.LeftPadding = 4.0; $t.RightPadding = 4.0
    if ($t.Rows.Count -gt 1) {
      $t.Borders.InsideLineStyle = 1; $t.Borders.InsideColor = $RULE
      $t.Borders.OutsideLineStyle = 1; $t.Borders.OutsideColor = $RULE
      $hr = $t.Rows.Item(1)
      $hr.Shading.BackgroundPatternColor = $NAVY
      $hr.Range.Font.Color = (RGBc 255 255 255); $hr.Range.Font.Bold = 1
      $hr.HeadingFormat = -1
      $hr.Range.ParagraphFormat.KeepWithNext = -1
      $t.Rows.AllowBreakAcrossPages = 0
    } else {
      $t.Borders.Enable = 0
      $t.Range.Font.Size = 9.0
    }
  }

  # footer
  $sec = $doc.Sections.Item(1)
  $ft = $sec.Footers.Item(1).Range
  $ft.Text = "The Port Paradox, Seen from Space  |  Almas Uddin Mallick  |  Page "
  $ft.Font.Name = 'Segoe UI'; $ft.Font.Size = 7.5; $ft.Font.Color = $GREY
  $ft.Collapse(0)
  $doc.Fields.Add($ft, 33) | Out-Null

  $doc.TablesOfContents.Item(1).Update() | Out-Null
  $doc.Fields.Update() | Out-Null
  $doc.SaveAs2($Out, 16)
  $doc.ExportAsFixedFormat($QaPdf, 17)
  Write-Output ("pages: " + $doc.ComputeStatistics(2))
  $doc.Close(0)
} finally {
  $word.Quit()
  [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
