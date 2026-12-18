"""Depth reading for Chapter 0: course orientation. See depth_reading/__init__.py for the markup."""

READING = {
"Artificial Intelligence and Neural Network": """
This first lecture gives you a map of the course and a working idea of what "artificial intelligence" means. You do not need to remember every term today. Learn to ask three questions about any AI system: what does it observe, what can it do, and how do we know that it helps?

## What we mean by artificial intelligence
There is no single definition of AI. Textbooks group the definitions along two questions. Do we want a machine that _thinks_ or one that _acts_? And do we measure it against _humans_ or against an ideal of _rational_ behaviour? In this course we mostly use the last view: an AI system is a **rational agent**. It takes in observations, chooses actions, and is judged by how well those actions achieve a goal.

This view is practical. A route planner, a spam filter, a chess program and a chatbot look very different, but each one turns inputs into decisions, and each one can be tested against a clear measure of success.

## Two families of methods
The course name has two parts, and they match two families of methods.
- **Symbolic AI** (Chapters 2–5) writes knowledge down explicitly: states, rules, logic, facts. A search algorithm or an expert system can explain every step it took.
- **Neural networks** (Chapters 6–7) learn from examples. Nobody writes the rules; the network adjusts numbers (weights) until its outputs match the data. They are strong on images, sound and text, but harder to explain.

Modern systems often combine both: a neural network recognises what is in a camera image, and a search or planning component decides what to do with it.

## How to study this course
Every chapter follows the same rhythm: an idea, a picture or simulation that shows the idea moving, a worked trace on paper, and a lab in which you write the full algorithm yourself. The depth reading under each slide (this panel) is where the details live. Read it after class, with the slide open, and try the check question at the end before you look at the answer.

> Remember: An algorithm you can trace by hand on paper is an algorithm you understand. The exam asks for traces, and the labs ask for working code; both grow from the same understanding.

?? A navigation app suggests a route. Name what it observes, what it can do, and one way to measure whether it helps. || It observes your position, the map and traffic reports; it can choose and announce a route; it can be measured by travel time, distance or how often the suggested route had to be changed.
""",

"CMP 342 at a glance": """
CMP 342 is a 3-credit course (3-1-3: three lecture hours, one tutorial hour and three practical hours per week). It has 45 lecture hours, 45 practical hours and 100 marks, split equally between internal assessment and the semester-end examination.

## What "3-1-3" means for your week
- **Lectures (3 hours):** new ideas, worked examples and short in-class checks.
- **Tutorial (1 hour):** discussion, problem solving and case studies in a smaller group.
- **Practical (3 hours):** you implement the algorithms in Python and keep a lab notebook.

The practical hours are not extra; they are where most of the understanding happens. An algorithm you have only watched is easy to forget. One you have written, debugged and seen fail on a tricky input stays with you.

## The purpose of the course
The syllabus states the purpose in one sentence: build foundations in AI, problem solving, knowledge representation and expert systems, then design and evaluate neural networks for software-engineering applications. Read it as a path:
1. Learn how to describe a problem precisely (agents, states, actions, goals).
2. Learn general methods that solve such problems (search, logic, rules).
3. Learn methods that learn from data (neural networks, deep learning).
4. Learn to judge whether a system really works, and whether it should be used.

## How instruction is organised
Lectures, discussions, readings, practical work and project work all count. Readings like this one give you the depth that a slide cannot show. The project at the end asks you to choose a problem yourself and apply what you have learned to it.

?? How many marks come from the semester-end examination, and how many from internal assessment? || 50 marks each; the course total is 100 marks.
""",

"Prerequisites • Skills that will help": """
You do not need to arrive as an AI specialist. The course introduces each idea step by step. A few general skills make the work much easier, and it is worth refreshing them early.

## Programming
All labs are in Python. You should be able to write functions, loops and conditions, and use lists, dictionaries and sets. Search algorithms use a **queue** (first in, first out), a **stack** (last in, first out) and a **priority queue** (smallest value first); in Python these are `collections.deque`, a plain list, and `heapq`. If any of these are new, practise them in the first two weeks.

## Mathematics
- **Algebra and functions:** reading a formula such as f(n) = g(n) + h(n) and evaluating it.
- **Basic probability:** what P(A), P(A | B) and P(A and B) mean. Chapter 4 builds Bayes' rule on these.
- **Vectors, matrices and derivatives:** used in Chapters 6 and 7 for neural networks. You need to understand a weighted sum and the idea of a slope, not advanced calculus.

## Reading data
Many results in this course are tables and plots: nodes expanded, loss per epoch, accuracy on test data. Get used to asking what each axis means and whether a difference is large or small.

## Attitude
The most useful skill is a scientific habit: predict what will happen, run it, and explain any difference. When an algorithm does something you did not expect, that is the moment you learn the most.

> Try: Write a ten-line Python function that takes a list of numbers and returns the smallest one without using `min`. Then do it again with `heapq`. If both feel easy, your programming is ready for Chapter 3.

?? Which Python structure gives you the item that was added first: a list used with append/pop, or `collections.deque` used with append/popleft? || `deque` with append/popleft is a queue (first in, first out). A list with append/pop is a stack (last in, first out).
""",

"What the course is designed to develop": """
The syllabus lists five general objectives. Read them as abilities you should have at the end, and use them to judge your own progress.

## The five abilities
1. **Understand the foundations of AI and neural networks.** You can explain what an agent is, what search does, how logic and probability represent knowledge, and how a network learns.
2. **Design and implement AI solutions for software-engineering problems.** You can choose a suitable method for a problem and write it, not only use a library.
3. **Use knowledge representation and expert systems in bounded domains.** "Bounded" matters: rule-based systems work well when the area of knowledge is small and well understood, such as diagnosing a printer fault.
4. **Understand neural-network architectures and training, including CNNs and RNNs.** You can explain why a convolutional network suits images and a recurrent network suits sequences, and train both.
5. **Critically evaluate ethical implications and AI's impact on society.** You can ask who benefits, who may be harmed, what data was used, and who is responsible for a decision.

## Why "design" and "evaluate" appear so often
Knowing an algorithm is not the same as using it well. A correct A* program with a bad heuristic is slow; a neural network with 99% training accuracy may fail on new data. The course therefore asks you, again and again, to _measure_: nodes expanded, path cost, test accuracy, false alarms. Good engineering is the habit of checking a claim with evidence.

?? Why does the third objective say "bounded domains" instead of simply "domains"? || Because rule-based expert systems only work where the knowledge can be written down completely as rules. In an open, changing area there are too many cases and exceptions to list.
""",

"Course outline • Seven chapters and 45 lecture hours": """
The course has seven chapters. The hours show where the weight lies: almost half of the lecture time (20 of 45 hours) goes to neural networks and deep learning, and search is the largest of the symbolic chapters.

## The story the chapters tell
- **Chapter 1, Introduction (4 h):** definitions, history and applications of AI.
- **Chapter 2, Intelligent agents (5 h):** the agent–environment loop, rationality, task environments and five kinds of agent program. This chapter gives the vocabulary for everything after it.
- **Chapter 3, Search (8 h):** how a goal-based agent finds a sequence of actions: uninformed search, informed search with heuristics, local search and game search.
- **Chapter 4, Knowledge representation and reasoning (4 h):** logic, inference, probability and Bayesian networks, frames and ontologies.
- **Chapter 5, Expert systems (4 h):** rule bases, forward and backward chaining, and how a system explains its answers.
- **Chapter 6, Artificial neural networks (12 h):** the neuron, the perceptron, multilayer networks, backpropagation, and how to train and evaluate a network properly.
- **Chapter 7, Deep learning (8 h):** convolutional networks for images and recurrent networks (LSTM, GRU) for sequences.

## How the parts connect
Chapters 2–5 represent knowledge _explicitly_: a person writes the states, rules or probabilities. Chapters 6–7 _learn_ the knowledge from data. Keep both in mind: in the final project you may well use one of each.

?? Which chapter has the most lecture hours, and what does that tell you about the course? || Chapter 6, artificial neural networks, with 12 hours. Together with deep learning (8 hours) it takes almost half of the course, so learning from data is the main focus of the second half.
""",

"What to expect • How learning happens": """
Lectures are only one part of the course. The syllabus also sets 15 tutorial hours per group (at most 24 students), divided into discussion, problem solving and case studies.

## Discussion (3 hours)
Topics: the history of AI, and AI in society, including employment, privacy and security. A good discussion uses evidence and looks at a question from several sides. "AI will take all jobs" and "AI changes nothing" are both weak claims; a strong answer names a specific task, a specific group of people and the evidence for the effect.

## Problem solving (6 hours)
You apply a search technique to a real-world problem and design a simple expert system. The skill trained here is _formulation_: turning a messy situation into states, actions, a goal and a cost. Most of the difficulty in real AI work is in this step, not in the algorithm.

## Case studies (6 hours)
You present a case study on neural-network tools and frameworks (for example PyTorch or TensorFlow) and discuss real applications in software engineering, such as code completion, bug prediction or test generation.

## How to get the most out of it
- Read the slide's depth reading after each lecture, while it is fresh.
- Try every classwork on paper before you look at the solution.
- In the labs, predict the result before you run the check.

?? In the problem-solving tutorial, what is the hardest step usually: writing the algorithm, or formulating the problem? || Usually formulating the problem: choosing what a state is, which actions exist and what the goal and costs are. A good algorithm cannot repair a bad formulation.
""",

"Prescribed practical work": """
The syllabus names five implementation activities for the 45 practical hours. Together they cover both families of methods in the course.

## The five activities
1. **Search algorithms in Python (BFS, DFS, A*).** You write the frontier, the explored set and the goal test yourself, and compare how many nodes each method expands.
2. **A rule-based expert system.** You write rules as IF–THEN pairs and an inference engine that applies them by forward or backward chaining, with an explanation of each conclusion.
3. **CNNs for image classification.** You build a convolutional network, train it, and read its loss and accuracy curves.
4. **RNNs for sequence prediction.** You train a recurrent network (and an LSTM) on ordered data and compare their memory.
5. **A neural-network tool for a software-engineering task.** For example bug detection or code optimisation. This becomes your project.

## What "implement" means here
In the labs you write the _whole_ function for each algorithm from a short specification. A check then runs your code and animates what it did, so you can see where it differs from the expected behaviour. Copying a library call is not enough; the point is to understand every line.

## The project
The project applies course knowledge to a problem that _you_ choose. Pick something small and well defined, with data or rules that you can actually get. A modest project that is measured honestly is worth more than a large one that cannot be evaluated.

?? Why do the labs ask you to write BFS yourself, when Python libraries already contain graph search? || Because writing it shows you exactly how the frontier, the explored set and the goal test interact. Then you can predict the method's cost, change it into DFS or A*, and debug it.
""",

"Assessment and student responsibilities": """
Assessment has two halves of 50 marks: internal assessment and the semester-end examination. Internal assessment is again split into theory (30 marks) and practical (20 marks).

## Internal theory (30 marks)
- Attendance and participation: 10%
- Assignments: 20%
- Presentations and quizzes: 10%
- Internal assessment (tests): 60%

## Internal practical (20 marks)
- Attendance and participation: 10%
- Lab or project report: 20%
- Practical exam or project work: 40%
- Viva: 30%

## Eligibility
To sit the semester-end examination you need at least **45% separately** in internal assessment and in practical evaluation, and at least **80% attendance**. "Separately" means a strong theory score cannot cover a weak practical score.

## What the viva tests
The viva is 30% of the practical marks. You will be asked to explain your own code: why the frontier is a queue, what happens if the heuristic overestimates, why validation loss rises. Students who wrote the code themselves find the viva easy; students who copied it do not.

> Remember: Hand in on time, keep your lab notebook up to date, and write down the numbers your programs produce. A report with real measured results is the core of a good practical mark.

?? A student has 70% in internal theory but 40% in the practical evaluation. May they sit the final exam? || No. The 45% minimum applies separately to internal assessment and to practical evaluation, so 40% in the practical part is not enough.
""",

"AI era: what is changing—and what is not": """
AI systems can now help with many more tasks than a few years ago. But whether a system is useful still depends on the task, the evidence and the people around it.

## What is changing
- **More tasks can be assisted.** Generative models draft and summarise text and code; predictive models estimate likely outcomes; integrated tools connect several steps.
- **Work is being redesigned.** Some tasks are automated, some are made faster, and new tasks appear: reviewing AI output, coordinating tools, curating data. The effect differs between occupations and organisations.

## What is not changing
- **AI output can be wrong.** A language model produces text that _sounds_ right. It can invent a reference, miss an edge case or misread a requirement.
- **Responsibility stays with people.** Someone still sets the goal, checks the evidence, protects the data and answers for the decision.

## Task, not job
A useful way to think: a job is a bundle of tasks. AI usually changes some tasks in the bundle, not the whole job. A software engineer may write less boilerplate code but spend more time on design, review and testing. Asking "which tasks change?" gives better answers than asking "which jobs disappear?".

## The link to this course
Chapter 2 calls a system _rational_ if it chooses the action with the best expected result according to a performance measure. Ask the same of AI tools: by which measure is this tool better, and what evidence shows it?

?? Give one task in software engineering that AI can speed up, and one human check that must stay. || Example: AI can draft unit tests; a person must compare them with the real requirements, run them and check that they test the right behaviour.
""",

"Careers in the AI era: more than one pathway": """
AI work is not only training models. There are at least three groups of roles, and each needs different strengths.

## Build AI systems
Software engineers, machine-learning engineers, data engineers and researchers develop, train, integrate and maintain AI systems. They need programming, data handling, mathematics, and the engineering habit of testing and monitoring.

## Apply AI in a domain
Professionals in software, health, education, agriculture, finance and other areas combine their domain knowledge with AI tools. Often the domain knowledge is the scarce part: a doctor knows which errors are dangerous; a farmer knows which crop data is reliable. Many of the most useful AI projects start from a domain problem, not from a model.

## Evaluate and govern
Product, UX, quality, policy, privacy, safety and audit roles make sure that systems work for people and meet legal and ethical obligations. They ask: does it work for every group of users? What happens when it fails? Who is accountable?

## Durable preparation
Tools change quickly; some skills last: programming and data literacy, deep knowledge of a domain, critical evaluation, clear communication, ethical judgment and the habit of continuous learning. This course trains several of them directly, especially evaluation: every lab asks you to measure your own system.

?? Why might a team building a crop-disease app need an agricultural expert even if its engineers are excellent? || Because the expert knows which diseases matter, what the images look like in real fields, and which mistakes would harm farmers. Without that knowledge the model may be accurate on the test data and still useless in practice.
""",

"Working with AI: a software-engineering story": """
This story shows a student team adding CSV upload validation to a project with help from an AI assistant. At every step the assistant contributes something, and at every step a person checks and decides.

## The four moments
1. **Frame.** The team clarifies the requirement: which columns, which types, what happens to a bad row. The assistant can suggest questions and edge cases (empty file, wrong encoding, extra columns). The team confirms the real requirement and does not paste private user data into the tool.
2. **Draft.** The team chooses the design. The assistant offers a draft of the code or tests. The team reviews the assumptions and edits or rejects what does not fit.
3. **Verify.** The team runs the project and the tests and looks at failures. The assistant can explain an error message or suggest more tests. A plausible answer is not proof; the tests are the evidence.
4. **Deliver.** The team decides what is ready to merge. The assistant can summarise the changes or draft documentation. The team owns the result and its effect on users.

## The pattern behind the story
Delegate a bounded task → inspect the suggestion → verify with evidence → make and own the decision. The same pattern applies to any AI tool, and it matches the agent loop of Chapter 2: perceive, decide, act, and check the result against the performance measure.

> Mistake: Accepting code because it runs. Code that runs can still accept invalid rows, reject valid ones, or fail on a file larger than the test file. Running is necessary; it is not sufficient.

?? In the Verify moment, what counts as evidence that the validation works? || Tests that cover valid files, each kind of invalid input and edge cases such as an empty file, all passing, plus a review of the code against the requirement.
""",

"Interactive story • Human + AI workflow": """
This interactive slide lets you step through the same small software task: Frame, Draft, Verify, Decide. At each step, notice what the AI contributes and what stays with the person.

## What to look for
- **The human role changes.** In Frame the person defines the problem; in Draft they judge a proposal; in Verify they collect evidence; in Decide they accept responsibility.
- **Accountability does not move.** It stays with the team at every step, however much of the work the tool did.

## Questions to ask at each step
- What information did the tool need, and was it safe to share?
- What could be wrong in the tool's output, and how would we notice?
- What evidence would convince a careful reviewer?

## Why this is an AI lesson, not only an ethics lesson
Every AI system in this course has a performance measure and makes mistakes at some rate. Using a system well means knowing where it is weak and putting a check there. The same thinking will return when you measure the accuracy of a neural network, or when an expert system explains which rule produced its answer.

?? Which step would you make stricter if the code handled students' private data, and how? || Frame and Verify: do not share real private data with the tool (use made-up sample data), and add tests and a review that check the data is validated and stored safely.
""",

"Board example • Tasks, AI support, and human checks": """
This board example sorts three tasks into the same three columns: the task, how AI can help, and which human check stays. Use it to tell automating a _task_ apart from replacing a whole _job_.

## The three examples
- **Software engineering, drafting test cases.** AI can suggest boundary cases or a first draft. A person compares the tests with the requirements, runs them, studies failures and owns the change.
- **Study and research, summarising a topic.** AI can organise themes or explain new terms. A person checks every claim against real sources, cites evidence and fills gaps. An AI summary may contain confident mistakes.
- **Public service, answering a routine question.** AI can find an approved answer in a bounded knowledge base. Uncertain or serious cases go to a responsible person.

## Routine versus judgment
Tasks that are routine, frequent and easy to check suit AI support. Tasks that need judgment, carry high stakes or are hard to verify need a person in the loop. Most jobs contain both kinds.

## How to judge whether the tool helps
Decide the measure _before_ you start: time saved, errors caught, complaints reduced, accuracy on a sample of real cases. Then compare with and without the tool. This is the same discipline you will use to evaluate algorithms and neural networks later in the course.

?? Add a fourth row: a hospital receptionist booking appointments. What can AI assist, and what human check should stay? || AI can suggest free slots and answer routine questions about opening hours; a person should handle urgent symptoms, unclear requests and any change that affects a patient's treatment.
""",
}
