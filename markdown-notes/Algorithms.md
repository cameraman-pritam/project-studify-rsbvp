___
## Need of Algorithms
Since this project utilises an ANN at its core, we need to use some other algorithms to understand student efficiency and usability:
1. **Bayesian Knowledge Tracing (BKT)**
	- **Bayesian Knowledge Tracing (BKT)** is ==a foundational probabilistic algorithm used in intelligent tutoring systems and educational data mining to track a student's evolving mastery of discrete skills over time==. 
	- BKT models learning as a **Hidden Markov Model (HMM)**. It treats a student's actual understanding of a skill as a hidden (latent) binary state—either **mastered** or **not mastered**—and infers that state based on observable binary actions (getting a problem step right or wrong). Once a skill is learned, standard BKT assumes it is not forgotten (though extensions exist for forgetting).
	- It relies on four core parameters per skill: 
		- **Initial Knowledge (P(L₀)):** Probability the learner already knows the skill before starting.
		
		- **Transit / Learn (P(T)):** Probability an unlearned skill becomes mastered after a practice opportunity.
		
		- **Guess (P(G)):** Probability of getting a right answer despite not knowing the skill.
		
		- **Slip (P(S)):** Probability of making a mistake despite knowing the skill.
	- Bayesian Training in Machine Learning
		In machine learning, Bayesian training treats model parameters or hypotheses as probability distributions rather than fixed single values: 
		- **Prior to Posterior:** Combines prior domain knowledge with observed training data via Bayes' theorem to compute a posterior distribution.
		
		- **Uncertainty Estimation:** Helps models quantify uncertainty in predictions, including in probabilistic graphical models covered in 
2. Item Response Theory
	- Core Concepts
		
		- **Latent Trait (θ):** An unobservable human trait, skill, or ability being measured (such as math proficiency, depression level, or aptitude). 
		- **Item Characteristic Curve (ICC):** An S-shaped graph plotting the probability of a correct response against the test taker's ability level (θ). 
	- Key Item Parameters
		
		IRT models typically describe items using up to four parameters:
		
		- **Difficulty (b):** The location on the ability scale (θ) where a test taker has a 50% probability of getting the item right (or endorsing it). 
		
		- **Discrimination (a):** The slope of the ICC; it measures how well the item differentiates between test takers who have slightly higher or lower ability than the item's difficulty.
		
		- **Pseudo-guessing (c):** The lower asymptote of the curve, representing the probability that low-ability test takers will get a multiple-choice item right purely by guessing. 
		
		- **Upper asymptote (d):** The ceiling effect accounting for careless mistakes by high-ability examinees (used in 4PL models).
3. Elo Rating System
	- The **Elo rating system** is ==a math method that measures how strong a player or team is in competitive games==. Created by physics professor and chess master Arpad Elo, it was first adopted for chess by the U.S. Chess Federation in 1960 and FIDE in 1970
	- How It Works
		
		- **Skill Comparison**: The system uses a formula to guess the chance of who will win based on the rating difference between two players.
		
		- **Points Change**: After a game, the winner takes points from the loser.
		
		- **Bigger Surprises, Bigger Changes**: If a low-rated player beats a high-rated player, the low-rated player wins many points and the high-rated player loses many. If the favorite wins, the rating change is very small.
		
		- **The K-Factor**: A multiplier called the **K-factor** decides how fast ratings can change after a single match (often set around 10 to 32). 
	- The Core Formula
		
		The rating update follows this basic rule:
		$$\text{New\ Rating}=\text{Old\ Rating}+K\times (\text{Actual\ Score}-\text{Expected\ Score})$$
		
		- **Actual Score (S)**: 1 for a win, 0.5 for a draw, 0 for a loss.
		
		- **Expected Score (E)**: Calculated using a logistic curve based on the rating gap between the two opponents