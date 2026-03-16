# CompuStore Virtual Assistant

A simple FAQ chatbot for a computer store ("CompuStore"), built using Python and Streamlit. The chatbot acts as a virtual assistant, capable of understanding user intents (using a pattern-matching approach based on a local JSON knowledge base), managing conversation context, and handling fallback scenarios with relevant topic suggestions.

## Features

- **Intent Recognition**: Uses a custom Natural Language Understanding (NLU) pipeline with token-based similarity, synonym expansion, and a recall-weighted F1 scoring mechanism.
- **Context Management**: Tracks conversation history and maintains an active context to resolve follow-up questions within the same domain.
- **Smart Fallback**: Analyzes unrecognized queries to suggest the most relevant topics based on keyword overlap.
- **Modern UI**: A clean, responsive chat interface built with Streamlit, including a sidebar with satisfaction metrics and available topics.
- **User Satisfaction**: Allows users to rate chatbot responses, tracking positive and negative feedback during the session.

## Prerequisites

- Python 3.10+ (Recommended)
- A virtual environment (recommended)

## Installation

1. Clone or download this repository.
2. Open a terminal in the project root directory (`simple_chatbot`).
3. Create a virtual environment:
   ```bash
   python -m venv .venv
   ```
4. Activate the virtual environment:
   - **Windows (PowerShell)**:
     ```powershell
     .\.venv\Scripts\Activate.ps1
     ```
   - **Windows (Command Prompt)**:
     ```cmd
     .\.venv\Scripts\activate.bat
     ```
   - **Linux/macOS**:
     ```bash
     source .venv/bin/activate
     ```
5. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

To run the chatbot locally, execute the following command from the project root (with the virtual environment activated):

```bash
streamlit run app.py
```

This will start the Streamlit server and automatically open the application in your default web browser at `http://localhost:8501`.

## Project Structure

- `app.py`: The main entry point for the Streamlit web application.
- `requirements.txt`: Python package dependencies.
- `data/knowledge_base.json`: The local knowledge base containing intents, training patterns, responses, and a synonym map.
- `src/`: Core logic modules.
  - `processor.py`: Text normalization, tokenization, and keyword extraction.
  - `intents.py`: Intent matching engine using token similarity.
  - `context.py`: Conversation context and history management.
  - `fallback.py`: Handler for unrecognized queries, providing relevant topic suggestions.
- `tests/`: Pytest test suite covering core functionalities.

## Testing

To run the automated test suite, execute:

```bash
pytest tests/ -v
```
