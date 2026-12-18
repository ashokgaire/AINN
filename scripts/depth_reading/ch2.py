"""Depth reading for Chapter 2: Intelligent Agents. See depth_reading/__init__.py for the markup."""

READING = {
"Intelligent Agents": """
This chapter turns one sentence into a way of thinking: **an agent perceives its environment through sensors and acts upon it through actuators.** Almost every AI system can be described in these words, from a thermostat to a coding assistant.

## Why start with agents?
"Artificial intelligence" is a vague phrase. "Agent" is precise. Once you describe a system as an agent, you can ask exact questions about it: what does it perceive, what can it do, what is it trying to achieve, and what does it know? These questions guide the design and reveal where the system will fail.

## The five sections
1. **2.1 Agents and environments:** the perceive–act loop and the agent function.
2. **2.2 Rationality:** what it means to do the right thing, judged by a performance measure.
3. **2.3 Task environments:** describing a problem with PEAS and classifying it on seven dimensions.
4. **2.4 Structure of agents:** agent function, program and architecture, and five types of agent program.
5. **2.5 Learning agents:** how an agent improves with experience, including reinforcement learning.

## How to use this chapter
Each section has a simulation in which you change the environment, the sensors or the goal and watch the decisions change. Use them as experiments: predict first, then run, then explain the difference. The labs follow one robot through all five sections.

> Remember: The goal-based agent of section 2.4 needs to find a sequence of actions. How it does that is the topic of Chapter 3, search.

?? Describe a smartphone's autocorrect as an agent: its percepts and its actions. || Percepts: the characters you type (and the words before them). Actions: leave the word, replace it with a suggestion, or show a list of suggestions.
""",

"Meet your lecturer": """
Your lecturer works both in teaching and as a data and AI solution engineer, on data pipelines and applied machine-learning systems. That is why the course keeps linking each concept to a system that has to work in practice.

## How to get help
- Ask in class; if a question is on your mind, it is usually on other minds too.
- Use the contact details on the slide for questions after class.
- Bring your lab notebook when you ask about a lab, with the output that confused you. A concrete output is much easier to discuss than "it does not work".

## A habit worth starting now
When a system surprises you, in a lab or in daily life, write down what you expected and what happened. Practitioners learn most from these gaps between expectation and result, and the chapter is full of them: robots that get stuck, measures that reward the wrong thing, and agents that are rational but unlucky.

?? What should you bring when you ask for help with a lab, to get a fast and useful answer? || The notebook, the exact output or error, and what you expected to happen instead.
""",

"Opening mission • Can an agent land safely?": """
The lunar lander shows the full agent cycle before any definition. The agent senses its altitude, falling speed, drift and fuel; it imagines several possible burns; it chooses the best; it acts for a short time; and then it senses again.

## Sense, predict, act, repeat
Before every burn the agent imagines nine possible futures, one for each burn it could fire, and follows each to the best landing still possible. Futures that can still land safely are kept; futures that are already too fast to stop are rejected. It fires the best burn for a few seconds, then repeats the whole cycle with fresh percepts.

Two ideas are already visible here:
- **A model of the world.** To imagine a future, the agent needs to know how the lander moves (gravity, thrust, fuel use). Without a model it could only react.
- **A measure of success.** "Best" needs a definition: land softly, use little fuel, land near the target. Change that definition and the same agent flies differently.

## The safety boundary
The chart of altitude against falling speed has a region where the lander is too fast to stop with the remaining thrust. A good agent falls quickly while it is far from that region and brakes just before it. A cautious agent brakes too early and wastes fuel; a careless one crosses the line and crashes. Rational behaviour is not "always careful"; it is "as good as possible according to the measure, given what is known".

## Why re-sense?
The world may not behave exactly as the model predicts: there may be drift, or a burn may be slightly weaker. By sensing again after every short burn, the agent corrects small errors before they grow. This is called a **closed loop**, and you will meet it again in Chapter 3.

?? Why does the agent only fire a burn for a few seconds and then decide again, instead of planning the whole landing at once? || Because its model is not perfect and the world can change. Re-sensing often lets it correct errors early, which is safer than following a long plan blindly.
""",

"How this chapter works • Theory → visual → experiment → build": """
Every topic in this chapter moves through four steps: concept, visual, experiment and build. The aim is not only to know the definitions but to be able to change an agent, break it and explain why it broke.

## The four steps
1. **Concept:** a precise definition that you can write in an exam, for example "a rational agent chooses the action expected to maximise its performance measure".
2. **Visual:** a diagram that opens the agent and shows one decision at a time.
3. **Experiment:** a simulation where you change the inputs, sensors, goals or knowledge and observe the result.
4. **Build:** a Python lab in which you write the agent's decision code yourself.

## Animation versus simulation
An animation shows _what_ happens. A simulation lets you ask _why_ it happens and _what changes_ when an assumption changes. Engineers test autonomous systems this way: they change one condition at a time and record the effect.

## What you should be able to do at the end
- Distinguish agent, environment, percept, action, agent function, agent program and architecture.
- Define rationality and separate it from omniscience and success.
- Specify a task environment with PEAS and classify it on seven dimensions.
- Compare simple-reflex, model-based, goal-based, utility-based and learning agents, and say when each one fails.
- Explain the four components of a learning agent and one learning rule (Q-learning).

> Try: In every simulation, write your prediction on paper before you press Run. A wrong prediction that you can explain afterwards teaches more than a right guess.

?? What is the difference between an animation and a simulation in this course? || An animation replays a fixed sequence. A simulation computes the behaviour from rules and inputs, so you can change an assumption and see a different result.
""",

"Chapter route • Five lecture hours": """
The chapter has five lecture hours. Each hour pairs one syllabus section with one main concept, one experiment and one checkpoint.

## The order and why it makes sense
1. **Agents and environments (2.1):** first define the loop: percepts in, actions out.
2. **Rationality and performance measures (2.2):** then define what "good" behaviour means.
3. **Task environments (2.3):** then describe the problem precisely with PEAS and its properties.
4. **Structure and types of agents (2.4):** then choose a program design that fits that environment.
5. **Learning agents (2.5):** finally let the agent improve itself from feedback.

Each step needs the one before it. You cannot choose a program (step 4) before you know the environment's properties (step 3), and you cannot judge any program without a performance measure (step 2).

## Labs and enrichment
The five labs follow one delivery robot through the same steps. The always-on multi-agent simulation at the end is enrichment: useful for software engineers, but it does not replace the syllabus material.

?? Why must the performance measure be defined before you compare agent designs? || Because "better" only has meaning relative to a measure. Without one you cannot say which agent design is better for the task.
""",

"§2.1 Agents and environments • The perceive–act loop": """
An **agent** is anything that perceives its environment through **sensors** and acts on it through **actuators**. The agent and the environment form a loop: the environment produces a percept, the agent chooses an action, the action changes the environment, and a new percept follows.

## Percept and percept sequence
A **percept** is what the sensors deliver at one instant: for the vacuum robot, "I am in room A and it is dirty". The **percept sequence** is the complete history of everything the agent has perceived so far. An agent's choice can depend on the whole sequence, not only on the latest percept, but only if the agent remembers it.

Note what a percept is _not_: it is not the state of the world. The vacuum in room A knows nothing about room B. The gap between percept and world is where most agent design problems start.

## The agent function
The behaviour of an agent is described mathematically by the **agent function** f : P* → A. It maps every possible percept sequence (P*) to an action (A). It is an abstract description from outside: if you could list every history and the action taken, you would have the agent function as a table.

## Sensors and actuators in software
For a physical robot, sensors are cameras or bump switches and actuators are wheels or a suction motor. For a software agent, sensors are inputs (messages, files, API responses) and actuators are outputs (writing a file, sending a reply, calling a tool).

## Measuring how well it works
To judge the agent we need a number. In the vacuum world: +1 for each clean room in each time step, and −1 for each move. This is the performance measure of section 2.2.

percept :: the sensor input at one instant
percept sequence :: the full history of percepts so far
actuator :: the part that carries out an action
agent function :: the mapping from percept sequences to actions

> Example: A thermostat senses the temperature (percept), and switches the heating on or off (action). Its agent function: if the latest temperature is below the target, heat; otherwise, do not.

> Mistake: Thinking the agent "sees the world". It only sees its percepts. Two different worlds can give the same percept, and then a simple agent must act the same way in both.

?? The vacuum is in room A, which is clean. Room B is dirty. What is the percept, and why can a simple agent not know that B is dirty? || The percept is [A, Clean]. Its sensor only covers the room it is in, so the dirt in B is not part of any percept until it goes there.
""",

"Simulation 1 • Build your own intelligent agent": """
In this simulation you change the world, the sensors and the actuators, then step through the agent's cycle. The panels show the four parts of each cycle: the current percept, the percept history, the internal state and the decision with its reason.

## Experiments and what they show
- **Change the sensor range.** A larger range gives richer percepts, so the agent can avoid walls earlier. Sensors limit what the agent can know.
- **Add a hidden obstacle.** The world has an obstacle that the sensor cannot detect. The world and the percept now differ: _percepts are not the world_. The agent bumps into it unless it learns from the bump.
- **Turn memory on and off.** With memory, the agent stores what it has seen, so it can avoid squares it has already cleaned. Internal state summarises the percept history.
- **Remove an actuator.** If the agent cannot turn left, some goals become unreachable. An agent can only do what its actuators allow.

## Reading the decision panel
For each step, ask: which piece of information did the agent use for this decision? If the answer is "only the current percept", the agent is a reflex agent. If it used remembered information, it has internal state. This distinction becomes the five agent types of section 2.4.

> Try: Make the sensor range 1 and add a hidden obstacle in a corridor. Predict how many steps the agent wastes before it gets past. Then turn on memory and predict again.

?? Increasing the sensor range does not reveal hidden obstacles. Why not? || Because the obstacles are invisible to the sensor type, not just far away. More range does not add a new kind of information; only a different sensor (or memory of a bump) would.
""",

"Checkpoint 2.1 • Percepts, sensors and actions": """
This checkpoint tests the vocabulary of section 2.1. Use exact words in your answers: percept, percept sequence, sensor, actuator, agent function.

## Revision summary
- **Agent:** perceives through sensors, acts through actuators.
- **Percept vs world:** the percept is only what the sensors report. The world can contain things the agent cannot sense.
- **Percept sequence:** the history. An agent can use it only if it stores it (internal state).
- **Agent function:** the abstract mapping from percept sequences to actions. It describes behaviour, not code.
- **Actions change the environment,** which changes the next percept. That is why the loop matters.

## Typical traps
- Believing that better sensors make every obstacle visible. Range and type are different things.
- Calling the robot's internal map "the environment". The environment is the real world; the map is the agent's state, and it can be wrong.
- Confusing the agent function (what it does for each history) with the agent program (the code that does it). That difference comes in section 2.4.

?? Two vacuum robots receive the same percept sequence but take different actions. Can they have the same agent function? || No. The agent function assigns exactly one action to each percept sequence, so identical sequences with different actions means different agent functions.
""",

"§2.2 Rationality • Doing the right thing with what you know": """
A **rational agent** selects, for each possible percept sequence, the action that is **expected** to maximise its performance measure, given the evidence in the percept sequence and its built-in knowledge.

## Four things decide what is rational
1. **The performance measure:** what counts as success.
2. **Prior knowledge:** what the agent knows about the environment before acting.
3. **The available actions:** what it is able to do.
4. **The percept sequence:** what it has perceived so far.

Change any of these, and the rational action may change. A robot that cannot brake has a different rational action from one that can.

## Rational is not omniscient
An **omniscient** agent knows the actual outcome of its actions. That is impossible in a real world. A rational agent works with expectations: it chooses the action with the best _expected_ result given what it knows.

## Rational is not successful
A good decision can have a bad outcome. A car brakes because it senses a pedestrian on a slippery road, and is hit from behind. If braking had the best expected outcome given its percepts, knowledge and actions at that moment, the decision was rational, even though the result was bad. Judge decisions with the information available _at decision time_, not with hindsight.

## Rational agents gather information and learn
Rationality includes looking before crossing the road. If an action that collects information (a look, a test, a question) improves later decisions enough, then the rational agent takes it. And if the agent can learn from what it perceives, it should; relying only on prior knowledge makes an agent fragile. An agent that depends only on its designer's knowledge lacks **autonomy**.

> Formula: The rational choice is the action a with the largest expected performance: Σ over outcomes of P(outcome | a, evidence) × score(outcome).

> Example: A student revises the topics that appear in most past papers, and the exam asks something else. The plan was rational: the expected mark was highest. The outcome was unlucky.

?? An agent takes an action that turns out well, but only by luck; another action had a clearly higher expected score. Was the agent rational? || No. Rationality is judged by expected performance given the evidence, not by the outcome. A lucky result does not make a poor choice rational.
""",

"§2.2.1 Performance measures • Judge outcomes, not intentions": """
The performance measure states what counts as success. The textbook rule: **design performance measures according to what you want in the environment, not according to how you think the agent should behave.**

## Goal, measure and training signal
Keep three things apart:
- **Goal:** the outcome we want, for example "both rooms clean".
- **Performance measure:** how an observer judges the behaviour over time, for example "clean floor area per hour, minus energy used, minus collisions".
- **Training signal (reward or loss):** the feedback a learning agent actually receives. It is often only a **proxy** for the real goal.

## The proxy trap
When a proxy is easier to optimise than the real goal, a capable agent finds the shortcut. Reward a vacuum for sucking up dirt and it may learn to dump dirt and suck it again. Reward a support bot for fast replies and its answers may become fast and wrong. This is often summarised as: _when a measure becomes a target, it can stop measuring what you wanted._

## Combining several criteria
Real measures have several parts: safety, time, cost, comfort. A common form is a weighted sum, U = Σ w_k · score_k. The weights are a value judgment: how much is one minute of delay worth compared with one near-collision? Different weights give different rational behaviour, so the person who chooses the weights shapes the agent.

## Measure over time
Measure the result over a whole period, not one moment. A vacuum that cleans fast at first but drains its battery may score worse over a day than a slower one.

> Mistake: Measuring behaviour instead of outcome, for example "reward the vacuum for moving a lot". The agent will move a lot, which is not what you wanted.

?? A delivery robot is scored only on delivery time. Name one bad behaviour this measure may encourage, and one term you would add. || It may drive dangerously fast or cut through crowds. Add a penalty for near-collisions or speed near people (and perhaps for battery used).
""",

"Simulation 2 • Rationality and performance-measure playground": """
A delivery robot must choose one of three routes without knowing today's conditions: a festival may block the main road, the park may be muddy, the tunnel may have a maintenance cart. The simulation separates the quality of the _decision_ from the quality of the _outcome_.

## Expected utility in pictures
For each route the robot imagines many possible deliveries. Each dot is one: green on time, amber delayed, red an incident. Each dot also has a score from 0 to 100. The balance point of the dots is the **expected score** (expected utility): the average score weighted by how likely each outcome is. The rational robot chooses the route whose balance point is highest.

## Decision versus outcome
Then the real day is drawn. Sometimes the rational route has a bad day and another route would have been better. That does not make the decision wrong. Run the day many times: the route with the highest expected score wins most often on average.

## Change the measure, change the choice
Use the weight sliders. If safety counts more, a route with rare but severe incidents loses value, and the rational choice may move to a slower, safer route. Nobody changed the robot's program; only the measure changed.

> Try: Find weights for which the three routes have nearly equal expected scores. Then explain why the choice between them no longer matters much.

?? Route A scores 80 with probability 0.9 and 0 with probability 0.1. Route B always scores 70. Which is rational, and why? || Route A: its expected score is 0.9·80 + 0.1·0 = 72, which is more than 70. (If the measure punished incidents more strongly, B could become the better choice.)
""",

"Checkpoint 2.2 • Rational or just lucky?": """
This checkpoint tests whether you can separate a good decision from a good outcome, and spot a measure that rewards the wrong thing.

## How to answer rationality questions
1. Write down what the agent knew at decision time (percepts and prior knowledge).
2. List the actions it could take.
3. For each action, estimate the expected score under the performance measure.
4. The rational action is the one with the highest expected score, whatever happened afterwards.

## How to answer measure questions
Ask: if an agent maximised this number by any means, what would it do? If the answer includes behaviour you do not want, the measure is a poor proxy.

## Worked calculation
An action gives +10 with probability 0.8 and −20 with probability 0.2. Expected value: 0.8·10 + 0.2·(−20) = 8 − 4 = 4. A safe action that always gives 7 is better, because 7 > 4.

?? A goalkeeper dives the correct way based on the striker's habits, and still concedes. Rational? || Yes. The dive had the best expected result given the evidence; the goal was bad luck, not a bad decision.
""",

"§2.3 Task environments • Specify with PEAS": """
Before designing an agent, specify its **task environment** with **PEAS**: Performance measure, Environment, Actuators, Sensors. Changing any one of the four changes the design problem.

## The four parts
- **Performance measure:** how success is judged. Often several criteria that conflict (safe vs fast).
- **Environment:** everything the agent acts in, including other agents (pedestrians, customers, other programs).
- **Actuators:** what the agent can do. This limits possible actions.
- **Sensors:** what the agent can perceive. This limits possible knowledge.

## Examples
- **Automated taxi.** P: safe, fast, legal, comfortable, profitable. E: roads, traffic, pedestrians, customers, weather. A: steering, accelerator, brake, indicators, horn, display. S: cameras, lidar, radar, GPS, speedometer, odometer.
- **Two-room vacuum.** P: clean rooms, few moves. E: rooms A and B with dirt. A: Left, Right, Suck. S: location sensor, dirt sensor.
- **Software test assistant.** P: required cases covered, failing tests found, developer time saved. E: repository, CI system, developers. A: run tests, post review comments, open issues. S: code diffs, test reports, webhooks.

## Why write PEAS first
PEAS makes the boundary of the problem explicit. It shows conflicts in the measure early, shows which information is missing (a sensor you need but do not have), and tells you whether other agents must be modelled. Many design failures are PEAS failures: the system optimised the wrong measure, or could not perceive a crucial fact.

> Mistake: Listing the agent's internal parts (its algorithm, its memory) under Environment or Sensors. PEAS describes the task from outside; the algorithm comes later.

?? Write PEAS for a spam filter. || P: spam caught, few good emails blocked. E: incoming emails, senders, the user. A: deliver to inbox, move to spam folder, flag. S: email text, sender address, headers, user's "not spam" clicks.
""",

"§2.3 Environment properties • Seven questions to ask": """
Seven questions classify a task environment. Each answer has a **design consequence**: it tells you what the agent will need.

## The seven dimensions
1. **Fully vs partially observable.** Do the sensors give the complete relevant state? Chess: fully. Poker: partially (you cannot see the cards of others). _Consequence:_ partial observability needs internal state or beliefs.
2. **Deterministic vs stochastic.** Is the next state fully determined by the current state and the action? Crossword: deterministic. Taxi driving: stochastic. _Consequence:_ stochastic needs probabilities and expected utility.
3. **Episodic vs sequential.** Does the current decision affect later ones? Classifying defect images one by one: episodic. Chess: sequential. _Consequence:_ sequential needs look-ahead or long-term values.
4. **Static vs dynamic.** Can the world change while the agent thinks? Crossword: static. Traffic: dynamic. Chess with a clock: **semi-dynamic** (the board waits, but the score for time does not). _Consequence:_ dynamic needs fast decisions and frequent sensing.
5. **Discrete vs continuous.** Are states, time and actions countable? Chess: discrete. Steering angle: continuous. _Consequence:_ continuous needs control methods or discretisation.
6. **Single vs multi-agent.** Do other agents' goals affect yours? Crossword: single. Chess and traffic: multi-agent (competitive or cooperative). _Consequence:_ model the other agents; games need adversarial search (Chapter 3).
7. **Known vs unknown.** Does the agent (or designer) know the rules of the environment, i.e. the outcomes of actions? _Consequence:_ unknown needs exploration and learning.

## Known is not the same as observable
You can know all the rules of a card game (known) and still not see the other cards (partially observable). And a new video game may show the whole screen (observable) while you do not yet know what the buttons do (unknown).

## The hardest case
The real world is usually partially observable, stochastic, sequential, dynamic, continuous and multi-agent. That is why taxi driving is so much harder than chess.

?? Classify a crossword puzzle on all seven dimensions. || Fully observable, deterministic, sequential, static, discrete, single-agent, known.
""",

"Simulation 3 • PEAS and environment classification lab": """
In this lab you choose an environment, build its PEAS, classify it on all seven dimensions and check your answers. Then you apply a **twist** that changes one assumption, and decide what changes.

## How to work
1. Start with chess, the easiest case. Place the PEAS cards, classify the seven dimensions, then check.
2. Read the feedback for every dimension: the reason, a counterexample, and the design consequence.
3. Then try the twists. They are the most important part.

## What the twists teach
- **Fog of war in chess:** only observability changes; the game becomes partially observable, so the agent needs beliefs about unseen pieces.
- **A chess clock:** the board does not change while you think, but your remaining time does. That is semi-dynamic.
- **Taxi with lidar and an HD map:** no property changes. Better sensors reduce uncertainty, but the environment is still partially observable (you cannot see behind a bus or into other drivers' minds).
- **Recommender that optimises clicks only:** again no property changes, but the behaviour does. The performance measure is part of PEAS, not one of the seven dimensions, and it can change everything.

## A rule of thumb
Ask "could a perfect sensor with this design ever see everything relevant?" for observability, and "is there anything the agent cannot control that affects the next state?" for determinism.

?? Does adding more sensors make a taxi's environment fully observable? || No. More sensors reduce what is hidden, but occluded objects and other drivers' intentions remain unobservable, so it stays partially observable.
""",

"§2.4 Structure of agents • Agent = architecture + program": """
So far we described agents from the outside. Now we look inside: **agent = architecture + program**.

## Three levels
- **Agent function:** abstract. A mathematical mapping from every possible percept sequence to an action.
- **Agent program:** concrete. Code that runs on the machine and implements the function. It takes the _current_ percept as input (it may store earlier ones in its own memory).
- **Architecture:** the device that runs the program, with its physical sensors and actuators: a robot, a phone, a server.

## A tiny agent program
The reflex vacuum:

- if status is Dirty, return Suck
- else if location is A, return Right
- else if location is B, return Left

Three lines implement an agent function over infinitely many percept sequences, because it ignores all history.

## Why not a lookup table?
In theory, any agent function could be implemented as a table with one row per percept sequence. In practice the table explodes. With |P| possible percepts and a lifetime of T steps, the table needs Σ_{t=1..T} |P|^t entries. Even 4 percepts over 50 steps gives more than 10^30 rows. No memory could hold it, no designer could fill it, and no agent could learn it.

So the key challenge of AI is to write **small programs that produce rational behaviour**, instead of enormous tables. The five agent types that follow are five ways to do that.

agent function :: abstract map from percept sequences to actions
agent program :: code that implements it, step by step
architecture :: the computing device with sensors and actuators

?? Two robots run the same program on different hardware: one has a camera, the other a bump sensor. Same agent? || Same program, but different architectures, so different percepts and therefore different behaviour: they are different agents.
""",

"§2.4.2 Agent 1 • Simple reflex agent": """
A **simple reflex agent** looks only at the current percept, finds the first condition–action rule that matches, and does the action.

## How it works
1. Sensors deliver the current percept.
2. The agent interprets it ("what the world is like now").
3. It finds a matching **condition–action rule**: _if dirty then suck_.
4. Actuators perform the action.

The states it can distinguish are exactly its percepts. It has no memory.

## Where it works well
When the environment is **fully observable**, the correct action depends only on what is visible now. A smoke alarm, an automatic door, a vending machine: fast, cheap and easy to check.

## Where it fails
- **Partial observability.** If the right action depends on something not visible now, the reflex agent cannot know it. The vacuum cleans A, goes right, cleans B, and then shuttles left and right forever: nothing tells it that the work is done.
- **Infinite loops.** The same percept always gives the same action, so in some situations the agent repeats a useless pattern forever. A common fix is **randomisation** (sometimes choose a random action), which breaks loops but wastes moves.
- **Rule order.** If a general rule comes before a specific one, the specific rule never fires.

> Example: The two-room vacuum with rules: if Dirty then Suck; if in A then Right; if in B then Left. Perfect for cleaning, useless for stopping.

?? Why can a simple reflex vacuum never stop by itself when both rooms are clean? || Its percept is only its own room's status. "Clean here" does not tell it the other room is clean, so no rule can safely say "stop".
""",

"§2.4.2 Agent 2 • Model-based reflex agent": """
A **model-based reflex agent** keeps an **internal state**: a memory that summarises the percept history. This lets it act on things it cannot see right now.

## The new parts
- **State:** the agent's current picture of the world, e.g. "A is clean, B is unknown".
- **Transition model:** how the world changes by itself, and what the agent's own actions do ("if I suck, this room becomes clean").
- **Sensor model:** how the state of the world shows up in percepts.

At each step the agent combines the old state, the last action, and the new percept, using the model, to produce an updated state. Then condition–action rules are applied to the **state**, not just the percept.

## Why it helps
The vacuum now remembers that A is clean. Once both rooms are known to be clean, a rule "if both clean then NoOp" lets it stop. In a partially observable world, memory replaces the missing information.

## Its limits
- If the **model is wrong**, the state is wrong, and the rules act on a false picture. A robot that believes a door is open because it was open yesterday will bump into it.
- It is still a reflex agent: rules tell it what to do in each state. A new task needs new rules; it cannot work out a plan by itself.

> Example: A car that saw a cyclist go behind a bus remembers the cyclist and slows down, even though no sensor shows the cyclist now.

?? What is the "question mark" in the vacuum's state, and why does a simple reflex agent not have one? || It stands for a room whose status is unknown because the agent has not seen it yet. A simple reflex agent has no state at all, so it cannot represent unknowns.
""",

"§2.4.2 Agent 3 • Goal-based agent": """
A **goal-based agent** has a description of a desirable situation, the **goal**, and uses its model to imagine what its actions will lead to. It chooses a first step of a sequence that reaches the goal.

## What is new
Condition–action rules are replaced by two questions: _what will happen if I do action A?_ and _will that bring me closer to the goal?_ The same model that updated the memory is now used to look into the future.

## Search and planning
The possible situations and actions form a **state space**: states as nodes, actions as arrows. Finding a path from the current state to a goal state is called **search** (Chapter 3) or **planning**. The vacuum might find: Right, Suck, Left → all clean and back home.

The agent then takes only the first step, perceives again, and plans again if needed. This keeps it robust when the world does not behave exactly as predicted.

## Advantages
- **Flexible:** change the goal and the same program does something different. No new rules needed.
- **Explicit:** the goal and the knowledge are separated, so both are easier to change and check.

## Limits
- Goals are yes/no. If several plans reach the goal, the agent cannot say which is better: faster, safer, cheaper.
- Planning costs time and computation. In a fast, dynamic world the plan may be outdated before it is finished.

> Example: A navigation app: you give the destination (goal), it searches the road map (model) for a route, and tells you the first turn.

?? A goal-based delivery robot finds two routes that both deliver the parcel; one passes through a crowded hall. Can it prefer the other route? || Not with a goal alone, since both satisfy the goal. It needs a utility (or a cost) that ranks outcomes, which is the utility-based agent.
""",

"§2.4.2 Agent 4 • Utility-based agent": """
A **utility-based agent** gives each possible outcome a number, its **utility**, and chooses the action with the highest **expected utility**.

## Why goals are not enough
Goals divide states into "goal" and "not goal". But real decisions trade off speed, safety, cost and comfort. A utility function ranks outcomes: it can say "on time and quiet" is better than "on time but noisy".

## Expected utility
When outcomes are uncertain, an action is a **lottery**: several possible outcomes, each with a probability. Its expected utility is

EU(a) = Σ P(outcome | a) · U(outcome)

The rational agent picks the action with the largest EU.

## The worked example
Room B is dirty and a baby sleeps there. **Quiet** mode takes 30 minutes and is certain: utility 7. **Turbo** takes 10 minutes: with probability 0.8 utility 10, but with probability 0.2 it wakes the baby, utility −20.
- EU(Turbo) = 0.8·10 + 0.2·(−20) = 8 − 4 = 4.
- EU(Quiet) = 7.
Quiet wins. If the risk drops to 5%, EU(Turbo) = 0.95·10 + 0.05·(−20) = 9.5 − 1 = 8.5, and Turbo wins. At 10% risk, EU(Turbo) = 9 − 2 = 7: a tie. The program did not change; only the probability did.

## Limits
Everything depends on the numbers. If the utilities or the probabilities are wrong, the agent makes confident bad choices. Choosing utilities is a value judgment made by people.

?? At what risk p of waking the baby are Quiet and Turbo equally good? Show the equation. || 10(1 − p) − 20p = 7 → 10 − 30p = 7 → p = 0.1, i.e. 10%.
""",

"§2.4.2 Agent 5 • Learning agent": """
A **learning agent** puts a learning frame around any of the other four agents, so that it improves with experience.

## The four components
1. **Performance element:** the agent that chooses actions. It can be a reflex, model-based, goal-based or utility-based agent.
2. **Critic:** compares what happened with a fixed **performance standard** and tells the agent how well it is doing.
3. **Learning element:** uses the critic's feedback to change the performance element (its rules, model or values).
4. **Problem generator:** suggests exploratory actions that may not look best now but give new, informative experience.

## The worked example
Where should the robot clean first, hall or kitchen? It believes the hall is worth 3 and the kitchen 0, because it has never tried the kitchen. On day one the problem generator says "try the kitchen". The kitchen brings 8 points: a surprise of 8 − 0 = 8. The robot moves its guess halfway (learning rate 0.5): new kitchen value 0 + 0.5·8 = 4. Now kitchen (4) beats hall (3), and the robot starts there.

Without the problem generator it would never have tried the kitchen and would never have found out.

## Why the standard must be outside
If the agent could change its own performance standard, it could simply lower it and "succeed". The critic's standard is fixed by the designer, outside the part that learns.

?? Why does the learning agent need a problem generator, if the performance element already picks the best action? || Because "best" is based on current, possibly wrong beliefs. Without exploration the agent never tests other options and cannot discover that one of them is better.
""",

"§2.4.2 Five agents in one table": """
This table summarises the five agent types. Read it from top to bottom: each agent keeps the abilities of the one above and adds one new part. The learning agent is different: it is a frame that can be built around any of the others.

## The four abilities
- **Memory** (internal state): model-based and above.
- **Looks ahead** (imagines the results of actions): goal-based and above.
- **Compares outcomes** (utility): utility-based.
- **Improves itself** (learning): learning agent.

## Each weakness motivates the next agent
- Simple reflex: one percept is not enough, so it repeats moves → add memory.
- Model-based: needs a rule for every situation and cannot work out new plans → add goals and look-ahead.
- Goal-based: cannot choose between several plans that all reach the goal → add utility.
- Utility-based: depends on correct models and numbers fixed by the designer → add learning.
- Learning: needs time, data and a good critic; early behaviour can be poor.

## Choosing in practice
Pick the simplest agent that is rational for the task environment. A fully observable, episodic task does not need planning; a vending machine should be a reflex agent. Extra abilities cost computation, data and complexity.

?? Which agent type would you choose for a light that switches on when someone enters a room, and why? || A simple reflex agent. The correct action depends only on the current percept (motion detected), so memory, planning and utility add nothing.
""",

"Claude Code and Codex • Which type of agent?": """
Coding assistants such as Claude Code and Codex can be analysed with the same vocabulary. They are mainly **goal-based agents with internal state**, and a trained language model makes the decisions.

## The agent in PEAS terms
- **Environment:** your project: files, a terminal, tests, a version-control history.
- **Sensors (percepts):** text, such as the content of a file or the output of a command.
- **Actuators:** tools that edit files, run commands and reply to you.
- **Goal:** your request, for example "make the failing test pass".
- **State:** the context: the conversation, the files it has read, and project notes.

## The loop
Read → plan an edit → edit → run the tests → read the output → repeat until the goal is met or it needs your input. Change the request, and the same program does something different. That is why it is goal-based, not a reflex agent.

## Be careful with "learning"
The language model was trained _before_ you use it. During your session it does not change its weights; it only adds information to its context (its state). So in the Chapter 2 sense it is not a learning agent in your session, even though machine learning produced it.

## The usual cautions
Its percepts are limited to what it reads; its model of your project can be wrong; and the performance measure (does the code really meet the requirement?) must still be checked by you, with tests and review.

?? Why is a coding assistant described as having internal state? || Because it keeps the conversation, the files it has read and earlier results in its context, and uses them to decide later steps.
""",

"§2.4.2 Types of agent programs • Five architectures": """
This slide shows the five agent designs as stacks of abilities over the same world. Dashed plates are abilities the agent does not have.

## The five designs in one sentence each
1. **Simple reflex:** condition–action rules on the current percept. Fast and transparent, blind to anything not visible now.
2. **Model-based reflex:** adds internal state and a model of how the world evolves and how actions act, so it handles partial observability.
3. **Goal-based:** adds goals and asks "what will happen if I do this?"; requires search or planning.
4. **Utility-based:** replaces the yes/no goal with a utility that ranks outcomes, so it can trade off speed, safety and cost under uncertainty.
5. **Learning:** wraps any of these with a critic and a learning element so it improves from feedback.

## How to match a design to an environment
Use the seven properties of section 2.3:
- Fully observable and episodic → a reflex agent may be enough.
- Partially observable → needs internal state (model-based or above).
- Sequential, with a clear goal → goal-based with search.
- Stochastic with trade-offs → utility-based with expected utility.
- Unknown or changing → add learning.

> Remember: More capability is not automatically better. Each layer adds cost, data needs and places where errors can creep in.

?? An environment is partially observable and stochastic, with several conflicting criteria. Which agent type is the minimum that fits? || A utility-based agent (which includes internal state for partial observability and expected utility for the stochastic trade-offs).
""",

"Simulation 4 • Five architectures, one world": """
Five agents (R reflex, M model-based, G goal-based, U utility-based, L learning) start in identical copies of the same world with the same performance measure and the same random slips. This is the fairest way to compare designs: change only the agent.

## The U-shaped trap
- **R** follows its rules into the pocket and loops forever: same situation, same action, no memory.
- **M** uses visit counts (memory) to try squares it has not visited, and escapes.
- **G** and **U** plan around the walls using their model.
- **L** wanders at first, because it has no experience yet. Given enough episodes it improves.

## Experiments to run
- **Raise the action cost.** U may now prefer a shorter, riskier path; G does not change, because it ignores costs beyond reaching the goal.
- **Add uncertainty (slips).** Plans can fail; agents that re-plan after each step recover.
- **Remove information.** With less sensing, the agents without memory suffer most.

## Use the inspector
Click an agent to see its percept, what it knows, the actions available, its decision and the reason. Compare two agents in the same situation: the difference in their reasons is the difference in their architecture.

> Try: Before each run, write which agent you expect to win and why. The winner of one experiment often loses the next, which is the point: no architecture is best for every environment.

?? Why does the learning agent do badly in the first runs even though it is the most "advanced"? || Because it starts without experience. It must explore and collect feedback before its learned values are good; until then it behaves almost randomly.
""",

"Checkpoint 2.4 • Predict and debug the agent": """
This checkpoint asks you to debug two agent programs, predict a behaviour and explain two concepts. Debugging shows real understanding: you must simulate the program in your head.

## How to debug an agent program
1. Choose a concrete percept (for example: in room A, dirty).
2. Read the rules **in order** and find the first one that fires.
3. Ask whether that action is what a rational agent should do.
4. If not, the bug is either a wrong rule or a rule in the wrong order.

## Common bugs
- **Rule order:** a general rule such as "if in A then Right" placed before "if dirty then Suck" swallows the specific rule; the robot never cleans A.
- **State update:** a model-based agent that forgets to mark a room as clean after sucking will return to it again and again. Ask what the internal state is supposed to represent, then check that every action updates it.

## Goal vs utility, in one line
A goal says _whether_ an outcome is acceptable; a utility says _how good_ it is, so it can choose among acceptable outcomes.

?? Write a unit test that catches the rule-order bug in the reflex vacuum. || Assert that the agent returns Suck for percept (A, Dirty), and also for (B, Dirty).
""",

"§2.5 Learning agents • Four components": """
A learning agent can operate in an initially unknown environment and become more competent than its initial knowledge allows. It has four components.

## The components
1. **Performance element (act):** chooses external actions. This is the whole agent of section 2.4.
2. **Critic (assess):** compares percepts with a fixed performance standard and gives feedback, such as a reward.
3. **Learning element (improve):** uses the feedback to modify the performance element.
4. **Problem generator (explore):** suggests actions that lead to new, informative experience.

## A software example
A shopping recommender shows products (performance element). Purchases and ratings are compared with a business standard (critic). The ranking model is updated (learning element). Occasionally new products are shown to learn about them (problem generator).

## One concrete learning element: Q-learning
The agent keeps a value Q(s, a) for each state–action pair: how much total reward it expects after doing a in s. After each step it updates:

Q(s,a) ← Q(s,a) + α [ r + γ · max_a′ Q(s′,a′) − Q(s,a) ]

The bracket is the **surprise** (temporal-difference error): what it got plus the best value of the next state, minus what it expected.

## Why the standard is fixed and outside
If the agent could rewrite its own standard, it could declare success without improving. Production systems work the same way: a model is judged by an external metric that it cannot change.

?? In the recommender example, which component decides to show a new product now and then? || The problem generator.
""",

"Three styles of learning • One robot, three lessons": """
The same waiter robot learns three jobs. In each, it sees something, decides, receives something back, and changes. The difference between the three styles of learning is **what comes back**.

## Supervised learning: the right answer comes back
The cook tells the robot the correct name of each dish. The robot compares its guess with the label and corrects itself. Training data consists of input–label pairs. Examples: image classification, spam detection. Chapters 6 and 7 use this style.

## Unsupervised learning: nothing comes back
Nobody gives answers. The robot looks for structure by itself, for example groups of guests that are similar (families, students, business people). Examples: clustering customers, compressing data.

## Reinforcement learning: points come back
The robot carries momo to a table and gets points: positive for a good delivery, negative for a spill. The points say _how good_ the result was, but not _which action would have been right_. The robot must find out by trying. Rewards may also arrive late, after many actions.

## Comparing the feedback
- Supervised: "the answer was X" (most informative, needs labelled data).
- Reinforcement: "that earned −10" (evaluative, needs trial and error).
- Unsupervised: no feedback (finds patterns, not answers).

?? A game-playing program learns only from winning or losing at the end of each game. Which style is this? || Reinforcement learning: it receives a reward (win/loss), not the correct move for each position.
""",

"Reinforcement learning from points": """
In reinforcement learning the robot acts, and the environment answers with two things: a **reward** (points) and the **new state**. Nobody tells it which move would have been right.

## The loop
1. The robot is in state s (for example square 11).
2. It chooses an action a (go right).
3. The environment returns a reward r (−1, because every step costs a little) and a new state s′ (square 12).
4. The robot updates what it believes, and repeats.

## The reward design
The points are our choice: +20 at the table, −10 for a puddle, −1 for every other step. They are the performance measure of section 2.2, written as numbers. The −1 per step pushes the robot to find _short_ routes; the −10 teaches it to avoid puddles. Change the numbers and the learned behaviour changes.

## The four components again
- The rule that picks the move is the **performance element**.
- The points come from the **critic**.
- The corrected guess is the **learning element**.
- An occasional random move is the **problem generator**.

## Delayed reward
The +20 arrives only at the end of a long walk. Which of the earlier moves deserve the credit? This is the **credit assignment problem**, and Q-learning solves it by passing value backwards one step at a time.

?? If every step gave 0 instead of −1, what might the robot learn? || It would have no reason to hurry, so it might take long, wandering routes; only reaching the table and avoiding puddles would matter.
""",

"Q-learning • Correcting a guess": """
Q(s, a) is a guess: "if I make move a on square s, how many points will follow?" After every move the robot corrects one guess using what it actually got.

## The update rule
Q(s,a) ← Q(s,a) + α [ r + γ · max Q(s′,·) − Q(s,a) ]

- **r + γ·max Q(s′,·)** is the **target**: the reward now plus the discounted best guess from the next square.
- **target − Q(s,a)** is the **surprise** (error).
- **α** (learning rate, here 0.5) is how much of the surprise it believes.
- **γ** (discount, here 0.9) is how much later points still count.

## The worked example
The old guess Q(s,a) = 4. The robot moves, gets r = −1, and lands on a square whose best guess is 10.
1. Target: −1 + 0.9·10 = −1 + 9 = 8.
2. Surprise: 8 − 4 = 4.
3. Step: 0.5·4 = 2.
4. New guess: 4 + 2 = 6.

## How value spreads
At first only the square next to the table gets a value, because only there the reward appears. On later trips the square before it learns from its neighbour, then the one before that. Value flows backwards from the goal, one step per visit, until a path of high values leads from the kitchen to the table.

## The meaning of α and γ
- α near 1: believe new experience fully (fast but jumpy). α near 0: change slowly (stable but slow).
- γ near 1: care about the far future. γ near 0: care only about immediate reward.

?? Q(s,a) = 2, r = −1, best Q in the next state = 5, α = 0.5, γ = 0.9. Compute the new Q(s,a). || Target = −1 + 0.9·5 = 3.5; surprise = 3.5 − 2 = 1.5; new Q = 2 + 0.5·1.5 = 2.75.
""",

"Reinforcement learning playground • Teach a waiter": """
In the playground every square has a height: the highest Q-value of that square, that is, how many points the robot expects from there. A trained robot simply walks uphill.

## What happens during training
- At the start every square has the same height: the robot expects nothing anywhere, so it wanders.
- For a while nothing seems to happen, because rewards only appear when the robot reaches the table by chance.
- Once it does, the square next to the table rises. On later trips the squares before it rise too, and soon there is a hill from the kitchen to the table.
- Puddles become pits, because their negative reward lowers the values around them.

## Reading the result
The robot no longer needs a map. On each square it picks the neighbour with the highest value. The learned values _are_ its knowledge of the restaurant.

## Change the points
Try the presets. If the step penalty is larger, the hill becomes steeper and the robot takes the shortest route even if it passes near puddles. If the puddle penalty is larger, it takes detours. Same algorithm, different rewards, different behaviour: the reward is the specification.

> Try: Predict which route the robot will learn before you press Train with each preset. Then check.

?? Why does it take many tries before the robot's behaviour improves at all? || Because value only appears after the robot reaches the table by chance; until then all estimates stay equal and give no direction.
""",

"Explore or exploit • How curious should a robot be?": """
Every evening a robot can go back to the best corner it knows (**exploit**) or try another one (**explore**). Only by exploring can it discover a better corner, but every exploration evening may sell less.

## The dilemma
- **Pure exploitation:** it sticks to the first corner that looked good. If that was not the best, it never finds out.
- **Pure exploration:** it keeps trying random corners and never profits from what it has learned.
- A good agent explores enough to find the best option, then exploits it.

## ε-greedy
The common rule: with probability ε choose a random action; otherwise choose the best known action. ε = 0 never explores; ε = 1 always explores; ε = 0.1 explores one evening in ten.

## Decaying ε
Start very curious (large ε) and calm down over time (smaller ε). Early on, knowledge is poor, so exploring is valuable. Later, knowledge is good, so exploiting pays more.

## How averages are kept
For each corner the robot keeps the average of its sales there. An incremental average uses the same surprise rule as Q-learning: new average = old average + (1/n)·(sale − old average).

?? Why might a robot with ε = 0 end up at a poor corner forever? || Because after its first good-looking result it always exploits; it never tries the other corners, so it never learns that one of them is better.
""",

"Three styles of reinforcement learning • Values, habits, a map": """
Three robots receive the same points on the same floor. They differ in **what they remember**, and these are the three main families of reinforcement learning.

## 1. Values (value-based, e.g. Q-learning)
The robot keeps a number for each move in each square: how many points follow. After every move it corrects one number. Its policy is "take the move with the highest value".

## 2. Habits (policy-based, e.g. policy gradient)
The robot does not estimate how good a move is. It keeps a preference for each move (the arrow size) and picks moves at random in proportion to these preferences. After a whole try, it adds up the points and makes all moves of that try a little more likely (if the try was good) or less likely (if bad).

## 3. A map (model-based RL)
The robot learns where each move leads and what reward it gives: a model of the floor. Then it plans the route in its head before walking, like the goal-based agent of 2.4. It often needs fewer real tries, but its plan is only as good as its map.

## Comparing them
- Values: learn step by step; work well when actions are few and discrete.
- Habits: work when actions are continuous or many; learning can be noisy.
- Map: sample-efficient; errors in the model lead to wrong plans.

?? Which style is closest to the goal-based agent of section 2.4, and why? || The model-based style (a map): it learns a model of the environment and plans with it, just as a goal-based agent uses its model to look ahead.
""",

"Simulation 5 • A learning agent learns a maze": """
The agent starts with every Q-value at 0. Watch one episode to see each component act, then train and compare behaviour before and after learning.

## One step, component by component
1. **Problem generator:** decides whether to explore (random move, with probability ε).
2. **Performance element:** otherwise picks the action with the highest Q-value.
3. **Environment:** returns the new state.
4. **Critic:** computes the reward.
5. **Learning element:** updates one Q-value; the formula box shows the exact numbers.

## What training shows
- **Reward per episode rises** and **steps per episode fall**: the agent reaches the goal faster.
- **Policy arrows** point towards the goal after training.
- Before vs after: same agent, same maze, different behaviour, purely because of feedback.

## Break it on purpose
- Set α = 0: nothing is ever learned.
- Set γ = 0: only immediate rewards count, so the value never spreads back from the goal.
- Set ε = 0 from the start: the agent may never find the goal.
- Change the maze after training: the old values now mislead the agent until it re-learns.

?? After training, you move the goal. Why does the agent first go to the old goal? || Its Q-values still encode the old rewards. It needs new experience (and some exploration) before the values adapt to the new goal.
""",

"Checkpoint 2.5 • Learning agents": """
This checkpoint covers the learning agent, the styles of learning and the Q-update.

## Revision summary
- **Four components:** performance element, critic, learning element, problem generator.
- **Styles:** supervised (correct answer), unsupervised (no feedback), reinforcement (rewards).
- **Q-update:** target = r + γ·max Q(s′,·); error = target − Q(s,a); Q(s,a) += α·error.
- **α** is how far each update moves the estimate; **γ** is how much future reward counts; **ε** is how often the agent explores.

## How to do the calculation
Always in three steps on paper: target, error, step. Write each number; small sign mistakes (a negative reward) are the most common error.

## Why the standard stays outside
A student who grades their own exam with their own answer key always gets full marks. The critic's standard must be fixed and external, or learning optimises the wrong thing.

?? Q = 6, r = +20 (the table), the episode ends there (no next state, so max Q = 0), α = 0.5. New Q? || Target = 20; error = 20 − 6 = 14; new Q = 6 + 0.5·14 = 13.
""",

"Applications • X-ray of six working agents": """
Six working agents are shown as X-rays: one side shows the real world, the other what the agent knows about it. The two are never the same, and that gap is where agents go wrong.

## Four parts of every decision
- **Sense:** what percepts arrive.
- **Believe:** the agent's internal picture, built from percepts and its model.
- **Weigh:** the options it compares and what each would cost or earn.
- **Act:** the action it takes.

## How to analyse any real agent
For each case, ask the chapter's questions:
1. What are the percepts, and what can it _not_ perceive?
2. What is the performance measure? Is it a proxy?
3. Which properties does the environment have (observable? stochastic? multi-agent?)
4. Which agent type is it: reflex, model-based, goal-based, utility-based, learning?
5. Where can belief and reality differ, and what happens then?

## Examples of the gap
A navigation app believes a road is open because no report has arrived yet. A CI agent believes a test is flaky because it failed rarely before. A warehouse robot believes a shelf is empty because its map is old. In each case the agent's decision is rational for its belief, and wrong for the world.

?? For a navigation app, give one thing it cannot perceive that affects the best route. || For example a road closed a minute ago that no user or sensor has reported yet, or an accident that has just happened.
""",

"Enrichment • From agent loop to always-on agentic systems": """
Modern software agents often run **continuously**. They wake on events or schedules, coordinate with other agents, call tools and keep memory. The classical concepts still apply; they just need more guardrails.

## Mapping old ideas to new systems
- **Percept** → an event, a message, a tool result, a timer.
- **Actuator / action** → a tool or API call, a message to a person or another agent.
- **Internal state** → persistent memory, a shared blackboard or database.
- **Performance measure** → service objectives such as on-time rate, error rate, cost, plus audited outcomes.
- **Multi-agent environment** → a coordinator plus specialist agents with separate permissions.

## A model is not an agent
A large language model is a _model_: it maps text to text. It becomes the decision component of an agent only when someone defines its percepts, actions, performance measure and permissions, and puts it in a loop.

## Guardrails
Because these agents act often and fast, mistakes multiply. Typical guardrails:
- **Least permissions:** each agent only has the tools it needs.
- **Budgets and rate limits** on spending and actions.
- **Human approval** for consequential actions (refunds, deletions, messages to customers).
- **Logs and audits** so every action can be traced and explained.

?? An always-on support agent can issue refunds. Which classical concept tells you what to put behind a human approval gate? || The performance measure and the actuators: identify which actions have large or irreversible effects on the measure (large refunds) and require approval for exactly those actions.
""",

"Simulation 6 • Always-on multi-agent operations centre": """
A restaurant's agent team runs continuously. Orders arrive as events; specialist agents (order, inventory, kitchen, delivery, support) coordinate through a coordinator; an audit fires every 30 minutes; and consequential actions pass a human approval gate.

## What to watch
- **Messages** between agents are percepts and actions at the same time: one agent's action is another's percept.
- **Heartbeats** show which agents are alive. A silent agent is a failure that the others must notice.
- **The audit** compares outcomes with the performance standard, like a critic.

## Inject failures, one at a time
- **Ingredient runs out:** the order agent hides the dish, inventory proposes a reorder, support offers a substitute.
- **Driver unavailable:** the coordinator re-plans the delivery.
- **An agent crashes:** see how the others detect and work around it.

## Change the autonomy level
At low autonomy many actions wait for a person: safe but slow. At high autonomy the system is fast, but an error spreads further before anyone sees it. Choosing the level is a trade-off on the performance measure: speed versus risk.

?? Why is one agent's action another agent's percept in this system? || Because agents communicate through messages: sending a message is an action of the sender and arrives as a percept at the receiver.
""",

"Laboratory • One robot, five labs": """
In the labs one robot must deliver parcels on a campus it does not know. In each lab it gets one new ability, and you write it.

## The five labs
1. **Lab 1:** it can only react (simple reflex agent).
2. **Lab 2:** you decide what a good delivery is (PEAS and performance measure).
3. **Lab 3:** it gets memory, a plan, and a way to compare plans (model-based, goal-based, utility-based).
4. **Lab 4:** nobody tells it anything; it learns by practice (reinforcement learning).
5. **Lab 5:** you get robots that fail, and you repair them.

## The four-step method in every lab
1. **Observe:** what does the agent perceive, and what is its goal?
2. **Predict:** write down what it will do before you press Run. Written predictions are honest; remembered ones are not.
3. **Experiment:** change one thing at a time and note the numbers.
4. **Explain:** connect the result to the lecture concept.

## Scheduling
The labs can run as one five-hour day or as four 90-minute classes. Either way, do them in order, because each lab builds on the previous robot.

?? Why change only one thing at a time in an experiment? || So that any change in the result can be attributed to that one change. If two things change together, you cannot tell which one caused the effect.
""",

"Laboratory • The five labs": """
Each lab card shows what you can do afterwards, the tasks, the questions and what you hand in. The button on a card opens the simulation that belongs to it.

## Practical notes
- All files are in `labs/02_Intelligent_Agents/`. Keep each notebook and its tools file in the same folder.
- Lab 3 is the centre. Simulation 4 has a guided mode with six experiments: you must predict first, and only then the Run button works. Save each run and copy the table into your notebook.
- Lab 4 runs in Google Colab because it uses Gymnasium. The others run in Jupyter, VS Code or Colab with no extra libraries and no internet.
- Before Lab 1 you can do the tutorial notebook on agent design (about 30 minutes).

## Extensions
Fast students can try the extensions: a restaurant with rule-based, language-model and learning waiters; a robot vacuum; and a small agent that writes notebook files. They are optional and are described on the last slides of the chapter.

?? Where must the tools file be placed for a lab notebook to work? || In the same folder as the notebook.
""",

"Coding challenges • One per concept": """
Each concept of the chapter can be written in one or two lines of Python. Use this table as a study guide: read the concept, cover the rest of the row, and try to write the line on paper.

## The concepts and their code
- **Agent loop** (`run_robot`): sense, decide, act until the trip is over.
- **Simple reflex** (`reflex_robot`): take the first open direction.
- **PEAS** (`peas`): describe a task environment as data.
- **Performance measure** (`measure`): weight times score, summed over all criteria.
- **Model-based** (`MemoryRobot`): make squares that were visited before more expensive.
- **Goal-based** (`GoalRobot`): do the first step of the plan, then plan again.
- **Utility-based** (`UtilityRobot`): what a plan earns minus what it costs.
- **Explore or exploit** (`choose`): mostly the best known move, sometimes a random one.
- **Learning** (`learn`, `train`): correct a guess with the surprise.

## One line makes the difference
The model-based, goal-based and utility-based robots are nearly the same program. The difference is a memory in the first, the next step of a plan in the second, and value minus cost in the third. If you can explain that one line in each, you understand the three architectures.

?? Write the ε-greedy choice in one line of Python, given a dict `q` from action to value and a list `actions`. || `a = random.choice(actions) if random.random() < eps else max(actions, key=lambda x: q[x])`
""",

"Laboratory notebook, marks and quality checks": """
Running a simulation earns no marks by itself. Marks are for **predictions, observations and reasons**.

## Suggested marks
Lab 1: 10 · Lab 2: 15 · Lab 3: 25 · Lab 4: 25 · Lab 5: 15 · Notebook and reflection: 10 · Total 100.

## What a full-marks answer looks like
- The **prediction** was written before the run, with a reason. It may be wrong.
- The **result** has numbers: steps, score, number of trips.
- The **explanation** says what the agent knew and why it chose this action.
- The **limitation** is honest: a condition in which the agent fails.

## Check before you hand in
- Run the whole notebook once from top to bottom; all outputs must be visible.
- Write down where an AI tool or a classmate helped you.
- You must be able to explain every line, because the viva will ask.

## Why failure can earn marks
A robot that fails, with a clear explanation of why, shows more understanding than a perfect-looking result without an explanation. Engineering reports are judged on whether someone can repeat the test and whether the conclusion follows from the data.

?? Your prediction was wrong. Should you change it after the run? || No. Keep the original prediction and explain why the result differed; that explanation is where the marks are.
""",

"Chapter assessment • Mixed checkpoint": """
Ten questions cover the whole chapter: concepts, classification, prediction and debugging. Aim for at least 8 out of 10.

## If you score below 8
Go back to the matching simulation:
- classification questions → Simulation 3 (PEAS and the seven properties);
- rationality questions → Simulation 2 (expected score, decision vs outcome);
- agent-type questions → Simulation 4 (five architectures);
- learning questions → Simulation 5 (Q-learning maze).

## The chapter in ten lines
1. An agent perceives through sensors and acts through actuators.
2. The agent function maps percept sequences to actions; the program implements it; the architecture runs it.
3. A rational agent maximises expected performance given its percepts and knowledge.
4. Rational ≠ omniscient ≠ successful.
5. Design the performance measure around the outcome you want; beware proxies.
6. Specify the task with PEAS.
7. Classify the environment on seven dimensions; each has a design consequence.
8. Reflex → model-based → goal-based → utility-based: each adds one ability.
9. A learning agent adds a critic, a learning element and a problem generator around any agent.
10. Q-learning corrects a guess by a fraction α of the surprise.

?? Which question type is usually hardest, and how should you practise it? || Debugging: practise by simulating programs by hand on concrete percepts, rule by rule, and checking each action against what a rational agent should do.
""",

"Review, discussion and further reading": """
These review questions are typical of what the exam asks. Answer each with a definition and a concrete example.

## How to answer the typical questions
- **Agent function vs program vs architecture:** abstract mapping vs implementing code vs device with sensors and actuators. A table-driven agent is impractical because the table needs one entry per percept sequence, which grows exponentially with the lifetime.
- **"A rational agent always succeeds":** false. Rationality maximises _expected_ performance given available information; an unlucky outcome (the braking car hit from behind) can follow a rational choice.
- **PEAS for an automated taxi**, then classify: partially observable, stochastic, sequential, dynamic, continuous, multi-agent, (mostly) known.
- **Goal vs utility:** a goal cannot choose between several plans that all reach it; utility ranks them.
- **Learning architecture:** draw the four components; the critic's standard is fixed so the agent cannot game it.
- **Poor performance measure:** e.g. a support bot rewarded for short chats ends conversations early.
- **Always-on refund agent:** use actuators (which tools), performance measure (cost of wrong refunds) and multi-agent design to set permissions and approval rules.

## Further reading
Russell and Norvig, _Artificial Intelligence: A Modern Approach_, Chapter 2, follows the same structure as this chapter. Sutton and Barto, _Reinforcement Learning: An Introduction_, Chapters 1 and 6, for Q-learning.

## What comes next
Chapter 3 opens the goal-based agent and studies its search algorithms: BFS, DFS, A* and more.

?? Why does a table-driven agent fail even for a simple robot? || The table needs one row for every possible percept sequence; with even a few percepts and a modest lifetime, the number of rows is astronomically large.
""",

"What to expect • All labs on one map": """
This map shows all the practical work of the chapter, with each block as wide as its time.

## Three groups
- **Class labs (for everybody):** five labs, about 4 h 45 min, 90 of the 100 lab marks. You fill short gaps in finished code; most marks are for predictions, numbers and reasons. Do them in order: the same robot returns in each.
- **Advanced labs (for more depth):** two labs of 90 minutes, outside the 100 marks. You build complete agents and compare them. The vacuum lab fits after Lab 3; the restaurant lab needs Lab 4 first.
- **Take-home extensions:** from 30 minutes to a small report; your lecturer tells you what to hand in. Tutorial 1 comes before Lab 1; the notebook-file agent can be done any time; the take-home task is finished after Chapter 3 because it needs search.

## How to plan your time
Finish the class labs first; they carry the marks. Use the advanced labs if the class labs felt too easy, or as revision before the exam.

?? Why should the class labs be done in order? || Because the same robot is extended in each lab; later labs assume the abilities and code from the earlier ones.
""",

"What to expect • The five class labs": """
Each row shows one class lab on the same time scale. The dark blue part, the time in which you write code, is short. Most of the time you watch, predict, test and explain.

## What each lab asks and what will surprise you
- **Lab 1, explore and build (45 min, 10 marks, about 5 lines of code).** Your robot gets stuck, and that is correct: with no memory, the same percept gives the same mistake.
- **Lab 2, rationality and PEAS (45 min, 15 marks, about 2 lines).** No route is always best. When you change the weights, the rational choice changes with them.
- **Lab 3, five architectures (75 min, 25 marks, about 5 lines).** The winner of one experiment loses another. Save every run: you need the numbers.
- **Lab 4, train an agent (75 min, 25 marks).** Learning looks hopeless at first and then improves quickly.
- **Lab 5, repair challenge.** Even the repaired robot still fails somewhere. Finding and explaining that case is part of the answer.

> Remember: The surprises are not mistakes in the lab. They are the results you are asked to explain.

?? In Lab 1, why is a stuck robot the expected result? || Because a simple reflex agent has no memory: in the same situation it always takes the same action, so it can repeat a useless move forever.
""",

"What to expect • Advanced labs": """
Two extra labs of 90 minutes for students who want more. You write more code and make more decisions than in the class labs.

## Build three vacuum agents (after Lab 3, about 14 lines)
A robot vacuum has a body but no mind; you write three minds and let them compete in the same flats:
- a **reflex** agent that reacts to dust under the robot;
- a **memory** agent that remembers, goes back and stops;
- an agent that chooses a route by **expected score** under uncertainty.
Then you score them over 40 flats. Expect a surprise: with a bad measure, a robot that leaves the flat dirty can win. Needs only Python.

## One restaurant, three waiters (after Lab 4, about 16 lines)
A waiter with rules, a waiter with a small language model, and a waiter that learns from points. Run it in Google Colab, because the model must be downloaded. Expect the language waiter to say something untrue sometimes; finding such a case is part of the lab, and it shows why a model is not automatically a reliable agent.

?? Why can a robot that leaves the flat dirty win the vacuum competition? || Because the performance measure is badly designed, for example rewarding few moves or low energy more than cleanliness; the robot then optimises the measure, not the real goal.
""",

"What to expect • Take-home extensions": """
Three tasks for home: one before the labs, one for any time, and one that leads into Chapter 3.

## Tutorial 1: agent design (before Lab 1, 30 min, no code)
Run two finished vacuum agents, compare their traces step by step, classify the world and draw the agent loop. One agent never stops by itself; find out why (hint: what does it perceive?). Hand in PEAS, the classification, the drawing and a short argument.

## An agent for notebook files (any time, about 3 lines)
Read a small agent that creates notebook files, add actions and a rename action, and keep it safe: it never overwrites an existing file. The agent refuses some requests; that is its safety rule, not a bug.

## Take-home task: search and agent analysis
Part A uses PEAS and environment properties, so you can write it now. Parts B and C need the search algorithms (BFS and others) of Chapter 3.

## Preparing a class lab at home
Every notebook has a tools file. Keep both in the same folder, run the setup cell, and look for the word _Ready_.

?? Why does the notebook-file agent refuse to overwrite files? || It is a safety rule that limits its actuators: overwriting could destroy a user's work, so that action is not allowed.
""",
}
