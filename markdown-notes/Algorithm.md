 - This is also copied to the `/backend` folder.

# Project Studify — Mathematical Specification of the Adaptive Learning & Scheduling Algorithm

**Document Type:** Algorithm Design & Technical Specification  
**Project:** Project Studify — Adaptive AI Learning & Scheduling Ecosystem  
**Algorithm Architecture:** Hybrid Greedy Allocation + Mathematical Optimization + Event-Driven Recalibration  
**Intended Implementation:** C++20  
**Primary Objective:** Maximize a student's expected academic learning and long-term retention within their available study time.

---

# 1. Introduction

Project Studify uses a student-centric mathematical scheduling algorithm to generate, evaluate and continuously recalibrate personalized study timetables.

Unlike conventional timetable generators, which distribute study hours equally across subjects or assign fixed durations to chapters, Studify treats learning as a dynamic optimization problem.

Every student has a different:

- Available study time.
    
- Existing knowledge.
    
- Learning rate.
    
- Conceptual understanding.
    
- Retention capability.
    
- Assessment performance.
    
- Academic workload.
    
- Upcoming examination schedule.
    
- History of effort and progress.
    

Consequently, two students studying the same syllabus should not necessarily receive the same timetable.

The algorithm must answer five fundamental questions:

1. **What should the student study?** — Determine which concepts need learning, practice, remediation or revision.
    
2. **How important is the concept academically?** — Establish its significance using verified curriculum and examination evidence.
    
3. **How urgently does this particular student need to study it?** — Calculate its student-specific priority.
    
4. **How much time should be allocated?** — Estimate the time required to achieve a learning target using the student's observed learning behaviour.
    
5. **When should it be studied?** — Place the generated tasks into available time slots while satisfying academic and scheduling constraints.
    

The algorithm is designed around three independent but interconnected data systems:

|Data system|Purpose|Nature|
|---|---|---|
|Static syllabus|Defines what must be learned|Relatively immutable|
|Student knowledge state|Defines what the student currently knows|Dynamic|
|Schedule state|Defines what the student should study and when|Continuously recalculated|

This separation is fundamental. A syllabus describes academic content, not an individual student's mastery or learning speed.

---

# 2. Mathematical Notation

The following notation is used throughout the specification.

|Symbol|Meaning|
|---|---|
|(i)|A particular concept|
|(j)|A study task|
|(s)|A subject|
|(c)|A chapter|
|(t)|Time|
|(h)|Study duration, generally in hours|
|(M_i)|Mastery of concept (i)|
|(I_i)|Academic importance of concept (i)|
|(P_i)|Student-specific learning priority|
|(R_i(t))|Retention of concept (i) at time (t)|
|(k_i)|Estimated learning-rate parameter|
|(S_i)|Retention stability parameter|
|(U_i)|Uncertainty in a mastery estimate|
|(H_i)|Required learning or revision time|
|(B_i)|Expected academic benefit|
|(A_d)|Available study time on day (d)|
|(D_i)|Relevant academic deadline|
|(\Delta M_i)|Change in mastery|
|(\Delta V)|Change in objective value|
|(\mathcal{C})|Set of all syllabus concepts|
|(\mathcal{T})|Set of generated study tasks|
|(\mathcal{S})|Set of available schedule slots|

Unless otherwise specified:

- Mastery, retention, importance and priority are normalized to ([0,1]).
    
- Time is represented in hours internally.
    
- Calendar dates and timestamps use a consistent timezone.
    
- All normalized scores must have explicitly defined meanings.
    
- Unknown values must not silently be interpreted as zero.
    

---

# 3. Inputs to the Algorithm

The scheduling algorithm receives information from several sources.

It does not simply accept a list of subjects and available hours. It combines academic information, student-specific measurements, time constraints and historical observations.

## 3.1 Input Category A — Static Academic Syllabus

The syllabus establishes the complete academic scope.

It is retrieved from the normalized syllabus database.

### Required information

For each subject:

- Subject identifier.
    
- Subject name.
    
- Chapters.
    
- Topics.
    
- Concepts.
    
- Learning objectives.
    
- Prerequisite relationships.
    
- Practical and theoretical components.
    
- Official assessment structure.
    
- Verified examination-weightage evidence, if available.
    
- Source references.
    

The hierarchy is:

[[ 
\text{Syllabus}\rightarrow\text{Subject}\rightarrow  
\text{Chapter}\rightarrow\text{Topic}\rightarrow\text{Concept}  
]]

The concept is the smallest independently assessable learning unit.

For example:

[  
\begin{aligned}  
&\text{Mathematics}\  
&\quad\rightarrow\text{Calculus}\  
&\qquad\rightarrow\text{Limits}\  
&\qquad\quad\rightarrow\text{Left-Hand Limits}\  
&\qquad\quad\rightarrow\text{Right-Hand Limits}\  
&\qquad\quad\rightarrow\text{Algebraic Evaluation}  
\end{aligned}  
]

Each concept receives its own student-state record.

### Why concept-level granularity matters

Suppose a student completes a chapter containing ten concepts but understands only six.

A chapter-level completion flag would incorrectly imply that the entire chapter has been learned.

Concept-level tracking instead allows:

[  
M_1,M_2,\ldots,M_{10}  
]

to represent ten independent mastery estimates.

The scheduler can then allocate time to the four concepts requiring further attention without unnecessarily repeating all ten.

### Prerequisite relationships

Some concepts depend on earlier concepts.

Represent these relationships using a directed graph:

[  
G=(V,E)  
]

Where:

- (V) represents concepts.
    
- (E) represents prerequisite relationships.
    

If concept (a) is required before concept (b):

[  
(a,b)\in E  
]

The graph must be checked for cycles. A genuine prerequisite graph should be a directed acyclic graph (DAG).

A concept cannot be treated as fully eligible for advanced learning if its essential prerequisites remain unlearned.

However, the scheduler may allocate prerequisite-remediation sessions before the dependent concept.

**Important:** Prerequisites must come from academically justified relationships, not arbitrary ordering.

---

## 3.2 Input Category B — Student Availability

The student specifies when and how much they can study.

### Required parameters

- Available days.
    
- Available time windows for each day.
    
- Maximum daily study duration.
    
- Fixed commitments.
    
- Preferred study periods.
    
- Minimum and maximum session lengths.
    
- Break requirements.
    
- Examination dates.
    
- Optional preferred subject distribution.
    

Represent the availability of day (d) as:

[  
A_d=\sum_{m=1}^{n_d}(e_{d,m}-s_{d,m})  
]

Where:

- (s_{d,m}) is the starting time of available window (m).
    
- (e_{d,m}) is its ending time.
    
- (n_d) is the number of available windows.
    

For example, suppose a student is available:

- 5:00 PM–6:30 PM
    
- 7:30 PM–9:00 PM
    

Then:

[  
A_d=1.5+1.5=3\text{ hours}  
]

Total available weekly time is:

[  
A_{\text{week}}=\sum_{d=1}^{7}A_d  
]

If the student can study for three hours on five days and two hours on the remaining two days:

[  
A_{\text{week}}=5(3)+2(2)=19\text{ hours}  
]

This becomes the resource constraint for the scheduler.

### Availability is not the same as required workload

The student may have 19 hours available, while the syllabus may require 25 hours of learning and revision.

The algorithm must identify this discrepancy rather than pretending that the entire workload can fit.

---

## 3.3 Input Category C — Student Knowledge State

