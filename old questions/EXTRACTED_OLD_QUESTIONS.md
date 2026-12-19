# Pokhara University Old Question Papers — OCR & Diagram Archive

Transcribed from the 19 scanned images in `old questions/` using multimodal vision OCR (preserving exact question text, marks, tables, formulas, and reconstructed tree/graph diagrams).

> **Note:** Two scans (`9.27.39` and `9.27.40`) belong to *Data Science and Machine Learning (Spring 2026)* rather than *CMP 342: Artificial Intelligence and Neural Network*. They are preserved in a separate section at the bottom for reference.  
> Several older AI&NN papers follow the **previous syllabus** (topics like Means-End Analysis, Case-Based Reasoning, Hopfield Network, Explanation-Based Learning, NLP parse trees). Papers marked **(New)** follow the current CMP 342 syllabus.

## Index of Scanned Papers

| # | Year / Semester | Course | Syllabus | Source Images |
|---|---|---|---|---|
| 1 | Fall 2025 | Artificial Intelligence and Neural Network (New) | Current (Ch 1–7) | `9.27.41 AM (2).jpeg`, `9.27.41 AM (3).jpeg` |
| 2 | Spring 2025 | Artificial Intelligence and Neural Networks (New) | Current (p. 1 only) | `9.27.42 AM.jpeg` |
| 3 | Fall 2024 | Artificial Intelligence and Neural Network (New) | Current (Ch 1–7) | `9.27.43 AM.jpeg`, `9.27.43 AM (1).jpeg` |
| 4 | Spring 2026 | Artificial Intelligence and Neural Networks | Previous | `9.27.41 AM.jpeg`, `9.27.41 AM (1).jpeg` |
| 5 | (Header clipped) | Artificial Intelligence and Neural Networks | Previous | `9.27.42 AM (1).jpeg`, `9.27.42 AM (2).jpeg` |
| 6 | Fall 2024 | Artificial Intelligence and Neural Networks | Previous | `9.27.43 AM (2).jpeg`, `9.27.44 AM.jpeg` |
| 7 | Spring 2024 | Artificial Intelligence and Neural Network | Previous | `9.27.44 AM (1).jpeg`, `9.27.44 AM (2).jpeg` |
| 8 | Fall 2023 | Artificial Intelligence and Neural Network | Previous | `9.27.45 AM.jpeg`, `9.27.45 AM (1).jpeg` |
| 9 | Spring 2023 | Artificial Intelligence and Neural Network | Previous | `9.27.45 AM (3).jpeg`, `9.27.45 AM (2).jpeg` |
| 10 | Spring 2026 | Data Science and Machine Learning | Separate Course | `9.27.39 AM.jpeg`, `9.27.40 AM.jpeg` |

---

## Paper 1 — Fall 2025 · AI and Neural Network (New)
*Sources:* `WhatsApp Image 2026-12-19 at 9.27.41 AM (2).jpeg` (p. 1), `9.27.41 AM (3).jpeg` (p. 2)  
*Full Marks: 100 · Pass Marks: 45 · Time: 3 hrs*

- **1. a) [7] (Ch 1):** What is AI? Have you ever used any technology with AI? Why do you think that it has intelligence? Justify. Discuss the ethical implications of Artificial Intelligence (AI) in society, focusing on its impact on employment, privacy, and security.
- **1. b) [8] (Ch 2):** What is agent and environment? Explain the PEAS components. Select your own example if necessary to support the PEAS components.
- **2. a) [7] (Ch 3):** What is well defined problem and ill-defined problems? Represent the State Space for the following problem:
  > You are given two jugs: a 4-liter jug and a 3-liter jug, along with a pump that provides an unlimited supply of water. There are no measurement markings on either jug, and you can pour water onto the ground if necessary. How can you measure exactly 2 liters of water in the 4-liter jug?
