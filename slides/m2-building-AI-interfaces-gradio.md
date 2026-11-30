---
marp: true
theme: default
paginate: true
---

<!-- _class: lead -->

# M2 · Put a Web Interface Around a Claude Call

A Python function that calls Claude only runs in the terminal. Gradio turns it into a web page anyone can use.

- Turn `ask_claude()` into a browser app with **`gr.Interface`**.
- Add inputs, and see how each one reaches your function.
- Build a **Nano Bank statement explainer** that people can use without a terminal.

<!--
Snippet: snippets/m2_gradio/1_interface.py. It reuses the Claude call from M1 and adds three lines of Gradio. The session ends with a Nano Bank lab that combines the bank API, Claude and a Gradio form.
-->

---

# M2.1 · A terminal script is not an application

| Terminal script | Web interface |
|---|---|
| The user edits code to change the question | The user types into a box |
| Only someone with Python can run it | Anyone with the link can use it |
| Output is printed to the console | Output appears on the page |

**Gradio** builds that web page from a plain Python function. You write no HTML or JavaScript.

<!--
Gradio is an open-source Python library for building web interfaces around functions, especially machine learning models. Hugging Face Spaces hosts thousands of Gradio apps, so it is a common way to share AI demos. Streamlit and FastAPI with a frontend are alternatives. Gradio is the fastest route from a function to a usable demo.
Reference: https://www.gradio.app/guides/quickstart
-->

---

# M2.1 · Start with an ordinary function

```python
def ask_claude(question):
    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=256,
        messages=[{"role": "user", "content": question}],
    )
    return "\n".join(block.text for block in response.content if block.type == "text")
```

A string goes in and a string comes out. That is the same Claude call from M1, wrapped in a function.

<!--
The return line keeps only the text blocks. Claude returns a list of content blocks, and a thinking block can come before the text, so response.content[0].text can fail. This is the same fix as in M1. The function knows nothing about Gradio, so you can test it on its own first: print(ask_claude("What is net flow?")). If it fails in the terminal, it will also fail in the browser. Debug the function before you debug the interface.
-->

---

# M2.1 · Three lines turn the function into a web app

```python
import gradio as gr

demo = gr.Interface(fn=ask_claude, inputs="textbox", outputs="textbox")
demo.launch(server_name="127.0.0.1", share=True)
```

```
textbox  ──►  ask_claude(question)  ──►  textbox
 (input)          (your function)          (output)
```

- `fn`: the function to call when the user clicks **Submit**
- `inputs`: what the user fills in
- `outputs`: where the return value is shown

<!--
"textbox" is shorthand for gr.Textbox(). Gradio creates a text box for the input, a Submit button, and a text box for the output. When the user clicks Submit, Gradio reads the input box, calls ask_claude with that value, and puts the returned string in the output box. Your function is called once for each click.
Reference: https://www.gradio.app/docs/gradio/interface
-->

---

# M2.1 · Try it · Run `m2_gradio/1_interface.py`

```bash
uv run snippets/m2_gradio/1_interface.py
```

```
* Running on local URL:  http://127.0.0.1:7860
* Running on public URL: https://<random-id>.gradio.live
```

1. Open the local URL.
2. Ask: *"Explain net flow on a bank statement in one sentence."*
3. Watch the terminal while Claude replies.

**Predict first:** If you ask a second question that says *"Make it shorter"*, will Claude know what *it* means?

<!--
The script needs CLAUDE_API_KEY in .env. A KeyError for CLAUDE_API_KEY means the .env file is missing or the script was run from another folder, because load_dotenv() looks for .env starting from the script's folder. Answer to the prediction: no. gr.Interface passes only the current text box value, so each call is a new conversation. M2.4 comes back to this.
-->

---

# M2.2 · `launch()` decides who can open the app

| Setting | Who can open it |
|---|---|
| `server_name="127.0.0.1"` | Only this computer |
| `server_name="0.0.0.0"` | Other machines on the same network |
| `share=True` | Anyone with the `*.gradio.live` link, through a temporary tunnel |

