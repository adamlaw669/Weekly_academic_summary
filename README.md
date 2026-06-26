# Stats 200L - Weekly Summary Generator

A Streamlit application for generating formatted weekly academic summaries from course details. Converts your weekly course activities into clean, structured WhatsApp messages ready for study group communication.

## Features

- Add multiple courses with titles, codes, class days, topics, and assignments
- Generate structured WhatsApp-formatted summaries automatically
- Optional AI polishing via NVIDIA's OpenAI-compatible API
- View and manage summary history in the sidebar
- Download all summaries as JSON
- Professional, emoji-free output

## Requirements

- Python 3.8+
- Streamlit
- OpenAI (optional, for AI polishing)
- python-dotenv (optional, for environment variable loading)

## Installation

1. Clone or download the project.

2. Install dependencies:

```bash
pip install streamlit openai python-dotenv
```

## Configuration

Set environment variables in a `.env` file in the project directory:

```
NVIDIA_API_KEY=your_api_key_here
NVIDIA_MODEL=meta/llama-3.3-70b-instruct
```

- `NVIDIA_API_KEY`: Get a free key from https://build.nvidia.com
- `NVIDIA_MODEL`: The model ID from NVIDIA's platform (optional, defaults to Llama 3.3 70B)

The app works without an API key—it will format the summary itself instead of polishing it.

## Usage

Run the application:

```bash
streamlit run weekly_summary.py
```

The app will open in your browser at `http://localhost:8501`.

### Workflow

1. Enter the week label (defaults to current week)
2. Add course details:
   - Course title
   - Course code
   - Days classes occurred
   - Topics covered
   - Assignment details and due date
3. Click "Generate summary" to create the formatted message
4. Copy the message from the output box and paste into WhatsApp
5. View and manage previous summaries in the sidebar

## Files

- `weekly_summary.py`: Main application
- `summaries.json`: History of generated summaries (auto-created)
- `.env`: Environment variables (create manually)

## Notes

- Summaries are stored in `summaries.json` and displayed in the sidebar for quick access
- The app supports multiple courses per week
- Without an API key, summaries use a clean, predefined format
- With an API key, the NVIDIA model refines wording while maintaining accuracy
