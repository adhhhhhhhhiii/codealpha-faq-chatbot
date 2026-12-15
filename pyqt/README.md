# CodeAlpha FAQ Chatbot

A desktop chatbot that answers frequently asked questions about the
CodeAlpha virtual internship. Built for Task 2 of the CodeAlpha
Artificial Intelligence internship.

## Task description

Task 2 asks for a chatbot that collects FAQs on one topic, preprocesses
the text with NLTK, matches the user's question to the stored FAQs with
cosine similarity, and shows the best answer as a chatbot reply. This
project meets every part of that requirement:

- 15 FAQs about the CodeAlpha internship stored in `faqs.json`
- NLTK preprocessing: lowercase, tokenization, punctuation removal,
  stopword removal (keeping what/when/where/how/who/which) and
  lemmatization
- TF-IDF vectors compared with cosine similarity in `matcher.py`
- The best answer is shown as a chat message, with a clickable
  suggestion list when the score is below the threshold

## Features

- Light card-based interface matching the approved design mockup
- Plain chat rows with Assistant/You labels and timestamps
- Four quick questions, plus category tabs (Suggested, Eligibility,
  Fees, Certificates, Contact)
- Round dark Send button; Enter sends the message
- Three clickable closest questions when the bot does not know the answer
- Greeting, thanks and goodbye replies handled without matching
- Character counter that turns red above 2000 characters
- Clear Chat resets the conversation to the welcome message
- Visible keyboard focus and a logical Tab order
- Clear error dialog if `faqs.json` is missing or broken
- Robot mascot drawn with QPainter, so no image files are needed

## Errors handled

| Situation | How it is shown |
|---|---|
| `faqs.json` missing or broken | Startup dialog: "Could not start the FAQ assistant", program exits with code 1 |
| NLTK data missing and cannot download | Startup dialog with the downloader command to run |
| Empty message | Bot replies in the chat: "Please type a question..." |
| Over 2000 characters | Counter turns red; the bot replies that the message is too long |
| Only punctuation or numbers | Bot replies that it did not understand |
| Question not in the FAQ list | Bot replies it does not know and offers three closest questions as buttons |

## Setup

```bash
cd CodeAlpha_FAQChatbot
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

NLTK data (punkt_tab, stopwords, wordnet) downloads automatically on
first run. If the machine is offline, the program shows this message:

```
python -m nltk.downloader punkt_tab stopwords wordnet
```

## How to run

```bash
python main.py
```

## Run the tests

```bash
python -m pytest tests/ -v
```

## How it works in plain words

1. `faqs.json` holds 15 questions, several reworded versions of each
   question, the answer, and the source URL the answer came from.
2. When the program starts, `nlp.py` cleans every stored question: it
   lowercases it, splits it into words, drops punctuation and common
   filler words like "the" and "is", and reduces words to their base
   form ("fees" becomes "fee").
3. `matcher.py` turns those cleaned questions into TF-IDF vectors. TF-IDF
   gives more weight to words that are rare across the corpus, so
   specific words like "refund" matter more than common ones.
4. When you type a question, it goes through the same cleaning and
   becomes one vector.
5. Cosine similarity compares your vector with every stored vector and
   returns a score between 0 and 1.
6. If the best score is 0.40 or higher, the matching answer is shown.
   If it is lower, the bot says it does not know and offers the three
   closest questions as buttons.
7. Very short social messages (hello, thanks, bye) are answered
   directly, but only when every word in the message is a social word,
   so a real question containing the word "quit" is still matched
   normally.

## Project structure

```
CodeAlpha_FAQChatbot/
  main.py          entry point: creates the app and the window
  ui.py            all widgets, layout and the stylesheet
  nlp.py           NLTK preprocessing
  matcher.py       TF-IDF matching and threshold
  faqs.json        15 FAQs with sources
  tests/
    conftest.py    shared fixtures
    test_nlp.py    preprocessing tests
    test_matcher.py matching and error tests
    test_ui.py     window behaviour tests
  requirements.txt
  README.md
  MANUAL_CHECKLIST.md
  .gitignore
```

`nlp.py` and `matcher.py` never import PyQt6, so the logic can be tested
without a screen.

## Screenshot

![FAQ chatbot main window](screenshot.png)

[PLACEHOLDER: replace `screenshot.png` with a screenshot of the running
window before submitting]

## Limitations

- Matching depends on the wording of the stored FAQs. Questions about
  topics that are not in `faqs.json` are answered with the "I do not
  know" reply.
- The threshold of 0.40 was measured against the current 15 FAQs.
  Adding many new entries may require re-tuning it in `matcher.py`.
- Office hours are not published by CodeAlpha, so that answer contains
  a `[PLACEHOLDER: office hours]` that must be filled in before use.
- Answers are read from `faqs.json` at startup. Editing the file while
  the program is running has no effect until it is restarted.
- The chatbot answers from a fixed list. It does not hold a general
  conversation and it does not use an external language model.
