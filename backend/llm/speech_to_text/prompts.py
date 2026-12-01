TRANSCRIBE_SPEECH_INSTRUCTION = f"""

Transcribe this audio, then summarise it in 1 line.

"""

TRANSCRIBE_FORMATTED_INSTRUCTION = """
Transcribe this audio, then extract the following fields:
- summary: a one-line summary of the audio
- name: the main person name mentioned, or null if none
- place: the main place mentioned, or null if none
"""