This is the most important dynamic input.

For every concept (i), Studify maintains a knowledge-state record.

Suggested fields:

|Field|Meaning|
|---|---|
|`mastery`|Current estimated knowledge|
|`mastery_alpha`|Beta-distribution success parameter|
|`mastery_beta`|Beta-distribution failure parameter|
|`uncertainty`|Confidence or uncertainty in the estimate|
|`first_pass_completed`|Whether initial learning has been completed|
|`learning_hours`|Actual time spent learning|
|`revision_hours`|Actual time spent revising|
|`assessment_history`|Past concept-level assessment evidence|
|`learning_rate`|Estimated student-specific learning parameter|
|`last_retrieval`|Most recent retrieval practice|
|`retention_stability`|Estimated retention stability|
|`revision_history`|Past revision outcomes|
|`effort_history`|Effort and time observations|

These fields are not stored in the static syllabus. They belong to the student-state database.

### 3.3.1 Mastery

Mastery represents the estimated degree to which the student can independently understand and apply a concept.

[  
M_i\in[0,1]  
]

A useful interpretation is:

|Mastery|Interpretation|
|---|---|
|0.00–0.19|Very little demonstrated understanding|
|0.20–0.39|Initial understanding|
|0.40–0.59|Partial understanding|
|0.60–0.79|Good working understanding|
|0.80–0.94|Strong understanding|
|0.95–1.00|Consistently demonstrated mastery|

These ranges are interpretive guidelines, not universal psychological thresholds.

Mastery is not equivalent to completion.

A concept may have:

[  
\text{first_pass_completed}=1  
]

while:

[  
M_i=0.55  
]

This means the student has studied the concept once but has not yet demonstrated strong understanding.

---

## 3.4 Input Category D — Assessment Results

Assessments provide evidence about the student's actual knowledge.

The algorithm should receive:

- Concept tested.
    
- Question identifiers.
    
- Correct answers.
    
- Incorrect answers.
    
- Partial marks.
    
- Maximum marks.
    
- Assessment type.
    
- Question difficulty, if objectively defined by the assessment.
    
- Concept coverage.
    
- Number of independent questions.
    
- Assessment date.
    
- Reliability or quality indicators.
    

The raw assessment score is normalized:

[  
q_i=\frac{\text{marks obtained}}{\text{maximum marks}}  
]

Where:

[  
q_i\in[0,1]  
]

For example:

If a student obtains 7 marks out of 10:

[  
q_i=\frac{7}{10}=0.7  
]

This score is evidence about performance, not automatically the student's exact mastery.

A test containing only one easy question should not have the same evidential weight as a well-designed assessment covering multiple independent aspects of a concept.

### Assessment evidence weight

Define:

[  
w_i=f(n_i,c_i,r_i,d_i)  
]

Where:

- (n_i) represents the number of sufficiently independent questions.
    
- (c_i) represents concept coverage.
    
- (r_i) represents assessment reliability.
    
- (d_i) represents evidence diversity.
    

The function must be calibrated using actual assessment data.

Repeated or highly similar questions should not be treated as fully independent evidence.

---

## 3.5 Input Category E — Student-Specific Learning Behaviour

The algorithm must estimate how efficiently the individual student learns.

Relevant inputs include:

- Actual study duration.
    
- Concepts covered.
    
- Before-and-after assessment results.
    
- Number of attempts.
    
- Practice accuracy.
    
- Time taken per task.
    
- Repeated misconceptions.
    
- Session completion.
    
- Self-reported effort, where available.
    
- Whether the student required guided instruction or independent practice.
    

The purpose is to estimate individual learning behaviour, not to assign a generic difficulty score to every chapter.

For example:

A student may learn algebraic simplification rapidly but require substantially more time for geometrical proofs.

Another student may exhibit the opposite pattern.

Studify should model these differences from observed performance.

---

## 3.6 Input Category F — Academic Deadlines and Examination Information

The algorithm also accepts:

- Examination dates.
    
- Chapter completion deadlines, if explicitly provided.
    
- Assignment deadlines.
    
- Upcoming tests.
    
- Verified examination weightage.
    
- Examination syllabus coverage.
    
- Remaining study days.
    

For a concept with a relevant deadline (D_i), the remaining time is:

[  
T_i=D_i-t_{\text{now}}  
]

A concept whose required workload cannot fit into the remaining time must receive additional urgency.

However, urgency must not be confused with academic importance.

A low-weightage concept may become temporarily urgent because an assessment is approaching, while a high-weightage concept may still be adequately mastered.

---

# 4. Mathematical Processing of Inputs

Once the inputs are received, the algorithm converts raw academic and behavioural information into normalized mathematical variables.

The principal calculations are:

1. Mastery estimation.
    
2. Mastery uncertainty estimation.
    
3. Student-specific learning-rate estimation.
    
4. Required workload estimation.
    
5. Retention estimation.
    
6. Academic importance calculation.
    
7. Dynamic priority calculation.
    
8. Expected marginal learning benefit.
    
9. Time allocation and optimization.
    

Each calculation serves a different purpose.

---

# 5. Mastery Estimation Using Bayesian Evidence

A simple percentage-based progress system is insufficient because it does not distinguish between well-established knowledge and uncertain estimates.

Studify uses a Beta-distribution evidence model as an interpretable initial mastery estimator.

## 5.1 Beta distribution

For every concept (i), maintain:

[  
\alpha_i>0,\qquad\beta_i>0  
]

The estimated mastery is:

[  
\boxed{  
M_i=\frac{\alpha_i}{\alpha_i+\beta_i}  
}  
]

The Beta distribution is useful because it represents uncertainty around a probability-like quantity bounded between zero and one.

Its variance is:

[  
\boxed{  
\operatorname{Var}(M_i)=  
\frac{\alpha_i\beta_i}  
{(\alpha_i+\beta_i)^2(\alpha_i+\beta_i+1)}  
}  
]

This allows Studify to distinguish two students with the same estimated mastery but different levels of supporting evidence.

### Example

Student A:

[  
\alpha=2,\quad\beta=2  
]

[  
M_A=\frac{2}{4}=0.5  
]

Student B:

[  
\alpha=20,\quad\beta=20  
]

[  
M_B=\frac{20}{40}=0.5  
]

Both have an estimated mastery of 0.5.

However, Student B has accumulated substantially more evidence, so the uncertainty is lower.

### Prior initialization

A neutral prior may be:

[  
\alpha_0=1,\qquad\beta_0=1  
]

This represents high uncertainty, not an assertion that the student already knows half the concept.

Where there is no assessment evidence, Studify should treat mastery as uncertain and arrange an introductory or diagnostic session.

## 5.2 Updating mastery after an assessment

Let:

- (q_i) = normalized assessment performance.
    
- (w_i) = evidence weight.
    

Update:

[  
\boxed{  
\alpha_i'=\alpha_i+w_iq_i  
}  
]

[  
\boxed{  
\beta_i'=\beta_i+w_i(1-q_i)  
}  
]

The new mastery estimate becomes:

[  
\boxed{  
M_i'=  
\frac{\alpha_i+w_iq_i}  
{\alpha_i+\beta_i+w_i}  
}  
]

### Example

Suppose:

[  
\alpha=6,\quad\beta=4  
]

Then:

[  
M=\frac{6}{10}=0.6  
]

The student completes an assessment with:

[  
q=0.8,\quad w=5  
]

New parameters:

[  
\alpha'=6+(5)(0.8)=10  
]

