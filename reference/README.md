# Reference programs

The original command-line tutors that the web modules are modelled on. They use a
local microphone and speakers through PyAudio. They are **not** part of the
deployed web app and are not installed in its Docker image.

| Program | Web module it became |
|---|---|
| `french_tutor_3.py` | Conversation (`static/js/conversation.js`) |
| `vocabulary_agent.py` | Vocabulary (`static/js/vocabulary.js`) |
| `grammar_agent_5.py` | Grammar (`static/js/grammar.js`) |

## Running one

```bash
cd reference
python3 -m venv ve
./ve/bin/pip install -r requirements.txt
export OPENAI_API_KEY="sk-..."
./ve/bin/python french_tutor_3.py
```
