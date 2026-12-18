"""Chapter 2, extra lab for Google Colab: one restaurant, three waiters (90 minutes).

Writes labs/02_Intelligent_Agents/extensions/Extension_Restaurant_Agents_Colab.ipynb and restaurant_tools.py, next to
the notebook: hand out both files. The infographics are stored inside the notebook. The tools file is a copy of
scripts/chapter2/lab04/helpers.py, so change the helper code there. Part 1 is plain Python, Part 2 uses LangChain with a small Hugging Face model,
Part 3 uses Gymnasium. The infographics come from chapter2_lab04_art.py.
"""
import base64
from pathlib import Path

import nbformat as nbf

ASSETS = Path(__file__).resolve().parent / "chapter2" / "lab04"
LAB_PATH = (
    Path(__file__).resolve().parent.parent
    / "labs"
    / "02_Intelligent_Agents"
    / "extensions"
    / "Extension_Restaurant_Agents_Colab.ipynb"
)
TOOLS_PATH = LAB_PATH.with_name("restaurant_tools.py")

# ---------------------------------------------------------------- tasks: (student cell, solution cell)
TASKS = {
    "practice": ("""
# TODO practice: replace the three dots with your first name in quotes, for example "Sita". Then run this cell.
my_name = ...

print("Namaste,", my_name)
""", """
my_name = "Sita"

print("Namaste,", my_name)
"""),
    1: ('''
# TODO Task 1: replace the three dots ... in lines 1, 2, 3 and 4. Then run this cell.

def rule_waiter(message):
    text = message.lower()                       # given: small letters, so "Menu" and "menu" are the same

    if "menu" in text:                           # given: the first rule
        return show_menu, {}

    # TODO line 1: is the word "table" in the text? Write it like the first rule.
    if ...:
        # TODO line 2: how many people? Use number_in(text)
        return find_table, {"people": ...}

    # TODO line 3: is the word "order" in the text?
    if ...:
        # TODO line 4: return the tool order_food, a comma, and a dictionary with "dish" and "quantity".
        #              Use dish_in(text) and number_in(text)
        return ...

    if "bill" in text:                           # given: the last rule
        return get_bill, {}

    return None, {}                              # given: no rule fits


check_1(rule_waiter)                             # given: shows Done, or the line to look at
''', '''
def rule_waiter(message):
    text = message.lower()

    if "menu" in text:
        return show_menu, {}

    if "table" in text:                                                          # line 1
        return find_table, {"people": number_in(text)}                           # line 2

    if "order" in text:                                                          # line 3
        return order_food, {"dish": dish_in(text), "quantity": number_in(text)}  # line 4

    if "bill" in text:
        return get_bill, {}

    return None, {}


check_1(rule_waiter)
'''),
    2: ('''
# TODO Task 2: replace the three dots ... in lines 1 and 2. Then run this cell.

def serve(waiter, message):

    # TODO line 1, DECIDE: give the message to the waiter. You get back the tool and its details.
    action, details = ...

    if action is None:                           # given: the waiter found no rule
        return "Sorry, I did not understand."

    # TODO line 2, ACT: run the tool with its details. Use action(**details)
    return ...


check_2(serve)                                   # given: shows Done, or the line to look at
''', '''
def serve(waiter, message):
    action, details = waiter(message)            # line 1  DECIDE
    if action is None:
        return "Sorry, I did not understand."
    return action(**details)                     # line 2  ACT


check_2(serve)
'''),
    3: ('''
# TODO Task 3: replace the three dots ... in lines 1, 2 and 3. Then run this cell.

# given: the job of the waiter, in words
JOB = ("You are a waiter in a restaurant in Kathmandu. "
       "Always use a tool to help the customer. Then answer in one short sentence.")


def hire_waiter():
    return create_agent(

        # TODO line 1: the brain. Use the variable model, without quotes
        model=...,

        # TODO line 2: the hands. Use the list tools
        tools=...,

        # TODO line 3: the job. Use the text JOB
        system_prompt=...,
    )


waiter = check_3(hire_waiter)                    # given: shows Done, or the line to look at
''', '''
JOB = ("You are a waiter in a restaurant in Kathmandu. "
       "Always use a tool to help the customer. Then answer in one short sentence.")


def hire_waiter():
    return create_agent(
        model=model,                             # line 1
        tools=tools,                             # line 2
        system_prompt=JOB,                       # line 3
    )


waiter = check_3(hire_waiter)
'''),
    4: ('''
# TODO Task 4: replace the three dots ... in lines 1, 2 and 3. Then run this cell.

tools = tools[:4]                                # given: start with the four old tools


def today_special() -> str:
    # TODO line 1, for the model: write between the triple quotes what the tool does and when to use it.
    """..."""

    # TODO line 2, for the customer: one sentence with your special dish, in quotes.
    return ...


# TODO line 3: turn the function into a tool and add it to the list. Use tools.append( ) and tool(today_special)
...


check_4(today_special, tools)                    # given: shows Done, or the line to look at
''', '''
tools = tools[:4]

def today_special() -> str:
    """Tell today's special dish. Use it when the customer asks for a recommendation."""   # line 1
    return "Today's special is jhol momo, momo in a hot sesame soup."                      # line 2

tools.append(tool(today_special))                                                          # line 3


check_4(today_special, tools)
'''),
    5: ('''
# TODO Task 5: replace the three dots ... in lines 1 and 2. Then run this cell.

def choose(Q, state, curiosity):
    if random.random() < curiosity:              # given: sometimes the robot is curious

        # TODO line 1: any of the four moves, a random number from 0 to 3. Use random.randrange(4)
        return ...

    # TODO line 2: the move with the highest guess on this square. Use np.argmax( ) and Q[state]
    return ...


check_5(choose)                                  # given: shows Done, or the line to look at
''', '''
def choose(Q, state, curiosity):
    if random.random() < curiosity:
        return random.randrange(4)               # line 1
    return np.argmax(Q[state])                   # line 2


check_5(choose)
'''),
    6: ('''
# TODO Task 6: replace the three dots ... in lines 1 and 2. Then run this cell.

def learn(Q, state, action, reward, new_state):
    guess = Q[state, action]                     # given: what it expected
    got = reward + 0.9 * Q[new_state].max()      # given: the points now, plus the best guess from the next square

    # TODO line 1: how wrong was the guess? Take what it got, minus the guess.
    surprise = ...

    # TODO line 2: the new guess is the old guess plus half of the surprise.
    Q[state, action] = ...


check_6(learn)                                   # given: shows Done, or the line to look at
''', '''
def learn(Q, state, action, reward, new_state):
    guess = Q[state, action]
    got = reward + 0.9 * Q[new_state].max()
    surprise = got - guess                       # line 1
    Q[state, action] = guess + 0.5 * surprise    # line 2


check_6(learn)
'''),
    "repair": ("""
# TODO: keep step=-6, because the manager wants it. Add ONE more setting inside the brackets,
#       either table= or puddle= with a number of your choice. Then run this cell.
env = new_restaurant(step=-6)
""", "env = new_restaurant(step=-6, puddle=-50)"),
    "bonus": ('''
# TODO Bonus: replace the three dots ... in lines 1 and 2. Then run this cell.

tools = tools[:5]                                # given: start with the five old tools


def deliver_food() -> str:
    # TODO line 1, for the model: what does the tool do, and when should the waiter use it?
    """..."""

    states, points, end = walk(Q)                # given: one walk of the trained robot, with all its squares

    # TODO line 2, for the customer: one sentence with the number of moves. Use f"... {len(states) - 1} moves."
    return ...


if finished(3, 4, 5, 6) and check_bonus(deliver_food):
    tools.append(tool(deliver_food))
    waiter = hire_waiter()
    ask(waiter, "Where is my food?")
    watch(Q, title="At the same moment, on the floor")
''', '''
tools = tools[:5]

def deliver_food() -> str:
    """Send the robot to bring the food. Use it when the customer asks where the food is."""   # line 1
    states, points, end = walk(Q)
    return f"The robot brought the food to the {end} in {len(states) - 1} moves."              # line 2


if finished(3, 4, 5, 6) and check_bonus(deliver_food):
    tools.append(tool(deliver_food))
    waiter = hire_waiter()
    ask(waiter, "Where is my food?")
    watch(Q, title="At the same moment, on the floor")
'''),
}


