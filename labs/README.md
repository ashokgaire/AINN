# CMP 342 labs

Artificial Intelligence and Neural Network · BE Software Engineering, NCIT

This folder contains everything you need for the labs. You can copy it to any computer. Keep the files of a chapter together: a lab notebook needs its tools file, for example `ch2_lab1_tools.py` or `ch7_lab1_tools.py`, in the same folder.

**Before your first lab:** read [Setup and working method](02_Intelligent_Agents/guides/00_Setup_and_Working_Method.md).

| Chapter | Notebooks | Extra libraries |
|---|---|---|
| 1 Introduction to AI | [Tutorial 1: AI and society](01_Introduction_to_AI/Tutorial_01_AI_and_Society.ipynb) | none |
| 2 Intelligent agents | [Student guides and all notebooks](02_Intelligent_Agents/guides/README.md): Tutorial 1, Labs 1 to 5, three extensions | Lab 4: `gymnasium`, `matplotlib`, `numpy`. The extensions are listed in their guides |
| 3 Problem solving and search | [Lab 1: BFS, DFS, IDS](03_Problem_Solving_and_Search/Lab_01_Uninformed_Search_BFS_DFS_IDS.ipynb) · [Lab 2: greedy and A*](03_Problem_Solving_and_Search/Lab_02_Informed_Search_Greedy_and_A_Star.ipynb) · [Lab 3: local search](03_Problem_Solving_and_Search/Lab_03_Local_Search_Hill_Climbing_Annealing_Genetic.ipynb) · [Lab 4: minimax and alpha–beta](03_Problem_Solving_and_Search/Lab_04_Adversarial_Search_Minimax_and_Alpha_Beta.ipynb) · [Extension: small graph](03_Problem_Solving_and_Search/extensions/Extension_Search_on_a_Small_Graph.ipynb) | none |
| 4 Knowledge and reasoning | [Lab 1: logic and Bayesian reasoning](04_Knowledge_Representation_and_Reasoning/Lab_01_Logic_and_Bayesian_Reasoning.ipynb) in Python, **or** the [Prolog option](04_Knowledge_Representation_and_Reasoning/Lab_01_Logic_and_Bayesian_Reasoning_Prolog.ipynb) | Python: none. Prolog option: the program [SWI-Prolog](https://www.swi-prolog.org/download/stable) (Colab installs it by itself) |
| 5 Expert systems | [Lab 1: forward and backward chaining, frames](05_Expert_Systems/Lab_01_Expert_System_Forward_Backward_Chaining_Frames.ipynb) | none |
| 6 Neural networks | [Lab 1: neural networks from scratch](06_Artificial_Neural_Networks/Lab_01_Neural_Networks_from_Scratch.ipynb) · [Lab 2: bug prediction, evaluation, regularization](06_Artificial_Neural_Networks/Lab_02_Bug_Prediction_Evaluation_and_Regularization.ipynb) | `numpy` |
| 7 Deep learning | [Lab 1: CNN, digit recognition](07_Deep_Learning/Lab_01_CNN_Digit_Recognition.ipynb) · [Lab 2: RNN and LSTM, load forecasting](07_Deep_Learning/Lab_02_RNN_LSTM_Server_Load_Forecasting.ipynb) | `numpy`, `torch`; Lab 1 also `scikit-learn` |

## Install the packages of a lab

Every notebook has its own requirements file in the same folder. Its name starts like the tools file, for example `ch2_lab4_requirements.txt`. In Google Colab you do not need it.

Open a terminal in the folder of the notebook, activate your environment and run, for example:

```bash
python -m pip install -r ch2_lab4_requirements.txt
```

The files in `extensions/` are `vacuum_requirements.txt`, `restaurant_requirements.txt`, `notebook_file_agent_requirements.txt` and `small_graph_requirements.txt`. To prepare Chapters 6 and 7 together, you can also use [`requirements-labs.txt`](requirements-labs.txt) in this folder.
# NCIT
# NCIT
