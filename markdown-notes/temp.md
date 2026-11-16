Your Syllabus2Schedule architecture can actually become much more impressive if you move beyond ANN and incorporate classical AI, probabilistic models, optimization algorithms, graph algorithms, and reinforcement learning.

In fact, I would recommend not making ANN the centre of the entire project. ANN should handle one specific task—answer evaluation—while other algorithms handle diagnosis, scheduling, knowledge mapping, and adaptation.

Here are the algorithms that fit your project particularly well.

# 1. Algorithms you can use instead of or alongside ANN

## A. Student competency and diagnostic algorithms

These are arguably the most important for your project.

|Algorithm|Purpose in Syllabus2Schedule|Why useful|
|---|---|---|
|Bayesian Knowledge Tracing (BKT)|Estimate mastery of each concept|Tracks probability of knowing a concept|
|Item Response Theory (IRT)|Estimate student ability and question difficulty|Makes testing adaptive|
|Elo Rating System|Update student skill levels after every question|Lightweight and computationally efficient|
|Exponential Moving Average (EMA)|Track recent performance|Detects improvement or deterioration|
|Decision Trees|Classify conceptual weaknesses|Interpretable diagnostic decisions|
|Random Forest|Identify patterns in student mistakes|More robust classification|

1. Bayesian Knowledge Tracing (BKT)

Highly recommended

- Calculates the probability that a student has mastered a concept.
    
- Updates that probability after every correct or incorrect response.
    
- Can work without neural networks.
    

2. Item Response Theory (IRT)

- Estimates student ability and question difficulty.
    
- Selects questions appropriate to the student's current level.
    
- Prevents repeatedly giving questions that are too easy or too difficult.
    

3. Elo Rating Algorithm

- Maintains a numerical competency score for each topic.
    
- Updates ratings after each assessment.
    
- Very lightweight and easy to implement in C++.
    

## B. Knowledge graph and prerequisite algorithms

Your DAG architecture is already a strong foundation. You can make it more intelligent with these algorithms.

|Algorithm|Application|
|---|---|
|Topological Sorting|Determine the correct order of studying concepts|
|BFS|Find prerequisite concepts connected to a weak topic|
|DFS|Trace dependency chains backward|
|Dijkstra's Algorithm|Find the lowest-cost learning path|
|A* Search|Find an efficient path toward a learning goal|
|PageRank|Identify highly influential foundational concepts|
|Transitive Reduction|Remove redundant prerequisite edges|

My recommendation: BFS + Topological Sorting + A.*

Example:

Suppose a student struggles with Quadratic Equations.

Example prerequisite graph

Basic Arithmetic

Algebraic Expressions

Linear Equations

Quadratic Equations

Weak concept detected

Illustrative dependency chain, not a mandatory curriculum order.

Your system can traverse backward and discover that the actual problem is algebraic manipulation rather than quadratic equations themselves.

That's a meaningful AI-assisted educational feature.

## C. Dynamic scheduling and optimization algorithms

This is where you can make your application stand out.

|Algorithm|Application|
|---|---|
|Genetic Algorithm (GA)|Generate optimized study schedules|
|Simulated Annealing|Improve an existing schedule|
|Greedy Algorithm|Allocate time to the highest-priority concepts|
|Knapsack Algorithm|Select study tasks within available time|
|Constraint Satisfaction Problem (CSP)|Prevent scheduling conflicts|
|Linear Programming|Optimize time allocation under constraints|
|Reinforcement Learning (Q-Learning)|Learn which scheduling decisions work best|

1. Genetic Algorithm (GA)

Best advanced addition

- Generates multiple candidate timetables.
    
- Evaluates each based on fatigue, deadlines, weak concepts and available hours.
    
- Uses selection, crossover and mutation to improve schedules.
    

2. Q-Learning

- Learns which scheduling adjustments lead to better outcomes.
    
- Can learn whether a student benefits from shorter sessions, longer breaks or additional revision.
    
- Uses reward feedback from subsequent performance.
    

3. Knapsack Algorithm