[  
\beta'=4+(5)(0.2)=5  
]

Therefore:

[  
M'=\frac{10}{15}\approx0.667  
]

The estimated mastery increases from 0.60 to approximately 0.667.

A poor assessment result would move the estimate in the opposite direction.

### Important limitation

This model is a practical evidence-aggregation approximation, not a complete cognitive model of learning.

It assumes that evidence can be represented through weighted successes and failures. Real assessments may contain correlated questions, unequal difficulty and multiple knowledge dimensions.

A production implementation should account for those factors when determining (w_i).

It should also support evidence decay or explicit forgetting models rather than assuming that all historical evidence remains equally representative forever.

---

# 6. Mastery Dimensions

A single mastery score can conceal important weaknesses.

For example, a student may remember a mathematical formula but fail to apply it to unfamiliar problems.

Where assessment data permits, Studify should maintain separate mastery dimensions:

[  
M_i^{(1)},M_i^{(2)},\ldots,M_i^{(n)}  
]

Possible dimensions include:

- Conceptual understanding.
    
- Recall.
    
- Numerical application.
    
- Problem-solving.
    
- Interpretation.
    
- Practical execution.
    

An aggregate score may be calculated as:

[  
\boxed{  
M_i=\sum_{r=1}^{n}\lambda_rM_i^{(r)}  
}  
]

Subject to:

[  
\sum_{r=1}^{n}\lambda_r=1  
]

Here, (\lambda_r) represents the justified contribution of dimension (r).

These weights should reflect the concept's learning objectives and assessment structure.

For instance, a programming concept may require greater emphasis on practical application than on memorization.

A literature concept may require different dimensions.

Do not impose one universal set of mastery-dimension weights across all subjects.

---

# 7. Academic Importance vs Student-Specific Priority

This distinction is central to the entire algorithm.

**Importance answers: How significant is this concept academically?**

**Priority answers: How urgently should this particular student work on it?**

They must never be treated as interchangeable variables.

## 7.1 Academic importance (I_i)

Academic importance is a relatively static property derived from verified curriculum and examination evidence.

Possible sources include:

1. Official examination weightage.
    
2. Official examination blueprints.
    
3. Curriculum emphasis.
    
4. Repeated and independently verified examination patterns.
    
5. Explicit learning objectives and prescribed academic requirements.
    

An importance value is not a measure of difficulty.

It is also not a measure of how much a particular student knows.

### Examination weightage

Where official marks are available:

[  
W_i=\frac{\text{Verified marks assigned to concept }i}  
{\text{Total examination marks}}  
]

If the marks are assigned only at chapter level, calculate the chapter's importance at that level.

Do not fabricate concept-level marks by dividing a chapter's marks equally among its concepts.

### Combining multiple importance signals

If sufficient verified evidence exists, importance can be represented as:

[  
\boxed{  
I_i=  
\lambda_1W_i+  
\lambda_2B_i+  
\lambda_3C_i  
}  
]

Where:

- (W_i) = normalized examination-weightage evidence.
    
- (B_i) = normalized blueprint evidence.
    
- (C_i) = normalized curriculum-emphasis evidence.
    
- (\lambda_1,\lambda_2,\lambda_3) = evidence-combination weights.
    

Subject to:

[  
\lambda_1+\lambda_2+\lambda_3=1  
]

This equation is a proposed aggregation method, not a claim that every board publishes all three forms of evidence.

Only available, verified signals should contribute.

If a signal is missing, the algorithm should either renormalize the remaining justified weights or retain importance as unknown.

It must not replace missing evidence with invented values.

### Importance inheritance

A chapter can contain multiple concepts.

Concept importance can be aggregated to the parent level:

\sum_{i\in c}\rho_iI_i  
]

Where:

[  
\sum_{i\in c}\rho_i=1  
]

The coefficients (\rho_i) must have an academically justified interpretation.

Where the importance of individual concepts is unknown, retain chapter-level importance separately rather than pretending that every concept has a precise individual weight.

---

## 7.2 Dynamic student-specific priority (P_i)

Priority changes as the student learns, performs assessments, completes revisions and approaches deadlines.

It should consider:

- Current mastery.
    
- Mastery uncertainty.
    
- Assessment weakness.
    
- First-pass completion.
    
- Learning progress.
    
- Remaining learning workload.
    
- Revision urgency.
    
- Examination deadlines.
    
- Prerequisite relevance.
    
- Student-specific learning behaviour.
    

A concept that is important to the curriculum may not need immediate study if the student has already mastered it.

Conversely, a moderately important concept may require immediate attention if the student is unable to understand it and it blocks several subsequent concepts.

### Learning deficit

Define:

[  
\boxed{  
D_i=1-M_i  
}  
]

A low mastery estimate produces a higher learning deficit.

However, deficit alone is not enough.

A concept with a high deficit but negligible remaining learning benefit should not receive unlimited additional time.

### Uncertainty adjustment

Let:

[  
U_i=\sqrt{\operatorname{Var}(M_i)}  
]

A concept with uncertain mastery may deserve diagnostic attention.

A simple uncertainty-adjusted deficit is:

[  
D_i^{*}=  
\min(1,D_i+\gamma U_i)  
]

Where:

[  
0\leq\gamma\leq1  
]

This is an optional calibration mechanism.

It should encourage diagnostic assessment, not automatically assign hours to an uncertain concept without considering the value of additional information.

### Learning priority

A preliminary learning-priority score can be defined as:

I_i^{eff}  
\cdot D_i^{*}  
\cdot C_i  
\cdot U_i^{deadline}  
}  
]

Where:

- (I_i^{eff}) = effective academic importance.
    
- (D_i^{*}) = uncertainty-adjusted mastery deficit.
    
- (C_i) = completion or eligibility factor.
    
- (U_i^{deadline}) = deadline urgency factor.
    

The completion factor must not treat an unfinished concept as automatically more valuable than a finished one without considering its actual learning benefit.

One possible deadline factor is:

1+\eta\max\left(0,\frac{T_i^{ref}-T_i}{T_i^{ref}}\right)  
]

Where:

- (T_i) = remaining time before the deadline.
    
- (T_i^{ref}) = a reference planning horizon.
    
- (\eta) = bounded urgency coefficient.
    

This factor should be capped to prevent deadlines from producing unbounded scores.

The expression is a proposed heuristic, not a universal deadline law.

### Why priority is not simply (1-M_i)

Consider two concepts:

|Variable|Concept A|Concept B|
|---|---|---|
|Mastery|0.30|0.80|
|Importance|0.90|0.50|
|Learning rate|0.05|0.30|
|Remaining deadline|20 days|2 days|

Concept A has a much greater mastery deficit.

However, Concept B has an approaching deadline and a much faster expected learning response.

The algorithm must consider academic value, learning benefit and urgency together.

Priority helps decide what deserves attention, but expected marginal benefit determines whether the allocated time is worthwhile.

---

## 7.3 Effective importance

Progress may influence the effective value of academic importance without changing the underlying syllabus importance.

A possible representation is:

[  
I_i^{eff}=I_i(1+\delta_i)  
]

Where (\delta_i) is a bounded, temporary adjustment reflecting justified contextual factors.

For example, a verified examination requirement or an upcoming assessment may temporarily influence planning.

However:

- Academic importance remains unchanged.
    
- Student priority changes independently.
    
- The adjustment must not count the same urgency twice.
    