- **2. b) [8] (Ch 3):** Differentiate between the Hill Climbing and A\* Search algorithms.  
  **OR**  
  Explain the genetic algorithm. Use this algorithm to optimization problem where goal is to maximize the function `f(x) = x^2`, where `x` is an integer between `0` to `31`. (Choose the population size to be 4.)
- **3. a) [7] (Ch 4):** Define inference and resolution. Consider the following statements:
  1. All humans are mortal
  2. Socrates is a human  
  Using resolution principle to prove that: **Socrates is mortal**.
- **3. b) [8] (Ch 5):** Explain the architecture of expert systems and discuss their applications in real-world scenarios.
- **4. a) [7] (Ch 6):** What is machine learning. Compare and contrast Supervised Learning, Unsupervised Learning, and Reinforcement Learning, highlighting their key characteristics, use cases, and examples.
- **4. b) [8] (Ch 6/7):** Briefly discuss the concepts of neural network architecture such as feed forward, convolution and recurrent.
- **5. a) [8] (Ch 6):** A multi-class classification model is used to classify images into three categories: Class A, Class B, and Class C. The confusion matrix obtained after testing the model on 600 samples is shown below:

  | Actual \ Predicted | Class A | Class B | Class C |
  |---|---:|---:|---:|
  | **Class A** | 150 | 25 | 15 |
  | **Class B** | 20 | 130 | 30 |
  | **Class C** | 10 | 35 | 155 |

  *(Note: table values sum to 190 + 180 + 200 = 570, though prompt states 600 samples — verify sum when solving!)*
  - i. Calculate the overall accuracy of the model.
  - ii. For each class (A, B, and C), calculate the precision, recall and F1 score.
  - iii. Identify which class the model performs worst on and justify your answer using numerical values.  
  **OR**  
  Discuss overfitting and underfitting. Explain how regularization techniques like L1, L2, Dropout, and Batch Normalization help address these issues.
- **5. b) [7] (Ch 7):** Explain the structure of a Convolutional Neural Network (CNN) and describe the function of its key components: Convolution layers, Pooling layers, and fully connected layers. Discuss the applications of CNNs in image processing and computer vision, providing real-world examples where CNNs are effectively used.
- **6. a) [8] (Ch 7):** Describe the basic structure and functioning of a Recurrent Neural Network (RNN). How do Long Short-Term Memory (LSTM) networks and Gated Recurrent Units (GRU) address the limitations of traditional RNNs?
- **6. b) [7] (Ch 3 / Ch 7):** Differentiate between the transfer learning and pretrained models. Also explain BFS and DFS search algorithm with suitable example.
- **7. Write short notes on: (Any two) [2×5]:**
  - a) Perceptron *(Ch 6)*
  - b) Synapse *(Ch 6)*
  - c) Semantic Net and Frames *(Ch 4)*

---

## Paper 2 — Spring 2025 · AI and Neural Networks (New) — Page 1 only
*Source:* `WhatsApp Image 2026-12-19 at 9.27.42 AM.jpeg`  
*Full Marks: 100 · Pass Marks: 45 · Time: 3 hrs*

- **1. a) [7] (Ch 1):** Define Artificial Intelligence. With reference to Turing Test can we infer that machine possesses Intelligence. Justify your answer.
- **1. b) [8] (Ch 2):** Define the term "task environment" and describe the PEAS framework for a Self-Driving Car.
- **2. a) [8] (Ch 3):** How are informed search methods more efficient than uninformed search? Explain the A star search with suitable example.
- **2. b) [7] (Ch 3):** You know the hill climbing search does not [go] down hill to choose the worse neighbour. How does the simulated annealing resolve this problem to achieve the global maximum solution? Explain.
- **3. a) [7] (Ch 4):** What are the drawback of Propositional Logic. Consider the following given premise:
  - `Mother(Kiran, Sachin)`
  - `Alive(Kiran)`
  - `Alive(Sachin)`
  - `Mother(x, y) → Parent(x, y)`
  - `Parent(x, y) ∧ Alive(x) → Older(x, y)`  
  Prove `Older(Kiran, Sachin)` by using Resolution proof.  
  **OR**  
  What is a Bayesian Network (Belief Network)? Discuss how it helps in modeling and reasoning under uncertainty. Support your explanation with an example and relevant mathematical formulation.