def md(text):
    return ("markdown", text.strip("\n"))


def code(text, **metadata):
    return ("code", text.strip("\n"), metadata)


def art(name, alt):
    """An infographic, stored in the text as Colab stores its own pictures."""
    data = base64.b64encode((ASSETS / f"{name}.png").read_bytes()).decode()
    return ("markdown", f"![{alt}](data:image/png;base64,{data})")


def fold(title, text):
    return f"<details>\n<summary><b>{title}</b></summary>\n\n{text.strip()}\n\n</details>"


def solution(task, why):
    answer = TASKS[task][1].strip("\n")
    answer = answer.split("\n\n\ncheck_")[0].split("\n\n\nwaiter = check_")[0].split("\n\n\nif finished")[0]
    return fold("Solution", f"```python\n{answer}\n```\n\n{why.strip()}")


FOLDED = {"cellView": "form", "jupyter": {"source_hidden": True}}


def cells():
    return [
        md("""
# Extension: One restaurant, three waiters

**CMP 342 Artificial Intelligence and Neural Network, Chapter 2: Intelligent Agents**<br>
BE Software Engineering, NCIT

A small restaurant in Kathmandu needs help. You build three agents for it, and each one gets its knowledge in a different way.
"""),
        art("1_three", "Three waiter robots. Part 1, the rule waiter: you write every rule, and it knows only the words that you thought of. Part 2, the language waiter: a model has read a lot of text, you describe the tools and it chooses one. Part 3, the learning waiter: it collects points, you choose the points and it finds the way."),
        md("""
| Time | Part | Your TODO |
|---|---|---|
| 0–8 min | Start: two setup cells, meet the restaurant | run the cells, 1 practice TODO |
| 8–25 min | **Part 1** The rule waiter, in plain Python | Task 1: write 4 lines, Task 2: write 2 lines |
| 25–55 min | **Part 2** The language waiter, with LangChain | Task 3: write 3 lines, Task 4: write 3 lines |
| 55–83 min | **Part 3** The learning waiter, with Gymnasium | Task 5: write 2 lines, Task 6: write 2 lines |
| 83–90 min | Compare the three and send your report | short answers |

### How to work

1. **Open it in Colab:** go to [colab.research.google.com](https://colab.research.google.com), choose **File → Upload notebook** and take this file. Then click the folder symbol on the left and upload `restaurant_tools.py`. A normal (CPU) runtime is enough.
2. Go from top to bottom and run every cell with **Shift + Enter**. Where you have to do something yourself, you see the word **TODO**.

| You see | What you do |
|---|---|
| `# TODO line 1: ...` in a code cell | Read the instruction. Replace the three dots `...` **below it** with your code. |
| `# given` in a code cell | Leave this line as it is. |
| **TODO, write** | Double-click the text cell and type your answer. |
| **TODO, talk** | Discuss it with your neighbour. |
| **TODO, predict** | Say what will happen, **before** you run the next cell. |

After a task, run its cell. The check below it shows one of three words:

- **Done**: correct, go on.
- **Not yet**: look at the line it names, change it, and run the cell again.
- **TODO**: there are still three dots in the cell.

**Stuck for three minutes?** Open the **Hint**. Still stuck? Open the **Solution**, read why each line is there, and type it yourself.

Everything you use is free and open to everyone: LangChain and Gymnasium are open source, and the model downloads from Hugging Face without an account.

**TODO, write: your name and roll number.** *(double-click here)*
"""),
        md("""
---
## Start (0–8 min)

**TODO, run:** both setup cells, one after the other. The first one installs the libraries and takes about a minute. Red text about "dependency conflicts" is not a problem here. The second one loads the pictures and checks from the file `restaurant_tools.py` and starts the download of the model.
"""),
        code("""
#@title Setup 1 of 2: install the libraries { display-mode: "form" }
%pip install -q "langchain>=1.0" "gymnasium>=1.3" "transformers>=5.0" torch
print("Libraries are installed.")
""", **FOLDED),
        code("""
# Setup 2 of 2. given: loads the pictures, the checks and the model download from the file restaurant_tools.py
import random

import gymnasium as gym
import numpy as np

try:
    from restaurant_tools import *

    print("Ready. The language model is being downloaded in the background (about 700 MB).")
except ModuleNotFoundError as error:
    if error.name != "restaurant_tools":
        raise
    print("Put the file restaurant_tools.py into the same folder as this notebook, then run this cell again.")
    print("In Colab: click the folder symbol on the left and upload the file there.")
"""),
        md("""
### A practice TODO

Every TODO in this notebook works like this one. Run the cell once **before** you change it. Python says `Namaste, Ellipsis`, because *Ellipsis* is its name for the three dots. Then do the TODO and run the cell again.
"""),
        code(TASKS["practice"][0]),
        md("""
### The restaurant

The waiters cannot cook and cannot count money. For that there are four **tools**: ordinary Python functions. Read them, then run the cell.
"""),
        code('''
MENU = {"momo": 180, "thukpa": 220, "chowmein": 160, "dal bhat": 250, "tea": 40}   # dish: price in rupees
TABLES = {1: 2, 2: 4, 3: 4, 4: 6}                                                  # table: number of seats
orders = []                                                                        # what the guests ordered


def show_menu() -> str:
    """Show all dishes with their prices. Use it when the customer asks what there is to eat or drink."""
    return "We have " + ", ".join(f"{dish} (Rs {price})" for dish, price in MENU.items()) + "."


def find_table(people: int) -> str:
    """Find a free table for a number of people. Use it when customers want to sit down."""
    for table, seats in TABLES.items():
        if seats >= people:
            return f"Table {table} is free. It has {seats} seats."
    return "Sorry, no table is big enough."


def order_food(dish: str, quantity: int) -> str:
    """Send an order to the kitchen. Use it when the customer wants to eat or drink a dish."""
    dish = dish.lower().strip()
    if dish not in MENU:
        return f"Sorry, {dish} is not on our menu."
    orders.append((dish, quantity))
    return f"The kitchen is making {quantity} {dish}. Price: Rs {MENU[dish] * quantity}."


def get_bill() -> str:
    """Add up the bill. Use it when the customer wants to pay."""
    if not orders:
        return "Nothing was ordered yet."
    return f"The total is Rs {sum(MENU[dish] * quantity for dish, quantity in orders)}."


print(find_table(people=3))
print(order_food(dish="momo", quantity=2))
print(get_bill())
orders.clear()                       # the test is over, so the kitchen forgets it
'''),
        md("""
Every function starts with a sentence in triple quotes, the **docstring**. In Part 1 it is only a note for you. In Part 2 it becomes the most important line of the function.

---
## Part 1: The rule waiter (8–25 min)

The simplest agent is a list of rules: *if you hear this, do that*. In the lecture we called it a **simple reflex agent**. The loop is the same as always: a message comes in (**sense**), a rule chooses a tool (**decide**), and the tool does the work (**act**).
"""),
        art("2_rules", "A customer says: A table for 4, please. Task 1, DECIDE: the rules are tried from top to bottom. The word menu is not in the text, the word table is, so the tool is find_table. Task 2, ACT: find_table(people=4) answers: Table 2 is free, it has 4 seats. Below, a customer says: There are 3 of us, where can we sit? No rule fits, because the word table is missing."),
        md("""
### Task 1: The rules

The waiter needs two small helpers to pick details out of a sentence. They are ready in `restaurant_tools.py`: `number_in(text)` gives the first number in a sentence (1 if there is none), and `dish_in(text)` gives the first dish of the menu. Run the cell and look at the results.
"""),
        code('''
print(number_in("a table for 4"), "|", number_in("two momo"), "|", dish_in("i want to order two momo"))
'''),
        md("""
Your waiter returns two things: **which tool**, and **the details** for that tool as a dictionary.

| Line | In words | Pieces you need |
|---|---|---|
| 1 | Is the word *table* in the text? | `"..." in text`, like the first rule |
| 2 | How many people? | `number_in(text)` |
| 3 | Is the word *order* in the text? | `"..." in text` |
| 4 | The tool `order_food`, a comma, and a dictionary with `"dish"` and `"quantity"`. | `dish_in(text)`, `number_in(text)` |

Write `order_food` **without** brackets after it. The waiter only names the tool. It does not run it yet.

> **TODO, Task 1.** Write lines 1 to 4 in the next cell. The first rule, for the menu, is ready: use it as your example.
>
> **Done when** the check shows **Done** for Task 1. It tries four sentences and one that fits no rule.
"""),
        code(TASKS[1][0]),
        md(fold("Hint", """
The table rule and the order rule look the same:

```python
return find_table, {"people": number_in(text)}
return order_food, {"dish": ..., "quantity": ...}
```
""") + "\n\n" + solution(1, """
- **Lines 1 and 3** only look for a word. The waiter does not understand the sentence.
- **Line 2** fills in the one detail that `find_table` asks for: `people`.
- **Line 4** fills in two details. The names `"dish"` and `"quantity"` must be the same as in `def order_food(dish, quantity)`.
""")),
        md("""
### Task 2: From message to answer

The waiter has decided. Now somebody must really run the tool and bring the answer to the customer. That is the job of `serve`.

| Line | In words | Pieces you need |
|---|---|---|
| 1 DECIDE | Give the message to the waiter. You get back the tool and the details. | `waiter(...)`, `message` |
| 2 ACT | Run the tool, hand over the details and return its answer. | `action(**details)` |

**What do the two stars mean?** They unpack a dictionary. `find_table(**{"people": 4})` is the same as `find_table(people=4)`.

> **TODO, Task 2.** Write lines 1 and 2 in the next cell.
>
> **Done when** the check shows **Done** for Task 2. Then run the cell after it and watch your waiter serve a customer.
"""),
        code(TASKS[2][0]),
        md(fold("Hint", "The waiter is a function, so you call it: `waiter(message)`. Do not forget `return` in line 2. It is already there, only the dots must go.") + "\n\n" + solution(2, """
- **Line 1** does not know *which* waiter it gets. Any function that returns a tool and its details fits. This is why we can exchange the waiter later.
- **Line 2** runs the chosen tool. The answer of the tool goes back to the customer.
""")),
        code("""
if finished(1, 2):
    try_waiter(rule_waiter, "A table for 4, please.")
"""),
        md("""
### The test: eight customers

Four of them use the words you thought of. The other four want the same things and say them in another way.

**TODO, predict.** How many of the eight does your waiter serve correctly? Then run the cell.
"""),
        code("""
if finished(1, 2):
    exam(rule_waiter)
"""),
        md("""
**TODO, try and talk (3 min).** Add one more word to a rule in Task 1, for example `if "table" in text or "sit" in text:`, and run the test again. Then say a sentence that breaks your new rule. Who wins in the end, the rules or the customers?

""" + fold("What we think", """
You can always add a word, and a customer can always find another one. "There are 3 of us, where can we sit?" is easy for us because we know what it **means**. The rules see only letters.

Rules are still a good choice when the inputs are few and known: a traffic light, a lift, a form with four buttons. There they are fast, free and never surprising.
""")),
        md("""
---
## Part 2: The language waiter (25–55 min)

Now the waiter gets a brain that has read a lot of text: a small **language model** from Hugging Face. And it gets **LangChain**, an open-source library that many companies use to build agents like this one.

Load both. The model is small: 354 million numbers, about 700 MB. The largest open models are more than a thousand times bigger.
"""),
        code("""
from langchain.agents import create_agent        # builds the agent loop for us
from langchain.tools import tool                 # turns a Python function into a tool

model = load_model()                             # LiquidAI/LFM2.5-350M, see the setup cell
"""),
        md("""
### The model alone

Before we build anything, ask the model for food. Nothing is connected yet. (Long answers are cut off after a while.)
"""),
        code("""
answer = model.invoke("Please bring me one thukpa.")
print(answer.content)
"""),
        md("""
**TODO, talk (1 min).** Did the kitchen get an order? Is what the model says true?

""" + fold("What we saw in our test", """
It wrote a recipe for a *"classic Thai thukpa"*. The customer is still hungry, no order went to the kitchen, and thukpa is a noodle soup from the Himalaya, not from Thailand.
""")),
        md("""
A language model only writes text. It knows nothing about *our* menu, *our* tables and *our* kitchen. When it does not know, it often writes something that only sounds right. To become an agent it needs **tools**.

### Give it the tools

LangChain makes a tool out of a function you already have. Look at what the model will be told.
"""),
        code("""
tools = [tool(show_menu), tool(find_table), tool(order_food), tool(get_bill)]
show_tools(tools)
"""),
        md("""
That is all. The model never sees your Python code, only the name, the inputs and your docstring. (In other projects you will see `@tool` written above a function. It does the same thing.)
"""),
        art("3_hatch", "The model is on the left of a wall and can only read and write text. 1: the customer says: Please bring me one thukpa. 2: the model writes a ticket: order_food thukpa 1. LangChain is the window in the wall and carries the ticket to your Python functions. 3: order_food runs and answers: The kitchen is making 1 thukpa, price 220 rupees. 4: the model reads this and tells the customer. Below: all that the model knows about a tool is its name, its inputs and the docstring."),
        md("""
### Task 3: Build the agent

An agent needs three things: a brain, hands and a job. `create_agent` puts them together and runs the loop from the picture.

| Line | In words | Pieces you need |
|---|---|---|
| 1 | Who decides? | the variable `model` |
| 2 | What can it do? | the list `tools` |
| 3 | Who is it, and how must it behave? | the text `JOB` |

> **TODO, Task 3.** Write lines 1, 2 and 3 in the next cell. They are three names that already exist, so this is short. Before you write, find the brain and the hands in the picture above.
>
> **Done when** the check shows **Done** for Task 3.
"""),
        code(TASKS[3][0]),
        md(fold("Hint", "All three are names that already exist. Write them without quotes: `model=model`.") + "\n\n" + solution(3, """
- **Line 1** could be any chat model. In a company this is often a large model on a server. The rest of your code would stay the same.
- **Line 2** decides what the agent *can* do. It cannot give a discount, because there is no tool for it.
- **Line 3** decides how it *should* behave. It is only a request in words, not a guarantee. You will see the difference soon.
""")),
        md("""
### Watch it work

`invoke` starts the agent. It gives back a **list of messages**: everything that was said on the way to the answer. The numbers are the same as in the picture above.
"""),
        code("""
if finished(3):
    result = waiter.invoke({"messages": [{"role": "user", "content": "Please bring me one thukpa."}]})
    show_steps(result)
"""),
        md("""
### The same eight customers

This takes one to three minutes, because the model runs on a normal processor. The board fills up while you watch.

**TODO, predict.** Will it be better or worse than the rules? Then run the cell.
"""),
        code("""
if finished(3):
    exam(waiter)
"""),
        md("""
You wrote no rule for "Where can we sit?". The model connects the sentence with your docstring, *"Use it when customers want to sit down"*.

### Now be a difficult customer

There is no pizza on our menu. From here on, `ask(waiter, "...")` does the same as the two lines above: it calls `invoke` and draws the steps.
"""),
        code("""
if finished(3):
    ask(waiter, "Do you have pizza?")
    ask(waiter, "I want 1 pizza.")
"""),
        md("""
**TODO, compare (2 min).** Read what the **tool** says and what the **waiter** says. Do they agree? Which of the two would you trust with money?

""" + fold("What we saw in our test", """
1. *"Do you have pizza?"* The waiter used no tool and offered to place an order for pizza. It never looked at the menu.
2. *"I want 1 pizza."* The tool answered *"Sorry, pizza is not on our menu."* The waiter then told the customer: *"Your order for 1 pizza has been placed."*

The second one is worse. The model had the right answer in front of it and still wrote something else. Your result can be different, because another computer or another version can change the text.

**The kitchen was safe in both cases.** No pizza was ordered, because the check stands in the Python code of `order_food`:

```python
if dish not in MENU:
    return f"Sorry, {dish} is not on our menu."
```

Remember this for your own projects: **important rules belong in the code of the tool, not only in the prompt.**
""")),
        md("""
### Task 4: Invent a tool

Guests ask *"What do you recommend today?"* and the waiter has no tool for it. Give it one.

| Line | In words | Pieces you need |
|---|---|---|
| 1 | For the **model**, between the triple quotes: what does the tool do, and when should it be used? | two short sentences, like the docstrings above |
| 2 | For the **customer**: your special dish of today. | a text in quotes |
| 3 | Turn the function into a tool and add it to the list. | `tools.append(...)`, `tool(today_special)` |

> **TODO, Task 4.** Write lines 1, 2 and 3 in the next cell. Take your time for line 1: it is the only line that the model reads.
>
> **Done when** the check shows **Done** for Task 4. In the cells after it, the waiter must use your new tool.
"""),
        code(TASKS[4][0]),
        md(fold("Hint", 'Good docstrings follow one pattern: *"(What it does). Use it when the customer (asks for what)."*') + "\n\n" + solution(4, """
- **Line 1** is the only line the model reads. If it does not say *when* to use the tool, the model has to guess.
- **Line 2** can be any dish you like. The model puts it into its own words.
- **Line 3** does two things: `tool(...)` wraps the function, and `append` puts it at the end of the list.
""")),
        md("The tools have changed, so we hire the waiter again with the new list."),
        code("""
if finished(3, 4):
    waiter = hire_waiter()
    ask(waiter, "What do you recommend today?")
"""),
        md("""
### A whole visit

So far every customer said one sentence. A real visit is a conversation. `visit` sends the messages one after the other and keeps the old ones in the list. This list is the **memory** of the agent.
"""),
        code("""
orders.clear()                                   # a clean start for the kitchen

if finished(3):
    visit(waiter, ["Hello, a table for 2, please.",
                   "What can we eat?",
                   "We take 2 momo.",
                   "And 1 tea, please.",
                   "We want to pay."])
    print("Orders in the kitchen:", orders)
"""),
        md("""
**TODO, check the bill yourself:** 2 momo and 1 tea, with the prices in `MENU`. The model did not calculate it. `get_bill` did.

**TODO, if you have time:** change the messages. Try one sentence with two wishes ("Two thukpa and one tea, please"), or a Nepali word, and look at the tickets.
"""),
        md("""
---
## Part 3: The learning waiter (55–83 min)

The food is ready, and somebody must carry it. The third waiter is a robot on wheels. You write no rules for it, and it has never read a book. It gets **points**, tries things and remembers what paid off. This is **reinforcement learning**.
"""),
        art("4_reward", "The robot sends an action, go right, to the restaurant. The restaurant answers with a reward, minus 1, and a new state, square 12. In Gymnasium this is one line: new_state, reward, ended = env.step(action). The points: plus 20 for reaching the table, minus 10 for slipping in a puddle, minus 1 for every other step."),
        md("""
### The world

**Gymnasium** is the open-source standard for worlds in which agents learn. One of its classics is *FrozenLake*: walk over the ice and do not fall into a hole. We give it our own map. `S` is the start, `F` is free floor, `H` is a hole (our puddle) and `G` is the goal (our table).
"""),
        code("""
FLOOR = ["SFFFF",
         "FHFHF",
         "FFFHF",
         "HFFFF",
         "FFHFG"]


def new_restaurant(table=20, puddle=-10, step=-1):
    return gym.make("FrozenLake-v1", desc=FLOOR, is_slippery=False,   # the robot always goes where it wants
                    reward_schedule=(table, puddle, step))            # points for the goal, a hole, any other step


env = new_restaurant()
show_floor()
"""),
        md("""
### One step by hand

A world in Gymnasium has two commands. `reset()` puts the robot back to the start. `step(action)` makes one move and tells you what happened. The actions are numbers: **0 left, 1 down, 2 right, 3 up**.
"""),
        code("""
state, info = env.reset()
print("The robot starts on square", state)

new_state, reward, ended, cut, info = env.step(2)      # 2 means right
print("new square:", new_state)
print("points:    ", reward)
print("over?      ", ended)                            # True at the table or in a puddle

# TODO (1 min): make a second move. Write print(env.step(1)) below this line and run the cell again.
"""),
        md("""
**TODO, look at your second move.** The first number is the new square, the second number is the points. Where is the robot now, and what happened? (`cut` becomes `True` when the robot has walked 100 steps and the world stops the try.)

### What the robot remembers

The robot keeps one number for every square and every move: **its guess of how many points will follow.** We call the table `Q`. It has 25 rows for the squares and 4 columns for the moves. At the start all guesses are 0.
"""),
        code("""
Q = np.zeros((25, 4))        # 25 squares, 4 moves, every guess is 0

print("guesses on square 0:", Q[0], "  left, down, right, up")
"""),
        md("""
### Task 5: Choose a move

Most of the time the robot takes the move with the highest guess. But if it *only* did that, it could miss a better way that it has never tried. So sometimes it is curious and tries any move.

| Line | In words | Pieces you need |
|---|---|---|
| 1 | A random number: 0, 1, 2 or 3. | `random.randrange(4)` |
| 2 | Which move has the highest guess on this square? | `np.argmax(...)`, `Q[state]` |

`np.argmax([5, 9, 2, 1])` is `1`, because the biggest number stands at position 1.

> **TODO, Task 5.** Write lines 1 and 2 in the next cell.
>
> **Done when** the check shows **Done** for Task 5.
"""),
        code(TASKS[5][0]),
        md(fold("Hint", "`Q[state]` is the row with the four guesses for this square. You want the *position* of the biggest one, not the biggest number itself.") + "\n\n" + solution(5, """
- **Line 1** is the *problem generator* from the lecture: it makes the robot try something new.
- **Line 2** is the *performance element*: it uses what the robot knows. If two moves have the same guess, `argmax` takes the first one.
""")),
        md("Let the robot walk without any knowledge. It is 100% curious, so every move is random.\n\n**TODO, run** the cell a few times. Does the robot ever reach the table?"),
        code("""
if finished(5):
    watch(Q, curiosity=1.0, title="A robot that knows nothing")
"""),
        md("""
### Task 6: Learn from a surprise

The robot made a guess, then it moved, and now it knows more. If the result is better than the guess, the guess goes up. If it is worse, the guess goes down.
"""),
        art("5_surprise", "Its guess was 4. What it got is worth 8: the reward minus 1 plus 0.9 times 10, the best guess of the next square. Line 1: the surprise is what it got minus the guess, 8 minus 4, so 4. Line 2: the new guess is the guess plus 0.5 times the surprise, 4 plus 2, so 6. Below: after 1, 3 and 12 deliveries the value travels back from the table, one square per delivery."),
        md("""
| Line | In words | Pieces you need |
|---|---|---|
| given | What it got: the points of this step, plus 0.9 times the best guess on the new square. | |
| 1 | The surprise is the difference between what it got and what it guessed. | `got`, `guess` |
| 2 | The new guess is the old guess plus half of the surprise. | `guess`, `0.5`, `surprise` |

> **TODO, Task 6.** Write lines 1 and 2 in the next cell. The picture has both sums.
>
> **Done when** the check shows **Done** for Task 6. It uses the numbers of the picture: guess 4, got 8, new guess 6.
"""),
        code(TASKS[6][0]),
        md(fold("Hint", "Use the numbers of the picture: guess 4, got 8. The surprise must be +4, not −4. Then half of it is added to the guess: 6.") + "\n\n" + solution(6, """
- **Line 1** is positive when the result was better than expected, and negative when it was worse.
- **Line 2** believes only half of the surprise, because one try can be luck. The number 0.5 is the *learning rate* α.
- The 0.9 in the given line is the *discount* γ: points that come later count a little less.

Together this is the rule from the lecture, called **Q-learning**: `Q(s,a) ← Q(s,a) + α [ r + γ·max Q(s′,·) − Q(s,a) ]`
""")),
        md("""
### Training: 300 tries

Here your two functions work together. Read the loop, it is the same one as in Part 1: sense, decide, act. One line is new: **learn**.
"""),
        code("""
def train(tries=300, curiosity=0.2):
    Q = np.zeros((25, 4))                                           # it starts with no knowledge
    history, delivered = [], []

    for _ in range(tries):
        state, info = env.reset()                                   # back to the kitchen
        over = False
        while not over:
            action = choose(Q, state, curiosity)                    # DECIDE  (your Task 5)
            new_state, reward, ended, cut, info = env.step(action)  # ACT, and SENSE the result
            learn(Q, state, action, reward, new_state)              # LEARN   (your Task 6)
            state = new_state
            over = ended or cut                                     # the table, a puddle, or 100 steps

        history.append(Q.copy())                                    # a photo of all guesses after this try
        delivered.append(state == 24)                               # did it end at the table?

    return Q, history, delivered


if finished(5, 6):
    Q, history, delivered = train()
    show_learning(history, delivered)
"""),
        md("""
**TODO, read the pictures (2 min).** A dark square means: from here the robot expects many points. Where does the colour start, and in which direction does it grow? Why does the robot still fail sometimes, even after 300 tries?

""" + fold("Answer", """
The colour starts at the table, because that is where the big points are. Then it grows back towards the kitchen: each square learns from its neighbour.

It still fails because it stays 20% curious. One random move next to a puddle is enough. Without curiosity it uses only its best moves, as you see in the next cell.
""")),
        code("""
if finished(5, 6):
    watch(Q, curiosity=0, title="The trained robot")
"""),
        md("""
Nobody told the robot where the table is, what a puddle is, or that 8 moves is the shortest way.

### Be careful what you reward

The manager says: *"The robot is too slow! Every step must cost 6 points, then it will hurry."*

**TODO, predict.** What will the robot do? Then run the cell.
"""),
        code("""
env = new_restaurant(step=-6)

if finished(5, 6):
    Q_fast, history_fast, delivered_fast = train()
    watch(Q_fast, title="Every step costs 6 points")
"""),
        md("""
**Is the robot broken?** Add up the points of both plans:

- walk to the table: 7 steps that cost 6 points each, then +20
- jump into the nearest puddle: 1 step for −6, then −10

> **TODO, repair the points.** Keep `step=-6`, because the manager wants it. Add **one more setting** in `new_restaurant(...)`, for the table or for the puddle, so that the robot delivers again.
>
> **Done when** the picture says *Delivered*. If it does not, try a bigger number.
"""),
        code(TASKS["repair"][0].strip("\n") + """

if finished(5, 6):
    Q_fixed, history_fixed, delivered_fixed = train()
    watch(Q_fixed, title="Your new points")
"""),
        md(fold("One solution", """
```python
env = new_restaurant(step=-6, puddle=-50)
```

Walking to the table gives 7 × (−6) + 20 = **−22** points. The puddle gave −6 − 10 = **−16**, so jumping was the better plan. The robot was right for the points we chose. Our points were wrong.

With −50 for a puddle, jumping costs −56, and walking is better again. A much bigger prize for the table works too. In the lecture we said it like this: **the agent does what the performance measure says, not what you meant.**
""")),
        md("""
---
## Finish (83–90 min)

### Three waiters, side by side

| | Rule waiter | Language waiter | Learning waiter |
|---|---|---|---|
| Built with | plain Python | LangChain and a Hugging Face model | Gymnasium and Q-learning |
| Where its knowledge comes from | your rules | text that the model was trained on, and your docstrings | points from its own tries |
| You decide | every rule | the tools and the job | the points |
| It fails when | a customer uses other words | it writes something that only sounds right | the points say something else than you meant |

### Three questions

**TODO, write.** Double-click this cell and answer each question in one or two sentences.

1. A lift has three buttons. Which of the three waiters would you use as a model for its controller, and why?

   *Your answer:*

2. The language waiter may give a discount of up to 10%. Where do you put this limit: in the prompt or in the Python code of a tool? Why?

   *Your answer:*

3. A food-delivery company gives riders points only for speed. What could go wrong, and which points would you add?

   *Your answer:*

""" + fold("Ideas for the answers", """
1. The rule waiter. The inputs are few and known, and a lift must never surprise anybody.
2. In the code of the tool. The prompt is a request, and the model can ignore it. The code cannot be talked into something else.
3. Riders may drive dangerously, drop the food or deliver to the wrong door, because the points do not mention it. Points for a safe ride, for food in good condition and for a happy customer would help.
""")),
        md("**Your report.** Run the next cell. A task that says *open* still has a TODO: go back to it, or run its cell again."),
        code("report(my_name)"),
        md("""
**TODO, hand in:** File → Download → Download .ipynb, then submit the file with your answers.

---
## Bonus: Let two agents work together

The language waiter understands the guest. The learning waiter knows the way. Give the first one a tool that sends the second one.

| Line | In words | Pieces you need |
|---|---|---|
| 1 | For the model: what does the tool do, and when should it be used? | think of a guest who asks where the food is |
| 2 | For the customer: a sentence with the number of moves. | `f"... {len(states) - 1} moves."` |

> **TODO, Bonus.** Write lines 1 and 2 in the next cell. **Done when** the check shows **Done** and the waiter sends the robot.
"""),
        code("env = new_restaurant()                           # the normal points again\n\n" + TASKS["bonus"][0].strip("\n")),
        md(solution("bonus", """
- **Line 1** is again the only thing the language model sees. It does not know that a second agent stands behind this tool.
- **Line 2** counts the moves. `states` also holds the kitchen, so there is one square more than there are moves.

One agent uses another agent as a tool. Many larger systems are built in exactly this way.
""")),
        md("""
**Where to go from here**

- [LangChain documentation](https://docs.langchain.com): agents, tools and memory
- [Gymnasium documentation](https://gymnasium.farama.org): more worlds, for example CartPole and Taxi
- [The model of this lab on Hugging Face](https://huggingface.co/LiquidAI/LFM2.5-350M)
"""),
    ]