- An arbitrary student weakness must not rewrite the official academic importance of a concept.
    

In the initial implementation, it is preferable to keep:

[  
I_i^{eff}=I_i  
]

and handle urgency entirely through priority and deadline terms.

This makes the model easier to interpret and validate.

---

# 8. Student-Specific Learning-Rate Estimation

A central feature of Studify is estimating how quickly the individual student learns a concept.

The algorithm should not assign fixed durations to concepts or use generic chapter difficulty scores.

Instead, it estimates learning behaviour from observed study sessions and assessments.

## 8.1 Exponential learning model

A simple initial learning model is:

[  
\boxed{  
M_i(h)=1-(1-M_{i,0})e^{-k_ih}  
}  
]

Where:

- (M_{i,0}) = mastery at the beginning of the learning interval.
    
- (h) = additional learning time in hours.
    
- (k_i) = student-specific learning-rate parameter.
    

The model describes diminishing returns.

As mastery approaches 1, additional study time generally produces smaller incremental gains under the same learning method.

### Interpretation of (k_i)

A larger (k_i) means that the student's estimated mastery improves faster with study time.

A smaller (k_i) means that the concept requires more time under the observed learning conditions.

This parameter is specific to the student, concept and learning conditions represented by the observations.

It should not be treated as an intrinsic difficulty score.

## 8.2 Estimating (k_i)

Suppose the student has completed multiple learning sessions.

For each observation (j):

- (h_j) = cumulative relevant study time.
    
- (M_j) = observed or estimated mastery after that time.
    

Starting from:

[  
M_j=1-(1-M_{i,0})e^{-k_ih_j}  
]

Rearrange:

[  
1-M_j=(1-M_{i,0})e^{-k_ih_j}  
]

Taking logarithms:

[  
\ln(1-M_j)=  
\ln(1-M_{i,0})-k_ih_j  
]

Let:

[  
y_j=\ln(1-M_j)  
]

Then:

[  
y_j=a-k_ih_j  
]

Where:

[  
a=\ln(1-M_{i,0})  
]

The learning-rate parameter can be estimated using weighted linear regression.

For a fixed, known initial mastery:

[  
\boxed{  
k_i=  
-\frac{\sum_jw_jh_j(y_j-a)}  
{\sum_jw_jh_j^2}  
}  
]

Where (w_j) represents the reliability of observation (j).

In a more general implementation, estimate both the intercept and slope through weighted least squares.

The resulting (k_i) must be constrained to a plausible positive range.

### Important numerical safeguards

- Avoid evaluating (\ln(0)).
    
- Avoid treating mastery estimates of exactly 1 as ordinary observations.
    
- Reject corrupted or impossible time records.
    
- Avoid fitting the model to assessments that do not adequately cover the concept.
    
- Avoid allowing one unusually good or bad test to dominate the estimate.
    
- Use confidence limits or regularization when data is sparse.
    

The model should be updated as additional observations become available.

## 8.3 New concepts without historical data

For a concept the student has never studied:

[  
k_i=\text{unknown}  
]

Do not substitute:

- Another student's learning rate.
    
- A generic chapter difficulty.
    
- A guessed fixed duration.
    

Instead:

1. Schedule a short introductory or diagnostic session.
    
2. Collect a baseline assessment where appropriate.
    
3. Record actual study time.
    
4. Conduct a follow-up assessment.
    
5. Estimate the student's learning rate.
    
6. Recalculate the required workload.
    

Until sufficient evidence exists, use a conservative provisional estimate and explicitly mark its uncertainty.

## 8.4 Diminishing returns and intervention changes

The marginal mastery gain is:

k_i(1-M_{i,0})e^{-k_ih}  
}  
]

This quantity decreases as study time increases.

If the student repeatedly studies a concept but mastery does not improve, the algorithm must not blindly allocate more of the same activity.

Instead, it should consider:

- Rechecking prerequisites.
    
- Introducing worked examples.
    
- Switching from passive reading to active retrieval.
    
- Using guided practice.
    
- Identifying misconceptions.
    
- Breaking a complex concept into smaller units.
    
- Scheduling a diagnostic assessment.
    

The learning model estimates the effect of the observed learning process. It does not prove that every additional hour will produce the predicted improvement.

---

# 9. Estimating Required Learning Time

The scheduler needs to know how much time is likely required to reach a target mastery.

Suppose the desired mastery is:

[  
M_i^*  
]

Using the learning model:

[  
M_i^*=1-(1-M_{i,0})e^{-k_ih}  
]

Rearrange:

[  
1-M_i^*=(1-M_{i,0})e^{-k_ih}  
]

Taking logarithms:

[  
\ln\left(\frac{1-M_i^*}{1-M_{i,0}}\right)  
=-k_ih  
]

Therefore:

\frac{1}{k_i}  
\ln\left(  
\frac{1-M_{i,0}}{1-M_i^*}  
\right)  
}  
]

This equation estimates the additional learning time required to reach the target.

### Example

Suppose:

[  
M_{i,0}=0.40  
]

[  
M_i^*=0.85  
]

[  
k_i=0.20  
]

Then:

\frac{1}{0.20}  
\ln\left(\frac{0.60}{0.15}\right)  
]

[  
=5\ln(4)  
]

[  
\approx6.93\text{ hours}  
]

The model estimates approximately 6.93 hours of additional learning time under the observed learning conditions.

### Edge cases

If:

[  
M_{i,0}\geq M_i^*  
]

then the additional first-pass learning requirement may be zero.

If:

[  
k_i\leq0  
]

the model is invalid for this calculation. The scheduler should use a diagnostic or intervention-based process.

If the target is exactly 1, the exponential model approaches mastery asymptotically and produces an unbounded duration.

Therefore, the target should be below 1 and selected according to the concept's assessment requirements.

## 9.1 Separate learning and revision workloads

A concept can be fully learned but still require revision.

Therefore:

H_i^{learning}+H_i^{revision}  
}  
]

Where:

- (H_i^{learning}) is time for initial learning and remediation.
    
- (H_i^{revision}) is time for retrieval, reinforcement and retention.
    

This separation prevents the algorithm from assuming that a mastered concept never needs attention again.

---

# 10. Retention and Revision Scheduling

Learning and remembering are different processes.

A student may achieve high mastery today but forget part of the material after several weeks.

Studify therefore maintains a separate retention model.

## 10.1 Exponential forgetting model

A simplified retention model is:

[  
\boxed{  
R_i(t)=e^{-t/S_i}  
}  
]

Where:

- (R_i(t)) = estimated retention after elapsed time (t).
    
- (S_i) = retention stability.
    
- (t) = elapsed time since the relevant successful retrieval or learning event.
    

At:

[  
t=0  
]

we have:

[  
R_i(0)=1  
]

As time increases, estimated retention decreases.

A larger (S_i) means slower estimated forgetting.

This is an approximation. Real forgetting depends on learning quality, retrieval history, interference, sleep, context and other factors.

## 10.2 Estimating retention stability

A simple adaptive update after a revision session may be:

[  
\boxed{  
S_i'=S_i(1+aq-b(1-q))  
}  
]

Where:

- (q) = normalized retrieval performance.
    
- (a) = stability improvement coefficient.
    
- (b) = stability reduction coefficient.
    

A successful retrieval increases estimated stability.

An unsuccessful retrieval reduces it.

This is a proposed initial update rule, not a universally validated forgetting law.

It should be calibrated using longitudinal student data.

Stability must be bounded to prevent implausibly large or negative values.