- **3. b) [8] (Ch 4/5):** Explain the two inference mechanisms forward chaining and backward chaining with suitable examples in detail.
- **4. a) [7] (Ch 6):** Describe the learning process in artificial neural networks with an example. *(continues on missing page 2)*

---

## Paper 3 — Fall 2024 · AI and Neural Network (New)
*Sources:* `WhatsApp Image 2026-12-19 at 9.27.43 AM.jpeg` (p. 1), `9.27.43 AM (1).jpeg` (p. 2)  
*Full Marks: 100 · Pass Marks: 45 · Time: 3 hrs*

- **1. a) [7] (Ch 1):** What is AI? How can AI system like Deepseek help human? Discuss the ethical implications of Artificial Intelligence (AI) in society, focusing on its impact on employment, privacy, and security.
- **1. b) [8] (Ch 2):** Differentiate between Goal based intelligent agent and Utility based intelligent agent with appropriate example.
- **2. a) [7] (Ch 3):** What is state space of a problem? Represent the State Space for the following problem:
  > You are given two jugs: a 4-liter jug and a 3-liter jug, along with a pump that provides an unlimited supply of water. There are no measurement markings on either jug, and you can pour water onto the ground if necessary. How can you measure exactly 2 liters of water in the 4-liter jug?
- **2. b) [8] (Ch 3):** The greedy best-first search is not complete. It may stuck in a loop. What is the reason behind this? How can you overcome this problem? Explain with example.  
  **OR**  
  What is the multi-agent environment? Explain the role of alpha (α) and beta (β) for optimizing Min-Max algorithm with an appropriate example.
- **3. a) [7] (Ch 4):** How does probabilistic reasoning, specifically Bayesian networks, help in reasoning under uncertainty? While watching a game of the Nepal Premier League in a cafe, you observe someone who is supporting Janakpur Bolts in the game. Using Bayes' Rule, calculate the probability that they were actually born within 30 miles of Janakpur. Assume that:
  - The probability that a randomly selected person in a typical local bar environment is born within 30 miles of Janakpur is `1/29`.
  - The chance that a person born within 30 miles of Janakpur actually supports Janakpur Bolts is `7/19`.
  - The probability that a person not born within 30 miles of Janakpur supports Janakpur Bolts is `1/19`.
- **3. b) [8] (Ch 5):** What is the role of knowledge engineer in knowledge acquisition for an expert system? Explain in detail.
- **4. a) [7] (Ch 6):** Explain Supervised learning and Unsupervised learning algorithm based on their learning models with appropriate examples.
- **4. b) [8] (Ch 6):** How does an artificial neuron is inspired from the biological neuron? Explain in detail.
- **5. a) [7] (Ch 6):** What is Feedforward Neural network? Explain backpropagation in training neural network in detail with an appropriate example.
- **5. b) [8] (Ch 6):** How is the performance of any machine learning model evaluated? Describe any two evaluation methods in detail.  
  **OR**  
  What is the purpose of a loss function in training a neural network? How does it influence the optimization process during backpropagation? Explain with an example.
- **6. a) [5] (Ch 7):** Explain the structure of a Convolutional Neural Network (CNN) in detail.
- **6. b) [10] (Ch 7):** What is recurrent Neural Network (RNN)? How do Long Short-Term Memory (LSTM) networks and Gated Recurrent Units (GRU) address the limitations of traditional RNNs? Explain in detail.
- **7. Write short notes on: (Any two) [2×5]:**
  - a) Genetic Algorithm *(Ch 3)*
  - b) Semantic Net and Frames *(Ch 4)*
  - c) Resolution in predicate logic *(Ch 4)*

---