The code runs on **your** machine in every case. A shared link sends other people's questions to your process and your API key.

<!--
share=True creates a temporary public URL through Gradio's tunnel servers. It expires after a time limit, and it stops working when your script stops. Anyone with the link can use your Claude credits, so share it only with the people who should test the app. For permanent hosting, deploy the app (Hugging Face Spaces, a cloud VM or a container). The API key never reaches the browser, because the browser only sends the text box value to your Python process.
Reference: https://www.gradio.app/guides/sharing-your-app
-->

---

# M2.3 · Each input becomes one function argument

```python
def ask_claude(question, model):
    response = client.messages.create(
        model=model, max_tokens=256,
        messages=[{"role": "user", "content": question}],
    )
    return "\n".join(block.text for block in response.content if block.type == "text")

demo = gr.Interface(
    fn=ask_claude,
    inputs=["textbox",
            gr.Dropdown(["claude-haiku-5-5", "claude-sonnet-5-5"],
                        value="claude-haiku-5-5", label="Model")],
    outputs="textbox",
)
```

The **order** of `inputs` matches the order of the function's parameters: the first input becomes `question` and the second becomes `model`.

<!--
If the lists have different lengths, Gradio raises an error when the user clicks Submit. If the order is swapped, the function receives the wrong values without any error, which is harder to notice. Use a label on each component so users know what each box is for.
-->

---

# M2.3 · The component decides what the user can enter

| Component | User enters | Your function receives |
|---|---|---|
| `gr.Textbox()` | Free text | `str` |
| `gr.Dropdown([...])` | One of your choices | `str` |
| `gr.Number()` | A number | `float` (or `int` with `precision=0`) |
| `gr.Slider(0, 1)` | A value in a range | `float` |
| `gr.Checkbox()` | Yes or no | `bool` |

A dropdown cannot receive a model name you didn't list. **A component that limits the choices also limits the mistakes.**

<!--
Choosing the component is a design decision. A Dropdown of approved model IDs prevents typos and keeps users away from expensive models. A Slider for temperature keeps the value inside the range the API accepts. Gradio converts browser values into Python types before calling your function. Free-text inputs still need checks in your code.
Reference: https://www.gradio.app/docs/gradio/components
-->

---

# M2.3 · Examples show users what to ask

```python
demo = gr.Interface(
    fn=ask_claude,
    inputs=["textbox", gr.Dropdown([...], value="claude-haiku-5-5")],
    outputs="textbox",
    examples=[
        ["Explain net flow in one sentence.", "claude-haiku-5-5"],
        ["What is a withdrawal limit?", "claude-sonnet-5-5"],
    ],
    title="Ask Claude",
)
```

Each example is a row with one value per input. Clicking an example fills in the form.

<!--
Examples help in two ways. Users see the kind of question the app is built for, and testers can rerun the same inputs after every code change. That repeatable set of inputs is the first version of an evaluation set, which M8 builds into a proper test suite.
-->

---

# M2.4 · `Interface` forgets, `ChatInterface` remembers

| | `gr.Interface` | `gr.ChatInterface` |
|---|---|---|
| Function signature | `fn(input1, input2, ...)` | `fn(message, history)` |
| Each call knows | Only the current form values | Every earlier turn |
| Best for | One question, one answer: forms and tools | Conversations |

```python
chat = gr.ChatInterface(reply, title="Claude chatbot")   # snippets/m3_patterns/1_gradio_chatbot.py
```

Claude itself remembers nothing between calls. **Your code** sends the earlier turns every time.

<!--
This answers the prediction from M2.1. With gr.Interface, "Make it shorter" arrives with no earlier message, so Claude cannot know what "it" refers to. gr.ChatInterface passes history to the function, and reply() in m3_patterns/1_gradio_chatbot.py turns that history into the messages list. M3 builds on it to make the Nano Bank chatbot. Choose Interface when each request stands alone, such as explaining one statement. Choose ChatInterface when users ask follow-up questions.
Reference: https://www.gradio.app/docs/gradio/chatinterface
-->

---