## 10.3 Calculating the next revision time

Suppose the minimum acceptable retention is:

[  
R_{min}  
]

We want:

[  
R_i(t_{due})=R_{min}  
]

Using:

[  
R_i(t)=e^{-t/S_i}  
]

Then:

[  
R_{min}=e^{-t_{due}/S_i}  
]

Taking logarithms:

[  
\ln(R_{min})=-\frac{t_{due}}{S_i}  
]

Therefore:

[  
\boxed{  
t_{due}=-S_i\ln(R_{min})  
}  
]

This produces an individualized revision interval.

It is preferable to imposing a universal 1-day, 3-day, 7-day and 14-day revision pattern on every student.

## 10.4 Revision priority

Define a separate revision-priority score:

I_i^{eff}  
(1-R_i(t))  
U_i^{revision}  
}  
]

Where:

- (I_i^{eff}) = effective academic importance.
    
- (1-R_i(t)) = estimated retention loss.
    
- (U_i^{revision}) = urgency factor.
    

The urgency factor can increase when a concept becomes overdue or an examination approaches.

Revision priority must not be confused with learning priority.

A concept may have:

- High mastery.
    
- High academic importance.
    
- Low learning priority.
    
- High revision priority.
    

That is entirely valid.

---

# 11. Expected Academic Benefit and Marginal Utility

The scheduler cannot allocate time based only on priority.

It must determine the expected benefit of spending additional time on each concept.

This is a resource-allocation problem.

## 11.1 Marginal learning benefit

From the learning model:

[  
M_i(h)=1-(1-M_{i,0})e^{-k_ih}  
]

The marginal mastery gain is:

k_i(1-M_{i,0})e^{-k_ih}  
}  
]

This represents the expected additional mastery improvement per unit of study time under the model.

A preliminary importance-weighted benefit is:

I_i^{eff}  
\cdot P_i^{learn}  
\cdot  
\frac{dM_i}{dh}  
}  
]

However, priority and mastery deficit can overlap mathematically.

Therefore, the production implementation should avoid counting the same weakness twice.

A cleaner alternative is to use:

I_i^{eff}  
\cdot  
\frac{dM_i}{dh}  
\cdot  
F_i^{eligibility}  
}  
]

Where (F_i^{eligibility}) accounts for prerequisite readiness, learning status and other legitimate constraints.

Priority can then be used as a selection and urgency modifier rather than an unrestricted multiplier.

The exact combination must be calibrated against observed outcomes.

## 11.2 Revision benefit

A revision task should be evaluated separately.

One possible benefit measure is:

I_i^{eff}  
\left(  
R_i^{after}-R_i^{before}  
\right)  
}  
]

This measures the importance-weighted improvement in predicted retention.

The revision model should estimate the expected retention improvement produced by a particular retrieval or reinforcement task.

## 11.3 Marginal benefit per unit time

For task (j), define:

[  
\boxed{  
G_j=\frac{\Delta V_j}{\Delta h_j}  
}  
]

Where:

- (\Delta V_j) = expected improvement in the objective.
    
- (\Delta h_j) = required time.
    

The scheduler prefers tasks that produce greater expected academic benefit per unit of time, subject to constraints.

This is more meaningful than allocating time based only on chapter importance.

---

# 12. Generating Study Tasks

The syllabus contains concepts, but the timetable requires actionable tasks.

The task generator converts concept-level requirements into scheduling units.

Possible task types:

1. Initial learning.
    
2. Guided practice.
    
3. Independent practice.
    
4. Retrieval practice.
    
5. Assessment.
    
6. Weak-area remediation.
    
7. Practical work.
    
8. Revision.
    

A task should contain:

|Attribute|Purpose|
|---|---|
|Task ID|Unique identifier|
|Concept ID|Associated concept|
|Activity type|Learning, practice, revision, etc.|
|Estimated duration|Required time|
|Expected benefit|Predicted objective improvement|
|Prerequisites|Eligibility requirements|
|Deadline|Relevant completion date|
|Earliest start|Earliest permissible placement|
|Latest finish|Latest permissible completion|
|Completion state|Pending, completed, partially completed|
|Confidence|Reliability of estimated duration and benefit|

A concept may produce several tasks.

For example, a concept with weak understanding may require:

[  
\text{Guided Learning}  
\rightarrow  
\text{Independent Practice}  
\rightarrow  
\text{Assessment}  
]

Revision tasks may be generated separately according to retention estimates.

### Session duration

Do not assume every concept requires a fixed 30-minute or 60-minute block.

The task generator should estimate duration from:

- Student-specific learning rate.
    
- Remaining workload.
    
- Previous task completion times.
    
- Activity type.
    
- Assessment evidence.
    

The scheduler may group smaller tasks into coherent study sessions, while preserving the task-level allocation internally.

---

# 13. Hybrid Scheduling Architecture

The actual schedule is generated through two complementary stages:

1. Greedy marginal-benefit allocation.
    
2. Constraint-aware local optimization.
    

The greedy stage efficiently generates a good initial schedule.

The optimization stage improves it by correcting conflicts, fragmentation, imbalance and poor placement.

---

# 14. Stage One — Greedy Allocation

## 14.1 Principle

At each allocation step, choose the currently eligible task with the highest expected marginal academic benefit per unit of time.

The basic selection score is:

[  
\boxed{  
G_j=\frac{\Delta V_j}{\Delta h_j}  
}  
]

The scheduler evaluates available tasks and selects the most valuable feasible task.

### Eligibility conditions

A task is eligible only if:

- Its prerequisites are satisfied or can be scheduled appropriately.
    
- It has not already been completed.
    
- Its deadline has not been violated.
    
- Its duration can fit into an available slot.
    
- Its daily capacity constraints are respected.
    
- It does not overlap with another task.
    
- It is appropriate for the student's current learning state.
    

### Greedy allocation cycle

1. Collect all pending tasks.
    
2. Remove ineligible tasks.
    
3. Calculate each eligible task's marginal benefit.
    
4. Calculate benefit per unit time.
    
5. Select the highest-scoring feasible task.
    
6. Place it into an available time slot.
    
7. Update remaining workload.
    
8. Update marginal benefit.
    
9. Repeat until the available time is allocated or no worthwhile feasible task remains.
    

## 14.2 Why the benefit must be recalculated

Suppose a concept has a high initial learning benefit.

After 30 minutes, the student has improved considerably.

The remaining benefit of another 30 minutes may now be lower.

The algorithm must therefore recalculate:

[  
B_i(h+\Delta h)  
]

rather than repeatedly using the original benefit score.

This prevents a single high-priority concept from consuming the entire schedule.

## 14.3 Allocation quantum

The scheduler can allocate time in small increments, such as:

[  
\Delta h=5\text{ or }10\text{ minutes}  
]

These increments are computational allocation units, not mandatory study-session lengths.

After allocation, adjacent compatible units can be grouped into coherent sessions.

For example:

- Several short mathematics tasks may form one mathematics session.
    
- A short retrieval task may be attached to a longer learning session.
    
- Unrelated concepts should not be combined merely to fill a time slot.
    

The allocation quantum should be configurable.

---

# 15. Stage Two — Constraint-Aware Optimization

A greedy schedule may have a high predicted academic value but still be impractical.

For example:

- Too many subjects may be placed on one day.
    
- A revision task may appear before the corresponding learning task.
    
- Sessions may be fragmented into inconvenient intervals.
    