## Paper 4 — Spring 2026 · AI and Neural Networks (Previous Syllabus)
*Sources:* `WhatsApp Image 2026-12-19 at 9.27.41 AM.jpeg` (p. 1), `9.27.41 AM (1).jpeg` (p. 2)

- **1. a) [7] (Ch 3):** What is Means-end analysis? Explain in detail.
- **1. b) [8] (Ch 3):** How is a problem solved using Production Rule System. Explain with the water-jug problem.
- **2. a) [7] (Ch 3):** What is a genetic algorithm? Explain the working of genetic algorithms with examples.
- **2. b) [8] (Ch 4):** How does Semantic Net differ from Frames? Construct a frame with the following descriptions:
  > Mitthu is a cat. Jerry is a rat. Pukke is a penguin. Penguin is a bird. Cat and rat are mammals. Both birds and mammals are animals. Birds have legs and flies. Mammals have limbs and legs. Some animal flies and some do not. Mitthu and Pukke are friends.
- **3. a) [7] (Ch 1):** What is intelligence, and what are its types? Explain the fundamental components that comprise the intelligence.
- **3. b) [8] (Ch 3):** Complete the following tree using standard notations used for min-max tree. Also, determine the nodes to be pruned using alpha-beta pruning algorithm to find alpha-cutoff and beta-cutoff.

  **Diagram (Reconstructed 14-Leaf Game Tree):**
  ```text
  Level 0 (MAX):                       [ Root ]
                       ___________________|___________________
                      /                   |                   \
  Level 1 (MIN):   [MIN-1]             [MIN-2]             [MIN-3]
                   /     \            /   |   \            /     \
  Level 2 (MAX): [M1]   [M2]       [M3] [M4] [M5]       [M6]    [M7]
                 /  \   /  \       / \  / \  / \        /  \    /  \
  Level 3:      5    2 7    2     2   1 8  2 6  3      5    1  4    3
  ```
  ```mermaid
  graph TD
    R["MAX: Root"] --> N1["MIN-1"] & N2["MIN-2"] & N3["MIN-3"]
    N1 --> M1["MAX-1"] & M2["MAX-2"]
    N2 --> M3["MAX-3"] & M4["MAX-4"] & M5["MAX-5"]
    N3 --> M6["MAX-6"] & M7["MAX-7"]
    M1 --> L1["5"] & L2["2"]
    M2 --> L3["7"] & L4["2"]
    M3 --> L5["2"] & L6["1"]
    M4 --> L7["8"] & L8["2"]
    M5 --> L9["6"] & L10["3"]
    M6 --> L11["5"] & L12["1"]
    M7 --> L13["4"] & L14["3"]
  ```

- **4. a) [8] (Ch 4):** How do you handle decision making from uncertainty? Explain Bayesian Network and how it helps to make decisions.
- **4. b) [7]:** Explain learning by analogy with examples.
- **5. a) [8] (Ch 6):** Differentiate between overfitting and underfitting? Explain the use of elastic net model which reduces overfitting.
- **5. b) [7] (Ch 4/5):** Differentiate between procedural and declarative knowledge with examples. List out some knowledge elicitation techniques.
- **6. a) [7] (NLP):** Explain the steps involve in NLP. Construct a parse tree for the sentence "The white dog crossed the road."
- **6. b) [8] (Ch 6):** What is Radial basis function? Where are these used? Explain with an example.
- **7. Write short notes on: (Any two) [2×5]:**
  - a) State space representation *(Ch 3)*
  - b) Hopfield Network *(Ch 6)*
  - c) Explanation Based Learning

---

## Paper 5 — Year Clipped · AI and Neural Networks (Previous Syllabus)
*Sources:* `WhatsApp Image 2026-12-19 at 9.27.42 AM (1).jpeg` (p. 1), `9.27.42 AM (2).jpeg` (p. 2)

