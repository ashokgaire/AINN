# Lecturer guide: Chapter 1 tutorial, AI and society

CMP 342 Artificial Intelligence and Neural Network · BE Software Engineering, NCIT

**For the lecturer. Do not give this file to students: it contains model answers.**

| | |
|---|---|
| **Notebook** | [Tutorial_01_AI_and_Society.ipynb](../../labs/01_Introduction_to_AI/Tutorial_01_AI_and_Society.ipynb) |
| **Type and time** | discussion tutorial in teams of 3 or 4, 90 minutes |
| **Teach first** | 1.2.1 Four approaches, 1.2.4 Risks and benefits, 1.3 Ethics and society |
| **Needs** | paper and pens. One computer for each team is enough. No library |
| **Students produce** | one page for each team and a two-minute report |
| **Syllabus** | tutorial A.b, AI and society. For A.a, the evolution of AI, see [the living timeline](#the-living-timeline-20-minutes) |

How to lead a lab and how to mark: [Chapter 2 guide, section 4](../../../guides/Lecturer_Guide_Chapter_2_Labs.md#4-how-to-lead-a-lab) and [section 11](../../../guides/Lecturer_Guide_Chapter_2_Labs.md#11-marking).

---

## 1. What is in the notebook

| Cell | Content | Students do |
|---|---|---|
| Activity brief | a case and four questions | choose the case or a real system |
| `case` | the case as data: purpose, users, possible data | read it, and add what is missing |
| `approaches` | one question for each of the four approaches | answer all four |
| `review` | an **empty** risk and benefit register | fill in at least two rows |
| Submission | one page, and a reflection | write it as a team |

**Read this first.** The code only prints text. If students sit alone at a screen, this tutorial takes ten minutes and nobody learns anything. The work is the **discussion**, so plan it as a class with roles, and use the notebook as the form that each team fills in.

**The one message:** "The AI is good" is not a statement that anybody can check. Good for whom, measured how, and what happens when it is wrong?

---

## 2. Opening: what you can say

> "The college buys a program. A student types a question, and the program suggests where to get help. It works for 95 of 100 students. Is it a good system?"

Let them answer. Then:

> "The other five: one of them wrote 'I cannot go on any more', and the program sent a list of study tips. Is it still a good system? Today you learn to ask the questions that the number 95 does not answer."

---

## 3. Lesson plan

| Minute | Students do | You do |
|---|---|---|
| 0–10 | say what they think about the 95 of 100 | tell the story. Write their words on the board: *accurate, helpful, dangerous ...* |
| 10–20 | form teams, choose a system, make two lists: **facts** and **assumptions** | check that each team has at least three assumptions |
| 20–35 | four approaches: one sentence for each | stop after *acting humanly* and discuss one answer with everybody |
| 35–50 | risk and benefit register, two rows or more | ask for every safeguard: "How would you **check** that it works?" |
| 50–70 | the role debate (section 6) | lead the meeting, keep the time |
| 70–85 | two-minute report for each team | one question from another team each time. Six teams need 15 minutes |
| 85–90 | one sentence each: "I would need to know ..." | close |

**Short of time?** Give two approaches to each team and collect the answers on the board. Do not skip the debate.

---

## 4. Table for the students

Write it on the board or copy it into a text cell of the notebook.

```markdown
| | Our answer |
|---|---|
| Our system, in one sentence | |
| Who uses it? Who is affected but does not use it? | |
| Facts (with source) | |
| Assumptions | |
| Good means: (a number somebody can measure) | |
| Worst mistake it can make, and who pays for it | |
| Our safeguard, and how we check that it works | |
| One question that we cannot answer | |
```

---

## 5. Model answers for the campus-support recommender

### The four approaches

| Approach | Answer |
|---|---|
| **Acting humanly** | Compare its suggestions with those of experienced support staff for the same questions. Can a student tell which one came from a person? This says nothing about whether the suggestion **helps** |
| **Thinking humanly** | We would have to know how a counsellor understands a question, for example by asking staff to think aloud, and compare the steps. For this product it is not needed |
| **Thinking rationally** | Clear rules give clear conclusions: *the question is about a fee deadline → finance office*. This breaks when the question does not fit a rule |
| **Acting rationally** | The goal is that the student reaches the right help in time. Measure: the share of students whose problem is solved, minus a large penalty for a missed emergency. **This is the most useful view here**, and it leads to Chapter 2 |

**Common mistake:** "ChatGPT is *acting humanly*." The approaches are four ways to look at a system, not four boxes for products. Every system can be looked at in all four ways.

### The risk and benefit register

| Stakeholder | Benefit | Risk | Evidence to check | Safeguard that can be checked |
|---|---|---|---|---|
| Student in a crisis | gets help at night | gets study tips and not a person | 50 test questions written with a counsellor, also in Nepali and in mixed language | certain words go directly to a person. Check: each test question must reach a person within 5 minutes |
| All students | no queue at the office | private questions are stored and read by others | which data is saved, where, and who can open it | save no names, delete after 30 days. Check: an audit of the database every month |
| Support staff | fewer simple questions | jobs are cut, only the hard cases are left | number of cases and time for each, before and after | staff can correct the program and decide on its use. Check: a meeting after three months |
| Students who write in Nepali | same access | worse suggestions than for English questions | compare the results for both languages | do not start before both languages reach the same level |

### The four questions of the brief

1. **Task and people.** It suggests a resource for a question. Users are students and staff. Also affected: families, other students whose names appear in a question, staff whose work changes.
2. **Approaches.** All four are possible. *Acting rationally* helps most with the decision, because it needs a goal and a measure.
3. **Benefit and harm.** Help at any hour. A serious problem is handled as a simple one.
4. **Before it starts.** A test with real questions, the results for each group of students, a way to a person, a name of somebody who is responsible, and a rule for switching it off.

### The reflection

- **What evidence would change the recommendation?** For example: the emergency questions do not reach a person, or the results are much worse in one language.
- **What can accuracy not answer?** Who is harmed by the mistakes, whether people agreed to the use of their data, whether staff lose their job, and who answers for a mistake. Two systems with 95% can be very different: one fails for five random students, the other always for the same group.

---

## 6. Make it practical: the role debate (20 minutes)

The college must decide today: **start, start with conditions, or stop**. Each team gets one role. It has five minutes to prepare one demand and one question. Then the meeting takes 12 minutes, and everybody votes by hand.

| Role | Cares about |
|---|---|
| Campus chief | cost, reputation, fewer complaints |
| Student representative | quick help, no shame, no lost privacy |
| Support staff | their work, the hard cases |
| Software team (your students in five years) | what can be built, tested and maintained |
| Parent | safety of the child |
| Privacy officer | which data, for how long, who can see it |

Rule: an argument counts only if it names **a person who is affected** and **something that can be checked**. After the vote ask: "Which argument changed your mind?"

### The living timeline (20 minutes)

For tutorial A.a, *Evolution of AI*. Write each event on a card **without the year**. Each student or pair gets one card. They stand in the order they believe is right, and each says one sentence. Then you read the years and they change places.

| Year | Card | Year | Card |
|---|---|---|---|
| 1943 | a mathematical model of a neuron (McCulloch and Pitts) | 1986 | backpropagation becomes widely known |
| 1950 | Turing asks: can machines think? | 1997 | Deep Blue beats the chess world champion |
| 1956 | the workshop at Dartmouth gives the field its name | 2012 | AlexNet wins the ImageNet competition |
| 1957 | Rosenblatt's perceptron | 2016 | AlphaGo beats Lee Sedol |
| 1966 | ELIZA, a program that talks like a therapist | 2017 | the Transformer |
| 1980 | XCON, an expert system, starts work in industry | 2022 | ChatGPT |

Ask: "Where are the long gaps, and what happened there?" Expectations were too high and the money stopped, the *AI winters*. "Which of today's promises would you check twice?"

---

## 7. Questions to ask while you walk around

| Question | What you want to hear |
|---|---|
| How do you know this? | a source, or "this is an assumption". Both are fine if it is written down |
| Who is affected but never uses the system? | somebody new: family, staff, people with the same name |
| Your safeguard is "a human checks it". Which human, when, and what if there are 500 cases a day? | a person, a limit and a number |
| What would you measure in the first month? | something that shows harm, not only use |
| Who may switch it off? | a named role |

**Governance in Nepal.** Two documents that students can look up:

- the [Privacy Act, 2075 (2018)](https://lpr.adb.org/sites/default/files/resource/%5Bnid%5D/nepal-the-privacy-act-2075-2018-english.pdf) on collecting and using personal information, with rules about consent,
- the National AI Policy 2082, [approved by the Cabinet in August 2025](https://thehimalayantimes.com/kathmandu/government-endorses-national-ai-policy).

Ask: "Which of your safeguards is required by law, and which one is your own idea?" Check the current state of the rules before the class.

---

## 8. What to collect

One page for each team: the table of section 4, the four approaches, the register, sources and one open question.

| Good work | Weak work |
|---|---|
| "We assume that questions are stored. We did not find out." | states hidden details of a real product as facts |
| a safeguard with a check and a number | "It must be ethical and secure." |
| names a group that gets worse results | only advantages, or only fears |

**Close with:** "You asked all these questions without one line of code. In Chapter 2 we make one of them exact: what does *good* mean? We call it the performance measure."

**For fast teams:** use the claim from slide 9: *"The system is intelligent because it gives a convincing answer."* Write three tests that could show the opposite.