- A task may be placed too close to a previous retrieval session.
    
- A long task may be split inappropriately.
    

The second stage improves the schedule.

## 15.1 Hard constraints

Hard constraints must never be violated.

Examples:

### No overlapping sessions

For sessions (a) and (b):

[  
[a_s,a_e)\cap[b_s,b_e)=\varnothing  
]

### Availability

Every session must fall within a permitted study window.

### Daily capacity

[  
\sum_{j\in d}h_j\leq A_d  
]

### Prerequisite ordering

If task (b) depends on task (a):

[  
start(b)\geq end(a)  
]

### Revision ordering

A revision task cannot occur before the relevant learning or retrieval event.

### Deadline compliance

Where a deadline is a hard requirement:

[  
end(j)\leq D_j  
]

### Unique task placement

A task must not be accidentally scheduled multiple times unless its definition explicitly permits multiple sessions.

## 15.2 Soft constraints

Soft constraints improve timetable quality but may be relaxed when necessary.

Examples:

- Balanced daily workload.
    
- Reasonable subject distribution.
    
- Preferred study periods.
    
- Limited fragmentation.
    
- Appropriate session lengths.
    
- Adequate breaks.
    
- Avoiding unnecessary transitions.
    
- Spacing revision sessions.
    
- Maintaining continuity between related tasks.
    

## 15.3 Optimization objective

The complete schedule can be represented as an optimization problem:

[  
\boxed{  
\max\mathcal{J}  
}  
]

Where:

## P_{overload}

## P_{fragmentation}

## P_{imbalance}

P_{spacing}  
}  
]

Each component has a distinct purpose.

### Learning value

\sum_i I_i^{eff}  
\left[  
M_i(H_i)-M_i(0)  
\right]  
]

This rewards predicted mastery improvement.

### Revision value

\sum_i I_i^{eff}  
\left[  
R_i^{after}-R_i^{before}  
\right]  
]

This rewards predicted retention improvement.

### Deadline value

[  
V_{deadline}  
]

Rewards timely completion of relevant academic work.

Its calculation must avoid double-counting urgency already represented in other terms.

### Overload penalty

[  
P_{overload}  
]

Penalizes schedules that exceed the student's daily or weekly workload limits.

### Fragmentation penalty

[  
P_{fragmentation}  
]

Penalizes excessive switching between short, unrelated sessions.

### Imbalance penalty

[  
P_{imbalance}  
]

Penalizes unnecessarily uneven daily study workloads.

### Spacing penalty

[  
P_{spacing}  
]

Penalizes poor revision intervals, such as repeatedly scheduling the same revision task too close together.

All penalty terms must have defined scales and calibrated coefficients.

The objective should not be implemented as a collection of arbitrary bonuses. Its terms must be measurable and interpretable.

## 15.4 Local optimization operations

After the greedy schedule is generated, perform local improvements.

Possible operations include:

- Swap two sessions.
    
- Move a task to another available slot.
    
- Split an oversized task.
    
- Merge compatible short tasks.
    
- Move revision closer to its calculated due date.
    
- Correct prerequisite ordering.
    
- Reduce unnecessary subject switching.
    
- Rebalance daily workload.
    
- Replace a low-benefit task with a higher-benefit feasible task.
    

For a proposed change:

\mathcal{J}_{new}-\mathcal{J}_{old}  
]

Accept the change if:

[  
\Delta\mathcal{J}>0  
]

and all hard constraints remain satisfied.

Continue until:

- No useful improvement is found.
    
- A computational limit is reached.
    
- A stopping condition is met.
    

This produces a locally improved schedule, not necessarily a globally optimal one.

---

# 16. Hierarchical Time Allocation

Time should be allocated across the syllabus hierarchy without double-counting.

The hierarchy is:

[  
\text{Total Availability}  
\rightarrow  
\text{Subjects}  
\rightarrow  
\text{Chapters}  
\rightarrow  
\text{Topics}  
\rightarrow  
\text{Concepts}  
\rightarrow  
\text{Tasks}  
]

A subject's allocation is the sum of its descendant task allocations.

[  
H_s=\sum_{i\in s}H_i  
]

A chapter's allocation is:

[  
H_c=\sum_{i\in c}H_i  
]

The same time must not be counted once at the concept level and again as additional time at the chapter level.

### Why not divide hours equally?

Suppose a student has 15 hours available in a week.

An equal allocation across five subjects gives:

[  
\frac{15}{5}=3\text{ hours per subject}  
]

But the student's actual requirements may be:

|Subject|Estimated requirement|
|---|---|
|Mathematics|6 hours|
|Science|4 hours|
|English|2 hours|
|Social Science|2 hours|
|Computer Science|1 hour|

Equal allocation would not reflect the student's academic needs.

Instead, Studify uses concept-level expected benefit to determine the distribution.

The subject allocations emerge from the sum of the selected concept-level tasks.

---

# 17. Feasibility and Workload Shortfall

The algorithm must be honest when the required workload exceeds the student's available time.

Define:

\sum_i H_i^{required}  
]

And:

\sum_d A_d  
]

The workload shortfall is:

\max(0,H_{required}-H_{available})  
}  
]

A simple workload feasibility ratio is:

[  
\boxed{  
F=  
\min\left(  
1,  
\frac{H_{available}}{H_{required}}  
\right)  
}  
]

This ratio measures whether the estimated workload can fit into the available time.

It is not a measure of guaranteed academic mastery.

### Example

Suppose:

[  
H_{required}=65\text{ hours}  
]

[  
H_{available}=30\text{ hours}  
]

Then:

[  
H_{shortfall}=65-30=35\text{ hours}  
]

And:

[  
F=\frac{30}{65}\approx0.462  
]

The algorithm must report that only approximately 46.2% of the estimated workload can fit within the current time budget.

It should then maximize the attainable academic benefit, considering importance, mastery deficit, deadlines and expected learning gain.

It must not fabricate a timetable claiming that all 65 hours of work have been completed.

---

# 18. Dynamic Recalibration — The Continuous Feedback Cycle

A static timetable becomes outdated as soon as the student performs new academic work.

Studify therefore uses an event-driven recalibration system.

The schedule is not generated once and left unchanged.

It is continuously updated as new evidence arrives.

## 18.1 Events that trigger recalibration

|Event|Information received|Required response|
|---|---|---|
|`TEST_SUBMITTED`|Assessment performance|Update mastery and uncertainty|
|`CONCEPT_COMPLETED`|First-pass learning completed|Update learning state and revision eligibility|
|`CHAPTER_COMPLETED`|Chapter progress|Reconcile descendant concepts|
|`STUDY_SESSION_RECORDED`|Actual duration and progress|Update workload and learning-rate estimates|
|`REVISION_COMPLETED`|Retrieval performance|Update retention stability|
|`DEADLINE_UPDATED`|New examination or assignment date|Recalculate urgency and feasibility|
|`AVAILABILITY_CHANGED`|New time windows|Reallocate remaining workload|
|`DAILY_RECONCILIATION`|Current student and schedule state|Recompute the remaining timetable|

A meaningful student action should trigger the relevant recalculation rather than waiting for the next weekly timetable.

## 18.2 Event-processing pipeline

Every event passes through the following sequence:

### Step 1 — Validate the event

Check:

- Student identifier.
    
- Concept identifier.
    
- Event timestamp.
    
- Event type.
    
- Data integrity.
    
- Duplicate submission.
    
- Whether the event is consistent with the student's current state.
    