- **1. a) [8] (Ch 3):** What is a well-defined problem? Describe the general problem-solving process with an example of the Tower of Hanoi problem.
- **1. b) [7] (Ch 2):** Describe about Intelligent Agent system. Also write about various types of such system.
- **2. a) [8] (Ch 4):** Among semantic net and frame system, which one do you prefer and why? Construct a frame system with following description:
  > Luna is a dog. Max is a rabbit. Coco is a parrot. Parrot is a bird. Dog and rabbit are mammals. Both birds and mammals are animals. Birds have wings and can fly. Mammals have legs and fur. Some animals can fly, while others cannot. Luna and Coco are neighbors.
- **2. b) [7] (Ch 5):** Explain the concept of **Case-Based Reasoning (CBR)**. How is it different from rule-based reasoning?
- **3. a) [8] (Ch 3):** What is state space? Represent the State Space for the following problem:
  > A farmer needs to transport a goat, a wolf, and a cabbage across a river using a small boat that can carry only the farmer and one item at a time. If the wolf and the goat are left alone together without the farmer, the wolf will eat the goat. If the goat and the cabbage are left alone together without the farmer, the goat will eat the cabbage.
- **3. b) [7] (Ch 6):** Explain the architecture and working of a **Neural Network**. Describe the role of perceptrons and backpropagation in training.
- **4. a) [8]:** Explain the concept of learning by analogy with a relevant example. How can machines leverage this type of learning to improve their problem-solving capabilities?
- **4. b) [7] (Ch 3 / Ch 4–5):** Explain the concept of Means-End Analysis. How is it used in AI planning systems? What is **Forward and Backward Chaining** in rule-based systems? Compare their working principles with suitable diagrams.
- **5. a) [8] (Ch 6):** Describe the architecture and functioning of a Hopfield Network. How does it utilize Content Addressable Memory principles, and what are its typical applications in artificial intelligence?
- **5. b) [7] (Ch 6):** Compare and contrast a multi-layer feedforward neural network with a single-layer feedforward neural network. Describe the learning process in each and provide a relevant example illustrating their application.
- **6. a) [8] (Ch 5):** Describe the architecture of an Expert System. Explain knowledge acquisition and inference mechanism used.
- **6. b) [7] (NLP):** Explain different levels of Natural Language Processing (NLP) — lexical, syntactic, semantic, discourse integration *(printed as "disclosure integration")* and pragmatic. Illustrate with examples.
- **7. Write short notes on: (Any two) [2×5]:**
  - a) Predicate logic *(Ch 4)*
  - b) Human Intelligence Vs Engineering Performance *(Ch 1)*
  - c) Adaline Network *(Ch 6)*

---

## Paper 6 — Fall 2024 · AI and Neural Networks (Previous Syllabus)
*Sources:* `WhatsApp Image 2026-12-19 at 9.27.43 AM (2).jpeg` (p. 1), `9.27.44 AM.jpeg` (p. 2)

- **1. a) [7] (Ch 3):** What is a production system? Explain in detail.
- **1. b) [8] (Ch 1):** What is intelligence? List the types of intelligence. Explain the various component of intelligence.
- **2. a) [7] (Ch 4):** Represent the following sentences in predicate logic and convert them into FOL sentences:
  - i. Isla is not a chef.
  - ii. Paras is secretary of CAN.
  - iii. Some players are lazy.
  - iv. Everyone is younger than his coach.
  - v. Issac loves green apple.
  - vi. Players getting high scores gets selected in team.
  - vii. Every trained players are short-listed.
- **2. b) [8] (Ch 4):** Create a Semantic Net and Frame system with following description:
  > Ruby is a dog. Tommy is a tiger. Coco is a parrot. Parrot is a bird. Dog and tiger are mammals. Both birds and mammals are animals. Birds have feathers and can fly. Mammals have fur and walk. Some animals live on land, and some live in water. Ruby and Coco are best friends.
