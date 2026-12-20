"""Depth reading for Chapter 1: Introduction to Artificial Intelligence. See depth_reading/__init__.py for the markup."""

READING = {
"Introduction to Artificial Intelligence": """
Chapter 1 answers three questions that the rest of the course builds on: what do we mean by intelligence and by AI, which different goals have AI researchers pursued, and how should we judge an AI system that someone claims is "intelligent"? It is a short chapter (4 of the 45 lecture hours), but its vocabulary returns in every later chapter.

## What you should take away
- A working definition of AI as a field of **methods**, not a single product.
- The **four approaches** to AI (acting humanly, thinking humanly, thinking rationally, acting rationally) and why this course mostly follows the last one.
- Where AI comes from: the disciplines it borrows from and the history of booms and "winters".
- How to weigh **benefits and risks** and how to evaluate a claim about an AI system with evidence.

## How the chapter connects to the course
Chapter 2 turns "acting rationally" into the idea of a **rational agent** with a performance measure. Chapters 3–5 are symbolic methods (search, logic, expert systems); Chapters 6–7 learn from data (neural networks, deep learning). Chapter 1 gives you the lens to compare all of them: what task does the method solve, and how do we know that it works?

> Remember: In the exam, Chapter 1 questions are usually definitions and comparisons (approaches to AI, Turing test, types of intelligence, applications, ethics). Learn to give a definition, a short explanation and one concrete example for each.

?? Why does this course start with definitions and evaluation instead of going straight to algorithms? || Because every later method is judged against a task and a measure of success. Without a clear idea of what "intelligent" or "successful" means for a task, you cannot tell whether an algorithm actually helps.
""",

"Lab kickoff • AI approaches and responsible-use case study": """
The Chapter 1 tutorial is an analysis activity, not a programming lab. Your team takes one everyday AI application and looks at it through two lenses: the four approaches to AI, and the people it affects.

## Choosing the system
Pick something your team can describe from experience or public documentation: a navigation app, a video or shopping recommender, a spam filter, a chatbot on a service website, a face-unlock feature. Before analysing it, write down:
- **Task:** what problem does it solve?
- **Users:** who uses it, and who is affected without using it?
- **Inputs and outputs:** what does it observe, and what does it produce or do?
- **Success measure:** how would its owner say it is working (e.g. arrival time, click rate, spam caught)?

## Facts versus assumptions
You rarely know how a commercial system works inside. Mark each statement as **verified** (from documentation or a source you can cite) or **assumed** (your reasonable guess). An analysis that mixes the two without saying so cannot be checked.

## The two lenses
1. **Four approaches:** which questions does each approach raise about the system? Does it try to behave like a person (acting humanly)? Is it built to choose the best action for a goal (acting rationally)? The approaches are lenses for asking questions, not labels stuck on products.
2. **Stakeholder impact:** name one real benefit and one plausible failure involving work, privacy, security, access or fairness, then propose a safeguard and say how you would test whether it helps.

> Example: A navigation app. Task: choose a route. Success measure: travel time. Benefit: less time in traffic. Failure: it sends heavy traffic through a quiet residential street. Safeguard: avoid residential roads unless the saving is large; check by comparing traffic counts on those roads before and after.

?? Why must the success measure be written down before the analysis starts? || Because "the system works" only means something relative to a measure. Different measures (fastest route vs. safest route) can make the same system look good or bad.
""",

"Lab deliverables & quality checks": """
The tutorial is assessed on the quality of the reasoning, not on how impressive the chosen system is. A modest system analysed carefully earns more than a famous one described vaguely.

## What to hand in
- **System and stakeholder map (one page):** the task, users, affected groups, inputs, outputs and the performance measure, ideally as a small diagram.
- **Four-approach comparison:** a short table with one row per approach and what that lens reveals about the system.
- **Risk / benefit table:** at least one benefit, one failure mode, one safeguard and how you would check the safeguard.
- **Two-minute report:** your evidence, the assumptions you made, and one open question you could not answer.

## The quality checks, explained
1. **Reproducible:** could another team follow your reasoning and reach the same table from the same sources?
2. **Normal and edge cases:** did you consider what happens in unusual situations (a new road, a user with a rare accent, an unusual email)?
3. **Sources and limits stated:** are citations, assumptions and data-handling choices written down?
4. **Conclusion matches evidence:** does the conclusion admit failures and uncertainty, instead of claiming more than the evidence shows?

> Mistake: Listing only benefits. A risk section that says "no major risks" almost always means the analysis stopped too early.

?? Your team claims "the recommender is fair". Which kind of evidence would make that claim checkable? || A stated fairness criterion (e.g. similar recommendation quality across user groups), the groups compared, the data or test cases used, and the measured results, including where it did worse.
""",

"Chapter outcomes": """
These are the outcomes for Chapter 1 in the language of the syllabus. Turned into plain study goals, by the end of the chapter you should be able to:

1. **Explain** what intelligence and AI mean, and describe the four approaches to AI with an example of each.
2. **Connect** the chapter to the rest of the course: why later chapters treat AI as building rational agents, and why both symbolic methods and learning methods are covered.
3. **Apply** the ideas in the tutorial: analyse a real application, state its task and performance measure, and report evidence that someone else could check.
4. **Evaluate** a claim about an AI system: its assumptions, edge cases, limitations and effects on people.

## How these outcomes are examined
Typical Pokhara University questions for this chapter ask you to define AI and intelligence, explain the four approaches (often with the Turing test), list components or types of intelligence, discuss applications, or write about the ethics and risks of AI. A good long answer has a definition, a structured explanation (a table or numbered points), an example from real life, and a short conclusion.

?? Which outcome is the tutorial designed to practise most directly? || Applying and evaluating: analysing a real system with a stated performance measure, evidence and risks, rather than only recalling definitions.
""",

"Intelligence and AI": """
**Intelligence** is not one ability but a collection of them. **Artificial intelligence** is the field that builds computer systems able to perform tasks that we associate with intelligent behaviour.

## Components of intelligence
intelligence :: the ability to perceive, learn, reason, use language and act purposefully to achieve goals in a changing environment
perception :: turning raw sensor data (images, sound, text) into a description of the situation
learning :: improving performance on a task from experience or data
reasoning :: drawing new conclusions from what is known (deduction, induction, abduction)
problem solving :: finding a sequence of actions that reaches a goal
language understanding :: interpreting and producing human language

Psychologists also speak of **types** of intelligence (linguistic, logical-mathematical, spatial, interpersonal and others). For AI the useful point is the same: a system can be excellent at one capability and absent in another. A chess engine reasons superbly about chess and perceives nothing.

## Defining AI
A practical definition: AI is the study and design of systems that **perceive their environment and take actions that maximise their chance of achieving their goals**. This connects directly to the agent view of Chapter 2. Other definitions stress imitating human thinking or behaviour; the next slide shows how these views differ.

## Useful without being human-like
A spam filter does not understand email the way a person does, yet it is useful because it performs a defined task well. So the first question about any system is not "is it really intelligent?" but **"what task, measured how?"**

> Mistake: Treating a confident or fluent output as proof of intelligence. Fluency is one capability; correctness on a defined task is what must be measured.

## Capability claims versus evidence
"Our system understands customers" is a **claim**. "On 2,000 real support emails from last year, it routed 91% to the correct department, versus 78% for the old keyword rules" is **evidence**: a task, a test set, a baseline and a number.

?? A company says its app "thinks like a doctor". Rewrite this as a claim that could be tested. || For example: "On a set of N labelled X-ray images not used in training, the app flags pneumonia with sensitivity S and specificity P, compared with the radiologists' reports as reference." It names a task, test data, a reference and measures.
""",

"Four approaches to AI": """
Researchers have defined AI along two questions. Do we care about **thinking** or about **behaviour**? And do we measure success against **humans** or against an ideal of **rationality** (doing the right thing given what is known)? The two questions give four approaches.

## The four approaches
1. **Acting humanly (the Turing test approach).** A system is intelligent if its behaviour cannot be told apart from a human's. In Turing's imitation game (1950), a judge chats in text with a person and a machine; if the judge cannot reliably tell which is which, the machine passes. Passing needs natural-language processing, knowledge representation, automated reasoning and machine learning (the "total" Turing test adds vision and robotics).
2. **Thinking humanly (cognitive modelling).** Build programs whose internal steps match how people think, and test them against evidence from psychology and brain studies. Example: the General Problem Solver (GPS) compared its reasoning traces with human ones. This is the goal of cognitive science.
3. **Thinking rationally (laws of thought).** Use formal logic to derive correct conclusions from correct premises, as in Aristotle's syllogisms: "Socrates is a man; all men are mortal; therefore Socrates is mortal." Logic programming (Prolog) and theorem provers follow this path. Difficulties: real knowledge is uncertain and informal, and proving things can be very slow.
4. **Acting rationally (the rational agent approach).** Build agents that choose the action expected to achieve the best outcome, given their percepts and knowledge. Correct reasoning is one tool, but sometimes a quick reflex is more rational than slow deliberation (pulling your hand from a hot stove).

## Why this course follows the rational agent approach
It is more general than "thinking rationally" (it allows uncertainty and reflexes) and easier to test than the human-based approaches: rationality is defined by a **performance measure**, which we can state and measure. Chapter 2 develops this.

> Example: A self-driving car is best described as acting rationally: it must reach the destination safely and legally, which is a measurable goal. Whether it drives "like a human" matters less than whether it drives well.

## Answering the classic exam question
Draw a 2 × 2 table: rows thought / behaviour, columns human / rational, one approach in each cell with its key idea and one example. Then explain the Turing test under acting humanly, and finish with why acting rationally is the dominant view today.

?? Why is "acting rationally" more general than "thinking rationally"? || Because correct logical inference is only one way to act well. A rational agent may also act under uncertainty, use learned rules or react by reflex when there is no time to reason, which pure logical thought does not cover.
""",

"Foundations and history": """
AI did not start from nothing in computer science. It borrowed its central questions and tools from older disciplines, and its history alternates between excitement and disappointment.

## Foundations: what each discipline contributed
- **Philosophy:** can formal rules lead to valid conclusions? Where does knowledge come from, and how does it lead to action? (Aristotle's logic, rationalism and empiricism.)
- **Mathematics:** formal logic, computation and its limits (what can be computed at all), and probability for reasoning under uncertainty.
- **Economics:** decision theory and utility: how to choose when outcomes are uncertain; game theory for several agents.
- **Neuroscience:** how the brain processes information; the inspiration for artificial neural networks.
- **Psychology:** how people perceive, think and learn; cognitive science.
- **Computer engineering:** fast, cheap computers and GPUs that make the methods practical.
- **Control theory and cybernetics:** systems that act to keep an objective on track using feedback.
- **Linguistics:** how language relates to thought; the basis for natural-language processing.

## A short history
1. **Early ideas (1943–1955):** McCulloch and Pitts describe artificial neurons (1943); Turing proposes the imitation game (1950).
2. **Birth of AI (1956):** the Dartmouth workshop gives the field its name.
3. **Early enthusiasm (1950s–1960s):** programs that prove theorems, play checkers and solve puzzles; very optimistic predictions.
4. **First "AI winter" (1970s):** methods that worked on toy problems failed to scale; funding was cut.
5. **Expert systems (1980s):** rule-based systems capture specialist knowledge (Chapter 5); a commercial boom, then a second winter late in the decade when they proved costly to build and maintain.
6. **Probability and machine learning (1990s–2000s):** Bayesian networks, statistical learning, large datasets.
7. **Deep learning (2010s–):** large neural networks trained on GPUs transform vision, speech and language (Chapters 6–7), followed by large language models.

> Remember: Each boom over-promised and each winter followed when results did not match the claims. This is why the course insists on judging claims by evidence on a defined task.

## Different methods, different needs
Symbolic methods need knowledge written by people and are easy to explain. Learning methods need data and computing power and are harder to explain. Neither is "better" in general; the right choice depends on the task.

?? Name the two "AI winters" and one cause of each. || The first (1970s): early methods did not scale beyond toy problems. The second (late 1980s–early 1990s): expert systems were expensive to build and maintain and brittle outside their narrow domain.
""",

"Benefits, risks and society": """
AI systems act in the real world, so their effects reach people who never chose to use them. A responsible engineer looks at both sides and asks who carries the risk.

## Potential benefits
- **Assistance:** tools that help people do skilled work faster (code completion, translation, medical image triage).
- **Consistency:** the same input always gets the same careful check, without fatigue.
- **Access:** services in more languages, at any hour, for people far from experts.
- **Automation of repetitive work:** sorting, routing and checking tasks done at scale.

## Risks
- **Errors:** a wrong answer delivered confidently, often in rare cases that testing missed.
- **Bias:** worse performance for some groups when the training data under-represents them.
- **Privacy loss:** collecting or revealing personal data, or inferring sensitive facts.
- **Security threats:** manipulated inputs, data leaks, or AI used for attacks such as phishing.
- **Over-reliance:** people stop checking the system's output ("automation bias").
- **Unequal effects on work:** some jobs change or disappear faster than others.

## Governance: who answers when it goes wrong?
Governance means deciding in advance: **who is responsible** for the system's decisions, **what is monitored** after deployment, and **how a person can contest** a decision that affects them (a loan refusal, a rejected application). Consequential decisions need a human who can review and override.

## Intended use and misuse
Assess both. A face-recognition feature built to unlock a phone can be misused for tracking people. List the **affected groups**, not only the owners and users: people in the photos, workers whose tasks change, communities where the system is deployed.

> Try: For a school's AI essay grader, name one benefit, one risk, the affected groups, and one safeguard.

?? What is "automation bias", and what safeguard reduces it? || The tendency of people to accept a system's output without checking it. Safeguards include requiring human review of consequential decisions, showing the system's confidence or reasons, and auditing a sample of decisions regularly.
""",

"Worked discussion: evaluate an AI claim": """
This slide practises the most useful skill of the chapter: turning a vague claim into questions that evidence can answer.

## The claim
"The system is intelligent because it gives a convincing answer." Convincing is about how the answer **sounds**; it says nothing about whether it is **right**, **reliable** or **useful**.

## Four questions that expose the missing evidence
1. **Which task and environment?** Answering trivia, giving medical advice and writing code are different tasks with different costs of error.
2. **Compared with what baseline?** A human expert, the previous system, a simple rule? Without a baseline, "92% correct" has no meaning.
3. **On which test cases?** Are they representative of real use, including hard and unusual cases, and were they unseen during development?
4. **What does a failure cost?** A wrong film recommendation is cheap; a wrong drug dose is not. High failure costs demand more evidence and human review.

## Separate the qualities
Fluency or appearance :: how polished the output sounds
Correctness :: whether the output is actually true or right for the task
Robustness :: whether it stays correct when inputs change slightly or are unusual
Safety :: whether failures can cause harm, and how they are contained
Usefulness :: whether it helps the intended user do the real task better

> Example: A chatbot answers a student's question about exam rules in fluent, confident language, but quotes a rule that does not exist. It scores high on fluency and zero on correctness.

## What would change your mind?
Good reasoning states in advance which evidence would change the conclusion: "If it answers at least 95% of 200 real student questions correctly, checked against the official regulations, and refers the rest to a person, I would accept it for first-line help."

?? Why is a baseline necessary when evaluating an AI system? || Because a score has no meaning on its own. A 90% accurate system is impressive if the previous method reached 60%, and useless if a one-line rule already reaches 95%.
""",

"Real-world applications": """
Each application below works by solving a defined task, and each has its own way of failing. Learning to name both is the habit this chapter is building.

## Four applications, task and evaluation
1. **Navigation:** finds a route in a road network using current traffic. The "best" route depends on the goal: fastest, shortest, cheapest or safest. Search algorithms (Chapter 3) are the core. Failure: outdated map data or a goal that ignores safety.
2. **Spam filtering:** classifies email using patterns learned from labelled messages (Chapter 6). Two kinds of error: spam that gets through (false negative) and real mail hidden as spam (false positive). The second is often worse, because the user never sees it.
3. **Medical image analysis:** flags scans that may show disease so that clinicians look at them first. It must be validated on data from the hospital where it will be used, and a professional makes the final decision.
4. **Speech recognition and translation:** support communication across languages, but accuracy varies with language, accent, noise and topic. Nepali and other lower-resource languages often get less accurate results than English.

## Other common examples for exam answers
- Recommendation systems (shopping, video, music).
- Game playing (chess, Go) with search and learning.
- Robotics and self-driving vehicles.
- Expert systems for diagnosis and help desks (Chapter 5).
- Fraud detection in banking; face recognition; virtual assistants and chatbots.

> Remember: For an exam answer on applications, give each application one line on **what task** it performs, one on **which AI technique** it uses, and one on **a limitation**. That structure turns a list into an explanation.

?? For a spam filter, which error is usually more costly, and why? || A false positive (a real email marked as spam), because the user may never see an important message, while a missed spam message is only a small annoyance.
""",

"Follow-up • Apply and evaluate": """
This short activity repeats the chapter's method on a system of your choice. Do it after the lecture or before the tutorial; it takes about 20 minutes.

## Steps
1. **Define the system:** task, intended users, inputs and outputs, in one or two sentences each.
2. **Choose a baseline:** what would people do without the AI (a human, a simple rule, the previous version)?
3. **Choose one measurable success criterion:** a number you could actually compute, such as average travel time or the share of correctly routed tickets.
4. **Describe one meaningful failure:** a situation where the system goes wrong in a way that matters.
5. **Identify one affected group, one risk and one safeguard,** such as a human-review step for uncertain cases.

> Example: A university chatbot for admission questions. Users: applicants. Baseline: the admission office answering emails. Success: share of questions answered correctly according to the official notice, checked on 100 real questions. Failure: it gives an outdated fee or deadline. Affected group: applicants who rely on it at night. Safeguard: show the source document with every answer and send uncertain questions to staff.

?? Why should the success criterion be "measurable"? || So that two people can compute it and get the same result. "Users like it" cannot be checked; "average rating of 4 or more from 200 survey responses" can.
""",

"Interactive lens • Four approaches to AI": """
This interactive slide lets you look at the same application through each of the four approaches. Choose a lens and read the questions it raises. The point is that the approaches are **ways of asking questions**, not boxes that a product belongs to.

## The question each lens asks
- **Acting humanly:** does the behaviour look like a person's? Would a user notice they are dealing with a machine? Is imitating a person even desirable here?
- **Thinking humanly:** does it reach its answers in a way similar to how people reason? Can we compare its steps with human reasoning?
- **Thinking rationally:** are its conclusions logically justified by its knowledge? Can it show the chain of reasoning?
- **Acting rationally:** does it choose the action that best achieves its goal, given what it observes? What is its performance measure?

> Example: A customer-service chatbot. Acting humanly: does it sound natural, and should it say that it is a bot? Thinking rationally: does it apply the refund policy correctly? Acting rationally: does it resolve the customer's problem quickly, and when does it hand over to a person?

## Why several lenses help
Each lens reveals different risks. A chatbot that acts very humanly may mislead users into trusting it too much; one that only acts rationally for the company's goal may frustrate customers. Using all four makes an analysis more complete.

?? Which lens would you use to judge whether a medical diagnosis assistant follows the clinical guidelines correctly? || Thinking rationally: whether its conclusions follow correctly from the guidelines and the patient data, with a reasoning chain that can be checked.
""",

"Board example • PEAS for a campus delivery robot": """
This board example previews Chapter 2. **PEAS** is a checklist for specifying the task of any agent before designing it.

## The four letters
Performance measure :: the criteria that define success, decided by the designer
Environment :: everything the agent operates in and interacts with
Actuators :: the means by which the agent acts on the environment
Sensors :: the means by which the agent observes the environment

## The campus delivery robot
- **Performance:** deliver the correct book to the correct room, avoid collisions, arrive within a useful time, conserve battery. Note the trade-off: the fastest route may be crowded and less safe.
- **Environment:** hallways, rooms, doors, people, obstacles, the charging point.
- **Actuators:** drive wheels, stopping and turning, a display or sound to notify the recipient.
- **Sensors:** position estimate, proximity sensors, camera or depth sensor, battery level.

## Classifying the environment
- **Partially observable:** it cannot see around corners or behind closed doors.
- **Sequential:** each move affects the next situation.
- **Dynamic:** people move while the robot is deciding.
- **Multi-agent:** other people (and robots) share the hallway.
Chapter 2 explains each property in detail.

## Software agents have PEAS too
A software agent, such as a build-failure triage bot, "senses" logs, test results and code changes, and "acts" by labelling, commenting or opening tickets. Its environment is the software system and the team.

> Mistake: Writing the goal instead of a performance measure. "Deliver books" is a goal; "share of deliveries to the correct room within 10 minutes, with zero collisions" is a measure.

?? Give the PEAS of an automated spam filter. || P: share of spam caught and share of real mail delivered (few false positives). E: the user's mailbox and incoming email. A: move to spam folder, deliver, flag. S: the message text, sender, headers and links.
""",

"Review & discussion": """
Use these questions to check your understanding of the whole chapter. Try to answer each in five or six sentences before looking at the hints.

## The questions and what a good answer contains
1. **How do the four approaches differ?** Name both dimensions (thinking vs. acting, human vs. rational), describe each approach with an example, and show one system analysed with two approaches (a chatbot: acting humanly in its style, acting rationally in solving the customer's problem).
2. **Why is a performance measure needed before calling a system successful?** Because success is only defined relative to a goal; without a measure, any result can be called a success, and two systems cannot be compared.
3. **One benefit and one risk, and who is affected?** Pick a specific application. Name the users and also people affected without using it.
4. **Which governance or human-review measure could reduce a specific risk?** Link the safeguard to the risk: a human reviews every refused loan application; uncertain medical cases go to a doctor; an appeal process for automated decisions.

> Try: Answer question 1 as a 10-mark exam answer: definition of AI, the 2 × 2 table, a paragraph per approach including the Turing test, and a conclusion on why the rational agent approach dominates.

?? Is a system that passes the Turing test necessarily useful? || No. Passing shows that its conversation is human-like, not that its answers are correct or that it solves any particular task well. Usefulness must be measured on the task.
""",

"Further reading": """
The syllabus defines what is examined; the readings below deepen it.

## Where to read more
- **Russell & Norvig, _Artificial Intelligence: A Modern Approach_, Chapter 1.** The four approaches, the foundations of AI and its history, in more depth than the slides. Chapter 2 of the same book is the basis for our next chapter on agents.
- **Turing, "Computing Machinery and Intelligence" (1950).** The original imitation-game paper. It is readable and anticipates many objections still raised today.
- **The course past papers and question bank** for Chapter 1, with model answers, on the course website.

## How to use the reading
Read the textbook chapter once quickly for the big picture, then again with these questions in mind: what are the four approaches, what did each discipline contribute, and why did the field go through winters? Write a one-page summary in your own words; that page is your revision sheet for the exam.

> Remember: Extensions should support the syllabus, not replace it. If a source disagrees with the slides on a definition, note both and ask in class.

?? Which textbook chapter is the main reference for the four approaches to AI? || Chapter 1 of Russell & Norvig, _Artificial Intelligence: A Modern Approach_.
""",
}
