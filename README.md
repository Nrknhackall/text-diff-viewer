# Text Diff Viewer

Create a unified line diff between two local UTF-8 text files. The inputs are read only, and original line endings are preserved so CRLF/LF-only changes remain visible. Send output to the console or save it atomically to a separate file.

```powershell
py -3.12 .\text_diff_viewer.py .\old.txt .\new.txt
py -3.12 .\text_diff_viewer.py .\old.txt .\new.txt --context 0 --output .\changes.diff
py -3.12 -m unittest discover -s tests -v
```

Exit code 0 means files are identical, 1 means a difference was found, and 2 means input or options were invalid. Context lines are limited to 0–1000.