- **3. a) [7] (Ch 4):** Suppose while you are searching good restaurants, you found two restaurants with their claiming on their advertisement: One is saying "Good food is not cheap" and another is saying "Cheap food is not good". Use the propositional logic to check whether they both are saying the same or different.
- **3. b) [8] (Ch 3):** What do you mean by constraint satisfaction problem? How are such problems solved? Explain with an appropriate example.
- **4. a) [7]:** Explain the explanation based learning with the concept of an object cup.
- **4. b) [8] (Ch 6):** What is unsupervised machine learning model? How is it trained with data? Explain in detail.
- **5. a) [8] (Ch 6):** Describe the basic structure of an artificial neural network in detail. Also show how a neuron computes an output assuming the inputs, bias and activation function.
- **5. b) [7] (Ch 6):** What is Hopfield Network? Explain its basic structure.
- **6. a) [7] (Ch 5):** Define knowledge acquisition. Explain the knowledge elicitation process to build an expert system in detail.
- **6. b) [8] (NLP):** Describe different phases of Natural Language Processing in brief.
- **7. Write short notes on: (Any two) [2×5]:**
  - a) MYCIN *(Ch 5)*
  - b) Bayesian Network *(Ch 4)*
  - c) Learning by analogy

---

## Paper 7 — Spring 2024 · AI and Neural Network (Previous Syllabus)
*Sources:* `WhatsApp Image 2026-12-19 at 9.27.44 AM (1).jpeg` (p. 1), `9.27.44 AM (2).jpeg` (p. 2)

- **1. a) [7] (Ch 3):** Explain about Means End Analysis with appropriate example.
- **1. b) [8] (Ch 3):** Define State Space representation in problem-solving. Illustrate the use of the Production Rule System to solve the water jug problem where agents need to measure exactly 2L using only 4L and 3L jug.
- **2. a) [8] (Ch 1):** What are the components of intelligence? State and explain the criteria the machine must meet to pass the Turing Test.
- **2. b) [7] (Ch 4):** Represent the following sentences using FOPL sentences. Also rewrite them in prolog statements:
  - i. Apples are food.
  - ii. Alice likes all kinds of food.
  - iii. Bob eats peanuts and is still alive.
  - iv. Some kids are stubborn.
  - v. Everyone is younger than his father.
  - vi. You can fool all of the people all of the time.
  - vii. All black mushrooms are poisonous.
- **3. a) [7] (Ch 4):** Consider the following statements:  
  "If you send me an e-mail message then I will finish writing the program", "If you do not send me an e-mail message then I will go to sleep early", and "If I go to sleep early then I will wake up feeling refreshed". Using propositional logic, derive the conclusion "If I do not finish writing the program then I will wake up feeling refreshed".
- **3. b) [8] (Ch 4):** What are Bayesian networks? Explain with an example.
- **4. a) [8] (Ch 6):** How do machines learn? Differentiate between supervised learning and unsupervised learning in machine learning with relevant examples.
- **4. b) [7]:** Describe the Explanation Based Learning with an example of an object "cup".  
  **OR**  
  What is learning by analogy? Explain in detail with examples.
- **5. a) [7] (Ch 6):** Explain how artificial neural networks are inspired by biological neural networks. Highlight the key similarities and differences between ANN and BNN.
- **5. b) [8] (Ch 6):** What is a perceptron? Discuss and demonstrate the learning algorithm of perceptron with the example of logical AND.
- **6. a) [7] (Ch 6):** What is the use of the back propagation algorithm? Explain the steps of the back-propagation algorithm in detail.
- **6. b) [8] (Ch 5):** Why is an Expert System needed? Explain any two knowledge acquisition methods.  
  **OR**  
  Define NLU and NLG. Draw a parse tree for "The quick brown fox jumps over the lazy dog".
- **7. Write short notes on: (Any two) [2×5]:**
  - a) Forward and Backward Chaining *(Ch 4/5)*
  - b) Genetic Algorithms *(Ch 3)*
  - c) Radial Basis Function *(Ch 6)*

---

## Paper 8 — Fall 2023 · AI and Neural Network (Previous Syllabus)
*Sources:* `WhatsApp Image 2026-12-19 at 9.27.45 AM.jpeg` (p. 1), `9.27.45 AM (1).jpeg` (p. 2)