- Selects the most valuable study tasks within a fixed daily time budget.
    
- Useful when a student has limited study hours and several competing deadlines.
    

## D. Algorithmic question generation (DPP engine)

You don't necessarily need an LLM or ANN to generate practice questions.

Consider these algorithms:

|Algorithm|Application|
|---|---|
|Parameterized Template Generation|Generate different versions of questions|
|Constraint-Based Generation|Ensure generated questions satisfy mathematical rules|
|Symbolic Algebra|Generate and validate mathematical expressions|
|Randomized Backtracking|Construct valid problems under constraints|
|Monte Carlo Sampling|Generate varied problem parameters|
|Grammar-Based Generation|Generate questions from predefined linguistic structures|

For example, your engine can generate:

- 2x+5=152x+5=15
    
- 3x+7=223x+7=22
    
- 5x−4=215x-4=21
    

All three test the same underlying competency but have different parameters.

You can also use symbolic algebra to automatically verify the correct answer.

# 2. My recommended final algorithm stack

If I were designing Syllabus2Schedule for a national-level science exhibition, I would use this combination:

Recommended architecture

1. Syllabus Parser

Text extraction + NLP + rule-based parsing

2. Knowledge Graph Engine

DAG + BFS + DFS + Topological Sorting

3. Diagnostic Intelligence

BKT + IRT + Elo Rating

4. Answer Evaluation

ANN + Rule-Based Evaluation + Symbolic Matching

5. Adaptive DPP Engine

Parameterized Generation + Constraint Satisfaction

6. Schedule Optimization

Genetic Algorithm + Knapsack + CSP

7. Adaptive Feedback Loop

EMA + Q-Learning (optional)

# 3. Which algorithms should you actually implement in C++?

Don't implement 15 algorithms just to make the project sound sophisticated. Implement a smaller number properly and demonstrate their real contribution.

My suggested priority:

|Priority|Algorithm|Difficulty|
|---|---|---|
|1|BFS + Topological Sorting|Easy|
|2|Bayesian Knowledge Tracing|Medium|
|3|Elo Rating|Easy|
|4|Item Response Theory|Medium|
|5|Genetic Algorithm|Medium–Hard|
|6|Knapsack DP|Medium|
|7|ANN|Medium–Hard|
|8|Q-Learning|Hard|

One particularly interesting combination: BKT + Genetic Algorithm + DAG.

Why?

- DAG identifies what the student needs to learn.
    
- BKT estimates how well they know it.
    
- Genetic Algorithm decides when and how long they should study it.
    

Together, these form a coherent adaptive learning system rather than a collection of unrelated algorithms.

# 4. One more idea that could make the project genuinely innovative

Consider introducing a Cognitive Fatigue Prediction Algorithm.

Instead of scheduling based only on marks, estimate the student's learning efficiency using:

- Recent consecutive study duration.
    
- Accuracy deterioration.
    
- Response time.
    
- Error frequency.
    
- Break duration.
    
- Historical performance at different times of day.
    

You could initially implement this using a weighted scoring model and EMA, rather than claiming to predict actual mental fatigue with an unvalidated model.

The scheduler could then shorten sessions or introduce breaks when performance patterns indicate declining efficiency.

This would directly connect the project to its stated objective of reducing student burnout.

## 5. My final recommendation

For RSBVP 2026–27, I would highlight these five algorithms as the core technical innovations:

1. Bayesian Knowledge Tracing – personalized mastery estimation.
    
2. DAG + BFS – foundational weakness detection.
    
3. Item Response Theory – intelligent adaptive assessment.
    
4. Genetic Algorithm – optimized personalized scheduling.
    
5. ANN – evaluation of semi-structured student answers.
    

Keep Q-Learning as a future extension unless you have enough time to implement and validate it.

The strongest selling point: Your project isn't simply an AI timetable generator. It is a multi-algorithmic adaptive learning ecosystem that diagnoses, explains, prioritizes, generates practice, and optimizes learning using locally executed algorithms.

That is a much stronger technical story for a science exhibition.