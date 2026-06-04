# Python Demo Files

This repository contains sample Python scripts for experimentation and learning.

## Files

- `api.py` - Example API integration or helper script.
- `grokapi.py` - Another API-related demo script.
- `jarvis.py` - Main assistant-style script.
- `python.py` - A general Python sample file.
- `pythontest.py` - Test or demo script.
- `3d.py` - A basic 3D demo using `pygame`.
- `run.py` - Starter launcher for the scripts.

## Requirements

Install the required packages before running any script:

```bash
pip install -r requirements.txt
```

## Environment Variables

The repository uses environment variables for API keys. Create a `.env` file or export the variables before running the scripts.

Example `.env` content:

```text
OPENAI_API_KEY=your_openai_key_here
GROQ_API_KEY=your_groq_key_here
```

If you use PowerShell:

```powershell
$env:OPENAI_API_KEY = "your_openai_key_here"
$env:GROQ_API_KEY = "your_groq_key_here"
```

## Common Usage

Run the starter script:

```bash
python run.py jarvis
```

Run another script directly:

```bash
python 3d.py
```

## Notes

- Keep API keys out of source control.
- The `requirements.txt` file captures the main dependencies used by the repository.
- `.gitignore` already excludes virtual environments, editor settings, and `.env` files.