- **1. a) [7] (Ch 3):** What is Means-end analysis? Explain in detail.
- **1. b) [8] (Ch 3):** There are two water jugs. One is a 4-litre and another is a 3-litre. There is no any measurement marking in the jugs. There is a pump available to fill the jugs with water. How can you exactly get 2 litres of water in a 4-litre jug? Formulate the given problem and find the solution using production rule system.
- **2. a) [8] (Ch 1):** What is intelligence, and what are its types? Explain the fundamental components that comprise the intelligence.
- **2. b) [7] (Ch 4):** Represent the following statements in predicate logic:
  - i. All students are programmers.
  - ii. No student buys an expensive book.
  - iii. Not all students like every lecture.
  - iv. Everyone is a friend of someone.
  - v. Ram is the father of Luv and Kush.
  - vi. Nima has at least one sister.
  - vii. Not all black mushrooms are poisonous.
- **3. a) [8] (Ch 3):** How does A\* search differ from Best First search? Explain in detail.
- **3. b) [7] (Ch 4):** Why do we need to reason under uncertainty? Explain Bayesian network with example.
- **4. a) [8]:** Explain learning by analogy with examples.
- **4. b) [7] (Ch 3):** Explain in detail how the Genetic Algorithm works.
- **5. a) [7] (Ch 6):** "The concept of artificial neural network has been inspired from [biological neural network]..." *(bottom clipped)*
- **5. b) [8] (Ch 6):** What is a perceptron? Explain the perceptron learning algorithm with reference to AND logic.
- **6. a) [7] (Ch 4/5):** Differentiate between procedural and declarative knowledge with examples. List out some knowledge elicitation techniques.
- **6. b) [8] (NLP):** Explain the steps involve in NLP. Construct a parse tree for the sentence "The white dog crossed the road."
- **7. Write short notes on: (Any two) [2×5]:**
  - a) Semantic networks *(Ch 4)*
  - b) State space representation *(Ch 3)*
  - c) Forward and backward chaining *(Ch 4/5)*

---

## Paper 9 — Spring 2023 · AI and Neural Network (Previous Syllabus)
*Sources:* `WhatsApp Image 2026-12-19 at 9.27.45 AM (3).jpeg` (p. 1), `9.27.45 AM (2).jpeg` (p. 2 — minimax tree)

- **1. a) [7] (Ch 3):** Explain about Means End Analysis with appropriate example.
- **1. b) [8] (Ch 1):** What are the types of intelligence? Briefly describe the components of intelligence.
- **2. a) [8] (Ch 4):** What are the different methods of knowledge representation in AI? Write the semantic net for the following paragraph:
  > Tom is an instance of a dog. Tom caught a cat. Tom is owned by Roshan. Tom is brown in colour. Dogs like bones. The dog sat on the mat. A dog is a mammal. A cat is an instance [of] animal. All mammals are animals. Mammals have fur.
- **2. b) [7] (Ch 4):** Represent the following sentences using FOPL sentences. Also rewrite them in prolog statements:
  - i. Apples are food.
  - ii. Alice likes all kinds of food.
  - iii. Bob eats peanuts and is still alive.
  - iv. Some kids are stubborn.
  - v. Everyone is younger than his father.
  - vi. You can fool all of the people all of the time.
  - vii. All black mushrooms are poisonous.
