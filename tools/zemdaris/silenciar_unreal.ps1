# Silencia SOLO Unreal, los ejecutables de prueba, la app de Claude y los Chrome de prueba de los agentes (mezclador de Windows). No toca el volumen del sistema ni otras apps.
# Deshacer: silenciar_unreal.ps1 -Activar
param([switch]$Activar, [switch]$UnaVez, [string]$Patron = '^(UnrealEditor|UnrealEditor-Cmd|VR_Test|UnrealGame|claude|ffplay)$')
Add-Type -TypeDefinition @"
using System; using System.Runtime.InteropServices; using System.Diagnostics; using System.Collections.Generic; using System.Text.RegularExpressions;
[ComImport, Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")] class MMDE {}
[ComImport, Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IMMDE { int EnumAudioEndpoints(int f, int m, out IMMDC c); }
[ComImport, Guid("0BD7A1BE-7A1A-44DB-8397-CC5392387B5E"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IMMDC { int GetCount(out int n); int Item(int i, out IMMD d); }
[ComImport, Guid("D666063F-1587-4E43-81F1-B948E807363F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IMMD { int Activate(ref Guid id, int ctx, IntPtr p, [MarshalAs(UnmanagedType.IUnknown)] out object o); }
[ComImport, Guid("77AA99A0-1BD6-484F-8BC7-2C654C9A9B6F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IASM2 { int a(); int b(); int GetSessionEnumerator(out IASE e); }
[ComImport, Guid("E2F5BB11-0570-40CA-ACDD-3AA01277DEE8"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IASE { int GetCount(out int n); int GetSession(int i, out IASC2 s); }
[ComImport, Guid("bfb7ff88-7239-4fc9-8fa2-07c950be9c6d"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IASC2 { int a(); int b(); int c(); int d(); int e(); int f(); int g(); int h(); int i(); int j(); int k(); int GetProcessId(out uint pid); }
[ComImport, Guid("87CE5498-68D6-44E5-9215-6DA47EF883D8"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface ISAV { int SetMasterVolume(float v, ref Guid g); int GetMasterVolume(out float v); int SetMute([MarshalAs(UnmanagedType.Bool)] bool m, ref Guid g); int GetMute([MarshalAs(UnmanagedType.Bool)] out bool m); }
public static class Mudo { public static List<string> Poner(string pat, bool mudo, int[] extra) { var r = new List<string>(); var en = (IMMDE)(object)new MMDE(); IMMDC c; en.EnumAudioEndpoints(0, 1, out c); int n; c.GetCount(out n);
 for (int i = 0; i < n; i++) { IMMD d; c.Item(i, out d); var id = typeof(IASM2).GUID; object o; if (d.Activate(ref id, 23, IntPtr.Zero, out o) != 0) continue; IASE e; ((IASM2)o).GetSessionEnumerator(out e); int k; e.GetCount(out k);
  for (int j = 0; j < k; j++) { IASC2 s; e.GetSession(j, out s); uint pid; s.GetProcessId(out pid); string nom; try { nom = Process.GetProcessById((int)pid).ProcessName; } catch { continue; }
   if (!Regex.IsMatch(nom, pat) && Array.IndexOf(extra, (int)pid) < 0) continue; var v = (ISAV)s; bool m; v.GetMute(out m); if (m != mudo) { var g = Guid.Empty; v.SetMute(mudo, ref g); r.Add(nom + " " + pid + (mudo ? " silenciado" : " con sonido")); } } } return r; } }
"@
if ($Activar) { [Mudo]::Poner($Patron, $false, @()); return }
# Chrome de prueba = lanzado por Playwright; el Chrome de Beltran no lleva esa bandera
function ChromePrueba { $c = Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" -Property ProcessId, ParentProcessId, CommandLine
    $raiz = @($c | Where-Object { $_.CommandLine -match '--disable-field-trial-config|playwright' } | ForEach-Object { [int]$_.ProcessId })
    @($raiz) + @($c | Where-Object { $raiz -contains [int]$_.ParentProcessId } | ForEach-Object { [int]$_.ProcessId }) }
$n = 0; $extra = [int[]]@()
do { try { if ($n % 5 -eq 0) { $extra = [int[]]@(ChromePrueba) }; $n++; [Mudo]::Poner($Patron, $true, $extra) } catch { $_.Exception.Message }; if (-not $UnaVez) { Start-Sleep -Milliseconds 400 } } while (-not $UnaVez)
