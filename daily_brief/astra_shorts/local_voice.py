"""Offline preview speech shared by the opening and showcase."""
import os
import subprocess as sp

flite=' flite ' in sp.check_output(['ffmpeg','-hide_banner','-filters'],text=True)
if not flite and os.name!='nt':
    raise RuntimeError('Use an FFmpeg build with the flite filter for offline speech.')

def windows_voice(who,src,temp):
    # Pass only a fixed script to PowerShell. User dialogue stays in a text file.
    script="""
    $ErrorActionPreference = 'Stop'
    Add-Type -AssemblyName System.Speech
    $s = New-Object System.Speech.Synthesis.SpeechSynthesizer
    try {
        $s.SelectVoiceByHints([System.Speech.Synthesis.VoiceGender]$env:ASTRA_GENDER)
        $s.SetOutputToWaveFile($env:ASTRA_WAVE)
        $s.Speak([System.IO.File]::ReadAllText($env:ASTRA_TEXT))
    } finally { $s.Dispose() }
    """
    env=dict(os.environ,ASTRA_GENDER='Male' if who=='O' else 'Female',
             ASTRA_WAVE=str(temp.resolve()),ASTRA_TEXT=str(src.resolve()))
    sp.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',script],env=env,check=True)