- **3. a) [7] (Ch 4):** "If you send me an e-mail message then I will finish writing the program", "If you do not send me an e-mail message then I will go to sleep early", and "If I go to sleep early then I will wake up feeling refreshed". Lead to the conclusion "If I do not finish writing the program then I will wake up feeling refreshed". Prove by using propositional logic.
- **3. b) [8] (Ch 3):** *(From page 2)* Complete the 14-leaf MIN-MAX tree (same diagram as Paper 4, Q3b: leaves `[5, 2, 7, 2, 2, 1, 8, 2, 6, 3, 5, 1, 4, 3]`) / What is Informed Search Technique? Explain A\* Search with an appropriate example.
- **4. a) [7]:** What is machine learning? Explain the explanation based learning in brief.
- **4. b) [8] (Ch 3):** How does a genetic algorithm works? Explain in detail.
- **5. a) [7] (Ch 6):** Define an artificial neural network. Explain how a simple neural network with input, weight, activation function and threshold works with its diagram.
- **5. b) [8] (Ch 6):** Explain Perceptron Training Algorithm with reference to training a logical AND gate.
- **6. a) [7] (Ch 5):** What do you mean by Expert system? Explain the knowledge acquisition in expert system in detail.
- **6. b) [8] (NLP):** Discuss the challenges in Natural Language Understanding. Also draw a parse tree for "The bird is flying above the clouds."
- **7. Write short notes on: (Any two) [2×5]:**
  - a) Means-end Analysis *(Ch 3)*
  - b) Semantic Network *(Ch 4)*
  - c) Case-based Reasoning *(Ch 5)*

---

## Separate Course Scan — Spring 2026 · Data Science and Machine Learning
*Sources:* `WhatsApp Image 2026-12-19 at 9.27.39 AM.jpeg` (p. 1), `9.27.40 AM.jpeg` (p. 2)  
*(Included here for completeness; **not** part of CMP 342 except evaluation metrics / overfitting overlap.)*

- **1. a) [7]:** Compare the term Data Science and Machine Learning. Describe the different types of data with an example. **OR** Describe how Data Science improves decision making in different industries. Give examples.
- **1. b) [8]:** Why is data preprocessing crucial in data analytics. What are the different techniques of handling missing data? Explain.
- **2. a) [7]:** Explain the need of hypothesis testing in data science. What are the different types of data visualization techniques? Explain.
- **2. b) [8]:** Explain how One-Hot Encoding and Label Encoding deals with categorical data in machine learning. Provide an example to illustrate.
- **3. a) [8]:** What are the different techniques for identifying trends in time series data? Calculate the Spearman's Rank correlation for the following data:

  | Distance (km) | 50 | 175 | 250 | 375 | 425 | 585 | 720 | 810 | 875 | 950 |
  |---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
  | **Price (Rs in lakh)** | 1.8 | 1.25 | 2.0 | 1.0 | 1.10 | 1.2 | 0.8 | 0.6 | 1.05 | 0.85 |

- **3. b) [7]:** Explain the ETL process in data engineering? Also Explain the steps involved in PCA and why is it necessary?
- **4. a) [7]:** What is the purpose of the least square's method in linear regression, and how does it help in fitting the best fitting line to the data? **OR** What is margin in SVM? Why is maximizing it important for classification? Explain with necessary figure.
- **4. b) [8]:** For the given data, compute two clusters using K-means algorithm where initial cluster centers are `(1.0, 1.0)` and `(5.0, 7.0)`. Execute for two iterations.

  | Record Number | A | B |
  |---|---:|---:|
  | R1 | 1.0 | 1.0 |
  | R2 | 1.5 | 2.0 |
  | R3 | 3.0 | 4.0 |
  | R4 | 5.0 | 7.0 |
  | R5 | 3.5 | 5.0 |
  | R6 | 4.5 | 5.0 |
  | R7 | 3.5 | 4.5 |

- **5. a) [7]:** Compare LOF and Random Forest for Anomaly Detection? Explain density based clustering method.
- **5. b) [8]:** How does a confusion matrix contribute to the evaluation of a classification model's performance, and what are the definitions of True Positive, False Positive, True Negative, and False Negative?
- **6. a) [7]:** What is K-fold cross-validation, and how does it improve model evaluation compared to a single train-test split?
- **6. b) [8]:** What are the implications of data misuse? What are the possible data protection laws and legal issues that should be incorporated by the government of Nepal?
- **7. Write short notes on: (Any two) [2×5]:**
  - a) Normalization and Standardization
  - b) Overfitting and Underfitting
  - c) Dependent and Independent Variables
