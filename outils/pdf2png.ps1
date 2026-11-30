# Convertit la 1re page d'un PDF en PNG (tableau de synthèse : xlsx -> PDF -> PNG). Usage : outils/pdf2png.ps1 -Pdf <fichier.pdf> -Out <image.png> -Width <largeur>
param([string]$Pdf, [string]$Out, [int]$Width)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Data.Pdf.PdfDocument, Windows.Data.Pdf, ContentType = WindowsRuntime]
$null = [Windows.Storage.Streams.InMemoryRandomAccessStream, Windows.Storage.Streams, ContentType = WindowsRuntime]
$asTask = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' } | Select-Object -First 1
$asTaskAction = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncAction' } | Select-Object -First 1
function Await($op, [Type]$t) { $task = $asTask.MakeGenericMethod($t).Invoke($null, @($op)); $task.Wait(); $task.Result }
$file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($Pdf)) ([Windows.Storage.StorageFile])
$doc = Await ([Windows.Data.Pdf.PdfDocument]::LoadFromFileAsync($file)) ([Windows.Data.Pdf.PdfDocument])
$page = $doc.GetPage(0)
$opts = New-Object Windows.Data.Pdf.PdfPageRenderOptions
$opts.DestinationWidth = $Width
$opts.DestinationHeight = [uint32][Math]::Round($Width * $page.Size.Height / $page.Size.Width)

$stream = New-Object Windows.Storage.Streams.InMemoryRandomAccessStream
try { $asTaskAction.Invoke($null, @($page.RenderToStreamAsync($stream, $opts))).Wait() } catch { $_.Exception.InnerException.InnerException; throw }
$net = [System.IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($stream.GetInputStreamAt(0))
$fs = [System.IO.File]::Create($Out); $net.CopyTo($fs); $fs.Close()
"$Out $($opts.DestinationWidth)x$($opts.DestinationHeight) pages=$($doc.PageCount)"