def build(solved=False):
    notebook = nbf.v4.new_notebook()
    answers = {student.strip("\n"): answer.strip("\n") for student, answer in TASKS.values()}
    for i, (kind, text, *meta) in enumerate(cells()):
        if kind == "markdown":
            cell = nbf.v4.new_markdown_cell(text)
        else:
            if solved:
                for student, answer in answers.items():
                    text = text.replace(student, answer)
            cell = nbf.v4.new_code_cell(text)
            cell.metadata.update(meta[0])
        cell.id = f"lab04-{i:02d}"
        notebook.cells.append(cell)
    notebook.metadata = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python"},
        "colab": {"name": LAB_PATH.name, "provenance": [], "toc_visible": True},
        "course": {"code": "CMP 342", "chapter": 2},
    }
    nbf.validate(notebook)
    return notebook


def chapter_2_colab_lab():
    notebook = build()
    LAB_PATH.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(notebook, LAB_PATH)
    TOOLS_PATH.write_text((ASSETS / "helpers.py").read_text(encoding="utf-8"), encoding="utf-8")
    print(f"Created: {TOOLS_PATH} ({TOOLS_PATH.stat().st_size // 1024} KB)")
    print(f"Created: {LAB_PATH} ({len(notebook.cells)} cells, {LAB_PATH.stat().st_size // 1024} KB)")
    return LAB_PATH


if __name__ == "__main__":
    chapter_2_colab_lab()
