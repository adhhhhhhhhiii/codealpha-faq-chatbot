# Manual UI checklist — CodeAlpha FAQ Chatbot

Run `python main.py`, then tick every item. Mark any item you cannot
complete with the reason.

## Startup

- [ ] The window opens at 800x600 with no traceback in the terminal
- [ ] The title bar reads "CodeAlpha FAQ Assistant"
- [ ] The hero card shows "Turn your questions into answers" with the
      robot mascot at the right
- [ ] The welcome message from the assistant is visible as the first row
- [ ] Four quick questions are listed in the suggestions card
- [ ] Tabs read: Suggested, Eligibility, Fees, Certificates, Contact

## Sending messages

- [ ] Type "What is the refund policy?" and press Enter: the answer
      appears with an ASSISTANT label and a timestamp
- [ ] Your question appears as a YOU row on the right side
- [ ] The input clears after sending and the cursor returns to it
- [ ] Clicking the Send button works the same as Enter
- [ ] Clicking a quick question sends it without typing
- [ ] The Quick answers dropdown sends the selected question and
      resets to its placeholder label
- [ ] The view scrolls down to the newest message automatically

## Threshold and suggestions

- [ ] Type "what is the weather today": the reply starts with
      "I do not know"
- [ ] The suggestions panel changes to CLOSEST QUESTIONS with exactly
      three clickable questions
- [ ] Clicking one of those questions sends it and gets a real answer
- [ ] After a real answer, the panel returns to the category view

## Categories

- [ ] Clicking Fees lists the fee and refund questions
- [ ] Clicking Certificates lists certificate questions
- [ ] Clicking Contact lists contact questions
- [ ] The active tab is highlighted and bold
- [ ] The Suggestions toggle hides the card; clicking again restores it

## Edge cases

- [ ] Press Send with an empty box: polite "Please type a question"
      reply, no crash
- [ ] Type only punctuation (!!! ???) and send: readable-words reply
- [ ] Type a greeting ("hello"): greeting reply
- [ ] Type "thank you": thanks reply
- [ ] Type "bye": goodbye reply
- [ ] Paste 3000 characters: the counter turns red past 2000 and the
      reply explains the length limit
- [ ] Type a long real question and confirm it is still answered

## Keyboard and focus

- [ ] Tab moves: input, Suggestions, Quick answers, Send, tabs, Clear
- [ ] Every focused control shows a visible blue focus border
- [ ] Enter in the input sends the message
- [ ] The window can be resized down to 600x450 without losing buttons
- [ ] The transcript stays scrollable at the minimum size

## Clear and failure handling

- [ ] Clear Chat removes all rows and restores the welcome message
- [ ] Clear Chat resets the suggestions panel to Suggested
- [ ] Rename `faqs.json` and restart: a clear error dialog appears,
      not a traceback; restore the file afterwards
- [ ] Break the JSON syntax and restart: the dialog names the file and
      the problem; restore the file afterwards