### Step 2 — Update student state

For example, after an assessment:

[  
(\alpha_i,\beta_i)  
\rightarrow  
(\alpha_i',\beta_i')  
]

Then recalculate:

[  
M_i'  
]

and:

[  
U_i'  
]

### Step 3 — Update learning and retention models

Re-estimate:

- Learning rate.
    
- Remaining learning time.
    
- Retention stability.
    
- Revision due date.
    
- Expected marginal benefit.
    

### Step 4 — Recalculate affected priorities

Update the learning and revision priorities of affected concepts.

Also consider their dependent concepts.

For example, if a student fails to understand a prerequisite, downstream concepts may become temporarily ineligible for advanced learning.

### Step 5 — Recalculate parent aggregates

Update:

- Topic-level summaries.
    
- Chapter-level summaries.
    
- Subject-level summaries.
    
- Remaining syllabus workload.
    

These aggregates are derived from concept-level records.

### Step 6 — Reallocate remaining time

Run the greedy allocator again over the remaining scheduling horizon.

Previously completed sessions must not be recreated.

### Step 7 — Optimize the new schedule

Run local optimization to improve the new allocation while preserving hard constraints.

### Step 8 — Validate the schedule

Check:

- Availability.
    
- Overlaps.
    
- Prerequisites.
    
- Deadlines.
    
- Revision ordering.
    
- Daily limits.
    
- Duplicate tasks.
    
- Remaining workload.
    

### Step 9 — Publish a new schedule version

If the new schedule is valid and meaningfully different, publish it as a new version.

The previous schedule must remain available for audit and comparison.

---

# 19. Schedule Versioning and Historical Integrity

A dynamic schedule must not erase the student's academic history.

Completed sessions are historical records.

They must remain immutable.

Only future sessions should normally be recalculated.

Each schedule version should record:

- Schedule version ID.
    
- Creation timestamp.
    
- Triggering event.
    
- Event ID.
    
- Previous schedule version.
    
- New task allocations.
    
- Removed future tasks.
    
- Modified future tasks.
    
- Explanation of significant changes.
    

This allows Studify to answer:

- Why was this concept moved?
    
- Why did its priority increase?
    
- Why was a revision session added?
    
- Why did the weekly subject distribution change?
    
- Which assessment caused the schedule to change?
    

A schedule change should be explainable using the underlying mathematical variables.

---

# 20. Complete Algorithm Lifecycle

The complete scheduling cycle is:

[  
\boxed{  
\text{Input}  
\rightarrow  
\text{Normalize}  
\rightarrow  
\text{Estimate}  
\rightarrow  
\text{Prioritize}  
\rightarrow  
\text{Allocate}  
\rightarrow  
\text{Optimize}  
\rightarrow  
\text{Validate}  
\rightarrow  
\text{Publish}  
\rightarrow  
\text{Observe}  
\rightarrow  
\text{Recalibrate}  
}  
]

### Detailed sequence

**Phase A — Initialization**

1. Load the verified syllabus.
    
2. Load student availability.
    
3. Load examination dates and deadlines.
    
4. Load student knowledge state.
    
5. Identify concepts without sufficient evidence.
    
6. Initialize uncertainty and diagnostic requirements.
    

**Phase B — Mathematical estimation**

1. Estimate mastery.
    
2. Estimate uncertainty.
    
3. Estimate student-specific learning rates.
    
4. Estimate remaining learning time.
    
5. Estimate retention.
    
6. Calculate revision due dates.
    
7. Load academic importance.
    
8. Calculate student-specific learning and revision priorities.
    

**Phase C — Task generation**

1. Identify unfinished concepts.
    
2. Identify weak concepts.
    
3. Identify prerequisite gaps.
    
4. Identify overdue revisions.
    
5. Generate appropriate learning and revision tasks.
    
6. Estimate task durations and benefits.
    

**Phase D — Initial scheduling**

1. Construct the available time slots.
    
2. Calculate marginal benefit per unit time.
    
3. Select the highest-value eligible task.
    
4. Allocate time.
    
5. Update marginal benefits.
    
6. Continue until the available time is allocated.
    

**Phase E — Optimization**

1. Validate hard constraints.
    
2. Perform local schedule improvements.
    
3. Reduce fragmentation.
    
4. Improve workload balance.
    
5. Correct revision spacing.
    
6. Recheck deadlines and prerequisites.
    

**Phase F — Publication**

1. Generate the timetable.
    
2. Attach explanations to important allocations.
    
3. Calculate workload feasibility.
    
4. Publish the schedule version.
    
5. Preserve previous versions.
    

**Phase G — Continuous adaptation**

1. Receive student actions and assessment events.
    
2. Update mastery and learning estimates.
    
3. Update retention and revision needs.
    
4. Recalculate priorities.
    
5. Regenerate the remaining schedule.
    
6. Optimize and publish a new version.
    

The full state should also be reconciled at least once daily, even when no meaningful student event has occurred.

This catches changed deadlines, elapsed revision intervals and incomplete sessions.

---

# 21. Example of Dynamic Recalibration

Consider a hypothetical student with three concepts:

|Variable|Concept A|Concept B|Concept C|
|---|---|---|---|
|Academic importance|0.90|0.70|0.50|
|Initial mastery|0.30|0.65|0.85|
|Learning rate|0.20|0.15|0.10|
|Revision required|No|Yes|Yes|

Initially:

- Concept A has high academic importance and low mastery.
    
- Concept B has moderate importance and partial mastery.
    
- Concept C has relatively high mastery but still requires retention maintenance.
    

The algorithm may allocate substantial learning time to A, additional practice to B and shorter revision tasks to C.

Now suppose the student completes an assessment on Concept A and performs exceptionally well.

The mastery estimator updates:

[  
M_A\rightarrow M_A'  
]

The learning deficit decreases:

[  
D_A'=1-M_A'  
]

The remaining learning workload is recalculated:

