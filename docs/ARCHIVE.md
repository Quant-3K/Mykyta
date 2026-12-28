# Original Stage 0 handoff

The working documents summarize prior decisions. The original QT-Mykyta-Stage-0.zip, detailed audit reports, sources.csv and reference outputs have not been imported. Keep the original zip outside version control.

From the repository root run the following command against the previously saved file.

```powershell
py -3 tools/verify_stage0.py "$HOME\Downloads\QT-Mykyta-Stage-0.zip"
```

The checker reads the 18 expected entries and compares the 17 payloads to the internal manifest without extracting or executing them. This checks internal consistency only. It cannot authenticate the archive or establish that this working edition matches it. Review original documents and preserve them under a separate versioned location before reconciling changes.
