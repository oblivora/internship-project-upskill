# File Organizer

Scans a directory and moves files into categorized subfolders. Built with Python standard library only.

## Files

```
file_organizer/
├── app.py       # Server + all logic
├── index.html   # Browser UI
└── README.md
```

## Run

```bash
python app.py
```

Then open: http://localhost:8002

## Features

- Enter any directory path to scan its files
- Preview files grouped by category before moving
- One click to organize: files are moved into subfolders

## Categories

| Folder     | Extensions                                      |
|------------|-------------------------------------------------|
| Images     | jpg, jpeg, png, gif, bmp, svg, webp, ico, tiff  |
| Documents  | pdf, doc, docx, xls, xlsx, ppt, pptx, txt, csv |
| Videos     | mp4, mkv, avi, mov, wmv, flv, webm              |
| Audio      | mp3, wav, aac, flac, ogg, m4a                   |
| Archives   | zip, tar, gz, rar, 7z, bz2                      |
| Code       | py, js, ts, html, css, java, c, cpp, json, xml  |
| Others     | everything else                                 |

## Requirements

Python 3.6+ — no external packages needed.