# M2.5 · Nano Bank · The interface collects inputs, and the API supplies the facts

```
Account ID, year, month, question     (Gradio form)
        │
        ▼
GET /accounts/{id}/statement/{year}/{month}   (Nano Bank API)
        │  statement JSON
        ▼
Claude: answer only from the statement   (Messages API)
        │
        ▼
Answer shown on the page               (Gradio output)
```

The user never sees JSON or code. Your function joins the three parts together.

<!--
Nano Bank must be running on port 8000. The bank API computes totals such as net_flow, so Claude explains numbers it is given and does not calculate them. That split comes from M0: SQLite stores the facts and Python computes the totals. The model's job is to explain them in plain language.
-->

---

# M2.5 · Nano Bank · The function behind the form

```python
BANK_URL = "http://127.0.0.1:8000"

def explain_statement(account_id, year, month, question):
    url = f"{BANK_URL}/accounts/{account_id}/statement/{int(year)}/{int(month)}"
    statement = httpx.get(url, timeout=10)
    statement.raise_for_status()
    prompt = (f"<statement>\n{json.dumps(statement.json())}\n</statement>\n\n"
              f"Answer using only the statement.\nQuestion: {question}")
    response = client.messages.create(
        model="claude-haiku-5-5", max_tokens=300,
        messages=[{"role": "user", "content": prompt}],
    )
    return "\n".join(block.text for block in response.content if block.type == "text")

demo = gr.Interface(
    fn=explain_statement,
    inputs=[gr.Textbox(value="ACC101", label="Account ID"),
            gr.Number(value=2025, precision=0, label="Year"),
            gr.Number(value=1, precision=0, label="Month"),
            gr.Textbox(label="Question")],
    outputs=gr.Textbox(label="Claude's answer"),
)
```

<!--
Imports needed: json, gradio as gr, httpx (installed with Gradio), Anthropic and load_dotenv, with the client created as in m2_gradio/1_interface.py. int(year) protects the URL in case a Number arrives as a float. raise_for_status() stops the function if the bank returns an error, such as 404 for an unknown account, so Claude is never asked to explain a missing statement. Gradio shows that error on the page. A tested run for ACC101, January 2025, "What was my net flow this month?" returned: "Your net flow for January 2025 was $4,820. This is the $5,000 in total deposits minus the $180 in total withdrawals."
-->

---

# M2.L · Mini lab · Build the statement explainer

**Goal:** A web page where someone types an account and month and gets a plain-language answer about their statement.

1. Start Nano Bank. Check that `curl http://127.0.0.1:8000/accounts/ACC101/statement/2025/1` returns JSON.
2. Build `explain_statement` and the `gr.Interface` from the previous slide.
3. Ask *"What was my net flow this month?"* for ACC101, January 2025.
4. **Check:** Compare Claude's number with `net_flow` in the curl output. They must match.
5. Enter account `ACC999`. What does the page show, and why didn't Claude answer?

**Extension:** Add an `examples=` list with three questions you would use to retest the app after any change.

<!--
Expected result for step 4: net_flow is 4820 (5,000 deposits minus 180 withdrawals). Step 5: the bank returns 404, raise_for_status() raises an error, and Gradio shows an error instead of an answer. That is the correct behavior: with no statement there are no facts, so an answer would be invented. The extension's examples become a regression set: the same inputs and the same expected numbers after every change.
-->

---

# M2 · Debrief · The interface is the thinnest layer

| Layer | Job | Where it lives |
|---|---|---|
| Interface | Collect inputs, show outputs | Gradio |
| Facts | Store data, compute totals | Nano Bank API and SQLite |
| Language | Explain the facts | Claude |
| Checks | Reject bad input, stop on errors | Your function |

Swapping Gradio for a web or mobile frontend changes only the top row. **Put the logic in the function, not in the interface.**

<!--
Because explain_statement is a plain function, the same logic can later sit behind a FastAPI route, a Slack bot or an agent tool (M7). The interface choice is a delivery decision. Correctness depends on the function and the facts it uses. That is why later modules test the function directly (M8) and not through the browser.
-->