[  
H_A^{required}\rightarrow H_A^{required'}  
]

Its learning priority and marginal benefit may decrease.

At the same time, Concept B may become the most valuable learning task.

The scheduler reallocates future time from A to B, while preserving completed sessions.

Later, the student performs poorly on a retrieval assessment for Concept C.

Its retention estimate and stability are updated.

The scheduler may add a revision or remediation session for C.

The timetable therefore evolves according to new evidence rather than following an inflexible weekly distribution.

---

# 22. Algorithm Performance and Evaluation

A mathematical model is not automatically accurate merely because it contains equations.

Studify must be empirically evaluated.

The following measurements can be used.

## 22.1 Weighted mastery improvement

[  
\boxed{  
G_M=  
\frac{  
\sum_i I_i^{base}\Delta M_i  
}{  
\sum_i I_i^{base}  
}  
}  
]

Where:

[  
\Delta M_i=M_i^{after}-M_i^{before}  
]

This measures academic-importance-weighted mastery improvement.

Use a stable baseline importance value so that changes in the denominator do not distort comparisons.

## 22.2 Learning efficiency

[  
\boxed{  
E_L=  
\frac{  
\sum_i I_i^{base}\Delta M_i  
}{  
H_{actual}  
}  
}  
]

This measures importance-weighted mastery gain per actual study hour.

## 22.3 Retention performance

Compare predicted retention with actual retrieval performance over time.

For observations (r=1,\ldots,n):

[  
\boxed{  
MAE_R=  
\frac{1}{n}  
\sum_{r=1}^{n}  
|R_r^{predicted}-R_r^{observed}|  
}  
]

A lower value indicates better prediction accuracy.

Actual assessment performance is an imperfect proxy for latent retention, so assessment quality must also be considered.

## 22.4 Duration prediction error

[  
\boxed{  
MAE_H=  
\frac{1}{n}  
\sum_{j=1}^{n}  
|H_j^{predicted}-H_j^{actual}|  
}  
]

This evaluates whether the algorithm estimates study durations accurately.

## 22.5 Schedule feasibility

[  
F=  
\min\left(1,\frac{H_{available}}{H_{required}}\right)  
]

This indicates whether the estimated workload fits into the available time.

It does not measure learning success.

## 22.6 Adaptation quality

Measure:

- Time taken to react to new assessment evidence.
    
- Percentage of schedule updates that improve objective value.
    
- Number of unnecessary rescheduling operations.
    
- Number of invalid schedule versions.
    
- Frequency of repeated or missed revision tasks.
    
- Difference between predicted and observed learning improvement.
    

---

# 23. Benchmarking Against Simpler Algorithms

To establish whether Studify's complexity actually produces better results, compare it with simpler scheduling methods.

Recommended comparison groups:

|Model|Scheduling strategy|
|---|---|
|A|Equal study time per subject|
|B|Academic importance only|
|C|Academic importance + static weakness|
|D|Full adaptive Studify algorithm|

Evaluate all models under comparable conditions.

Compare:

- Weighted mastery improvement.
    
- Retention.
    
- Time-to-target.
    
- Syllabus coverage.
    
- Workload feasibility.
    
- Learning efficiency.
    
- Duration prediction accuracy.
    
- Schedule stability.
    

The objective is not merely to demonstrate that Studify generates different timetables.

It is to demonstrate that its adaptive allocation produces measurable improvements over simpler alternatives.

---

# 24. Implementation Architecture

The mathematical core should be implemented independently of the user interface and database.

A suggested C++20 architecture:

```
studify-engine/
│
├── core/
│   ├── types.hpp
│   ├── configuration.hpp
│   └── constants.hpp
│
├── syllabus/
│   ├── parser.hpp
│   ├── validator.hpp
│   ├── hierarchy.hpp
│   ├── importance.hpp
│   └── dependency_graph.hpp
│
├── student/
│   ├── student_state.hpp
│   ├── assessment.hpp
│   ├── mastery_estimator.hpp
│   ├── learning_curve.hpp
│   ├── effort_analyzer.hpp
│   └── retention_model.hpp
│
├── priority/
│   ├── priority_engine.hpp
│   └── aggregation.hpp
│
├── workload/
│   ├── workload_estimator.hpp
│   └── task_generator.hpp
│
├── allocation/
│   ├── marginal_utility.hpp
│   └── resource_allocator.hpp
│
├── scheduling/
│   ├── greedy_scheduler.hpp
│   ├── constraint_validator.hpp
│   ├── local_optimizer.hpp
│   ├── revision_scheduler.hpp
│   └── schedule.hpp
│
├── events/
│   ├── event_processor.hpp
│   └── schedule_updater.hpp
│
├── analytics/
│   ├── schedule_metrics.hpp
│   └── prediction_metrics.hpp
│
└── tests/
    ├── mastery_tests.cpp
    ├── learning_curve_tests.cpp
    ├── retention_tests.cpp
    ├── allocation_tests.cpp
    └── scheduling_tests.cpp
```

### Suggested implementation technologies

- C++20 for the scheduling and mathematical engine.
    
- `nlohmann/json` for syllabus and student-state serialization.
    
- JSON Schema Draft 2020-12 validation for syllabus files.
    
- GoogleTest for unit and integration testing.
    
- Emscripten for a future WebAssembly deployment.
    
- Firebase or another storage service for synchronization and persistence.
    

The database should store information and synchronize state. The mathematical scheduling decisions should remain inside the Studify engine.

---

# 25. Important Mathematical and Engineering Limitations

The proposed algorithm is an interpretable initial model, not a scientifically proven predictor of every student's learning.

Several assumptions must be tested.

### 25.1 Mastery is not directly observable

The algorithm estimates mastery from assessment evidence.

A test score is not a perfect measurement of understanding.

Assessment design, question quality and concept coverage affect the estimate.

### 25.2 Learning is not always exponential

The exponential learning curve is a useful starting approximation.

Real learning can involve:

- Sudden conceptual breakthroughs.
    
- Plateaus.
    
- Regression.
    
- Prerequisite effects.
    
- Different learning methods.
    
- Transfer between related concepts.
    

The learning-rate model should eventually support alternative models when sufficient data exists.

### 25.3 Retention is not perfectly exponential

The exponential forgetting equation is a simplification.

Real retention varies with retrieval practice, interference, sleep, context and prior knowledge.

The retention model must be calibrated through repeated observations.

### 25.4 Priority and benefit must not be double-counted

If mastery deficit is already represented in a priority score, multiplying that priority by another mastery-deficit factor can exaggerate weakness.

The implementation must use a consistent objective and clearly distinguish:

- Importance.
    
- Priority.
    
- Expected marginal benefit.
    
- Deadline urgency.
    
- Feasibility.
    

### 25.5 Greedy allocation is not guaranteed to be globally optimal

The greedy method is computationally efficient and explainable.

However, a locally optimal choice may prevent a better long-term schedule.

The optimization stage reduces this problem but does not guarantee a global optimum.

### 25.6 Predictions require continuous calibration

The algorithm should compare predicted and observed:

- Mastery gains.
    
- Learning durations.
    
- Revision outcomes.
    
- Retention.
    
- Task completion.
    

Model parameters must be updated carefully.

A poor prediction should lead to model correction, not simply more aggressive scheduling.

### 25.7 Uncertainty should influence decisions

An estimate based on one assessment should not be treated as equally reliable as one based on extensive independent evidence.

Studify should preserve uncertainty and schedule diagnostic activities when the expected value of additional information is high.

---

# 26. Final Conceptual Summary

Project Studify's scheduling algorithm is built on the interaction of four fundamental mathematical systems.

|System|Core question|Main mathematical model|
|---|---|---|
|Mastery estimation|What does the student know?|Bayesian Beta evidence model|
|Learning estimation|How quickly does the student improve?|Student-specific learning curve|
|Retention estimation|How much knowledge is likely to remain?|Adaptive forgetting model|
|Scheduling optimization|What should the student study, and when?|Greedy marginal utility + constrained local optimization|

Academic importance provides the curriculum-level significance of a concept.

Student-specific priority identifies the urgency of addressing that concept for an individual.

Learning-rate estimation predicts how much additional study time may improve mastery.

Retention estimation determines when previously learned material should be revisited.

The greedy allocator selects high-value tasks, while local optimization improves their placement within the student's actual availability.

Finally, event-driven recalibration ensures that new assessments, completed sessions and changes in availability continuously influence the remaining timetable.

The central optimization objective can be summarized as:

[  
\boxed{  
\text{Maximize expected academic learning and retention}  
}  
]

subject to:

[  
\boxed{  
\text{Available time, academic prerequisites, deadlines and student constraints}  
}  
]

The algorithm does not attempt to create the most visually balanced timetable or distribute hours equally.

It attempts to allocate every available study hour where it is expected to produce the greatest meaningful academic benefit, while continuously learning from the student's actual performance.

**That is the fundamental principle behind Project Studify's adaptive scheduling engine.**