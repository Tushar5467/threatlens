**DoS Attack (Denial of Service)**
A DoS attack is a cyberattack in which a single system or source sends a large number of requests to a server, making it slow or unavailable to legitimate users.
Example: One computer continuously sends requests to an online shopping website, making it unavailable to other customers.


**2. DDoS Attack (Distributed Denial of Service)**
A DDoS attack is a cyberattack in which multiple compromised computers or devices send huge amounts of traffic to a target server simultaneously, making the service unavailable.
Example: Thousands of infected computers simultaneously send requests to a banking website, causing it to crash or become unavailable.

**Port Scanning**
Port scanning is a technique used to check the ports of a computer or server to identify which ports are open, closed, or filtered.
A port is a logical communication endpoint used by applications to send and receive network data.

**Nmap (Network Mapper)**
Nmap is a tool used by network administrators and cybersecurity professionals to:
1. Discover devices on a network.
2. Identify open ports.
3. Detect running services.
4. Identify service versions.
5. Perform operating system detection.
6. Audit network security.


**Brute Force Attack**
A brute force attack is a type of cyberattack in which an attacker tries different combinations of usernames and passwords repeatedly until the correct credentials are found.

In simple words, the attacker keeps guessing passwords until one works.

**Web ATTACK**
A web attack is a type of cyberattack in which an attacker targets a website, web application, or web server to steal information, gain unauthorized access, modify data, or disrupt services.

In simple words, a web attack happens when someone tries to exploit weaknesses in a website or web application.

Example: An attacker exploits a weakness in an online shopping website to steal customers' personal information or payment details.

Web attacks are generally harder to detect than DDoS attacks because they often use normal-looking web requests and exploit vulnerabilities in applications. They may generate very little traffic and can hide malicious code inside legitimate-looking requests. HTTPS encryption and stolen user credentials can make detection even more difficult.

In contrast, DDoS attacks generally generate unusually large amounts of traffic, making abnormal network activity easier to identify.

# CIC-IDS2017 – Attack Notes

## 1. FTP-Patator
A brute force attack that repeatedly tries different username-password combinations to access an FTP server.
Its main objective is to gain unauthorized access to files.

## 2. SSH-Patator
A brute force attack that attempts to guess SSH login credentials.
Its objective is to gain unauthorized remote access to a computer or server.

## 3. DoS Hulk
An HTTP-based Denial of Service attack that sends excessive requests to a web server.
Its objective is to overload server resources and make the website unavailable.

## 4. DoS GoldenEye
An HTTP-based DoS attack that repeatedly sends requests and keeps connections active.
It attempts to exhaust web server resources and disrupt normal access.

## 5. DoS Slowloris
A slow HTTP attack that keeps multiple connections open using incomplete requests.
It consumes server connection resources and prevents legitimate users from connecting.

## 6. DoS Slowhttptest
A slow HTTP denial-of-service attack that uses slow or incomplete HTTP communication.
It attempts to exhaust server resources and reduce website availability.

## 7. Heartbleed
A vulnerability in certain OpenSSL versions that allows attackers to read unintended data from server memory.
It may expose sensitive information such as passwords and private keys.

## 8. Web Attack – Brute Force
An attack that repeatedly tries different passwords to access a website or web application.
Its objective is to gain unauthorized access to user or administrator accounts.

## 9. Web Attack – XSS
Cross-Site Scripting involves injecting malicious scripts into a vulnerable website.
These scripts execute in another user's browser and may steal session information.

## 10. Web Attack – SQL Injection
An attack that inserts malicious SQL commands into vulnerable website inputs.
It can allow attackers to access, modify or delete database information.

## 11. Infiltration
An attack in which an attacker gains unauthorized access to a computer or network.
It may lead to data theft, system compromise and further malicious activities.

## 12. Bot
Malicious automated software or compromised devices perform unwanted network activities.
Bots may steal information, send spam or participate in coordinated attacks.

## 13. PortScan
A technique used to discover open, closed or filtered ports on a computer or server.
It helps identify available services and potential security weaknesses.

## 14. DDoS
A Distributed Denial of Service attack uses multiple compromised devices to send excessive traffic to a target.
It overloads server resources and makes services unavailable to legitimate users.

## 15. Benign
BENIGN represents normal network traffic that does not contain any detected attack.


## Day 2: Data understanding (EDA)
- Dataset: CIC-IDS2017, 8 CSV files, 2,830,743 rows x 79 columns
- Benign is about 80% of the data; the smallest class (Heartbleed) has 11 rows
- Raw problems: 4,376 infinite values, 1,358 missing values, 330,995 duplicate rows
- Web attack labels had garbled characters (encoding problem)
- Why I capped big classes at 60,000. The data was extremely imbalanced (Benign was about 80% of the rows, Heartbleed had 11). I capped each large class at 60,000 rows to reduce the imbalance and speed up training, and kept all rows of the small classes.

## Day 3: Cleaning
- Removed 332,558 rows (about 12%): 2,830,743 -> 2,498,185
- Fixed infinite and missing values, duplicates, and label names
- Duplicates were uneven: SSH-Patator lost about 45%, PortScan about 43%, DoS Hulk about 25%
- Why: (attack tools send many near-identical connections)
- Why I removed duplicates before the split: (so identical rows can't be in both train and test)
- Sample after cleaning: 274,187 rows


## Day 4: Label grouping, split, feature selection

**Label grouping**
- Merged 15 labels into 8 classes: Benign, DoS, DDoS, Port Scan, Brute Force, Web Attack, Bot, Other
- Why: (some classes were too small to learn, e.g. Heartbleed 11 rows, SQL Injection 21 rows)
- "Other" (Infiltration + Heartbleed) has only 47 rows in total, 9 in the test set, so its scores can't be trusted
- Kept the original label in `Label_fine`, so I can check later which specific attack the model confuses

**Feature engineering**
- Created 5 features: total_packets, total_bytes, fwd_bwd_packet_ratio, fwd_bwd_bytes_ratio, bytes_per_packet
- Only 2 survived feature selection (the two ratios). The other 3 were highly correlated with existing columns.
- Why the `+ 1` in the ratios: (to avoid dividing by zero)

**Train/test split**
- 80/20 stratified split: 219,349 train rows, 54,838 test rows
- Why stratified: (so each class, even tiny ones, appears in train and test in the same proportion)
- random_state=42 so the split is repeatable

**Feature selection (train set only)**
- 83 features -> dropped 8 constant + 30 highly correlated (> 0.95) -> kept 45
- Why only the training set: (so test information can't influence which features the model sees)

**Scaling**
- StandardScaler fitted on train only, saved to models/scaler.joblib
- Needed for Logistic Regression and the anomaly detectors, not for tree models

**Leakage rule I follow**
- Anything that learns from data (feature selection, scaler, SMOTE later) is fitted on train only and then applied to test

**Problems I hit and how I fixed them**
- Created files in the wrong folder (nested src/notebooks folders) -> moved them to the right place and checked the path in the breadcrumb.

## Day 5: Baseline models and evaluation

**What I did**
- Trained two baselines on the training set and evaluated them on the test set (54,838 rows)
- Logistic Regression (on scaled features) and Random Forest, 200 trees (on unscaled features)
- Both are plain baselines: no tuning, no class weights, no SMOTE yet
- Wrote one reusable evaluate() function in src/evaluate.py, so every model is measured the same way

**Results**
| Model | Accuracy | Macro-F1 | Macro PR-AUC | Macro ROC-AUC |
|---|---|---|---|---|
| Logistic Regression | 0.9747 | 0.8331 | 0.8660 | 0.9838 |
| Random Forest | 0.9987 | 0.9790 | 0.9937 | ~1.0 |

**What I noticed**
- Logistic Regression has 97.5% accuracy but only 0.83 macro-F1. Why: (accuracy is dominated by the big classes, so it hides the weak ones)
- Logistic Regression struggles with Bot (recall 0.39, many predicted as Benign or Port Scan) and Other (F1 0.375)
- Random Forest fixes most of this: Bot F1 0.55 -> 0.97, Web Attack F1 0.86 -> 0.99
- Why I think Random Forest does better: (trees can learn non-linear patterns, Logistic Regression only draws straight boundaries)
- ROC-AUC vs PR-AUC: for Bot with Logistic Regression, ROC-AUC is 0.993 but PR-AUC is only 0.627. Why: (ROC looks good when there are many negatives; PR-AUC shows the real precision/recall trade-off for rare classes)
- - Which classes get confused: Almost all errors are attacks predicted as Benign, mainly Bot, Web Attack, and Other. Logistic Regression misses 34% of Bot (as Benign) and 27% (as Port Scan), and 56% of Other. Random Forest fixes almost all of this; only Other (2 of 9 rows) and 3% of Bot are still predicted as Benign. DDoS, DoS, and Port Scan are easy for both models. Likely reason: Bot, Web Attack, and Other have few examples and look like normal traffic.

**Cautions (limitations)**
- "Other" has only 9 test rows, so its scores can't be trusted
- Scores are very high. Possible reasons: (a 2017 lab dataset, and a random split puts very similar flows from the same attack on both sides). Real-world performance would likely be lower.
- These are baselines. I only claim improvements after comparing on the same test set.


## Day 6: XGBoost, class weights, SMOTE

**What I did**
- Trained 3 versions of XGBoost (300 trees, depth 6, learning rate 0.1) and compared them with the two baselines on the same test set
- Plain XGBoost
- XGBoost with class weights: mistakes on rare classes cost more (Bot 17.6, Web Attack 16, Other 721.5, Benign 0.57)

: "Class weights give rare classes a larger penalty for mistakes, so the model doesn't ignore them. Weight = total rows / (number of classes × class rows)."


- XGBoost with SMOTE: classes below 3,000 rows were raised to 3,000 with synthetic rows, on the training set only
- Labels were converted to numbers 0-7 for XGBoost, and a NamedModel wrapper converts them back so evaluate() works the same for all models


**Results**
| Model | Macro-F1 |
|---|---|
| Logistic Regression | 0.833 |
| Random Forest | 0.979 |
| XGBoost plain | 0.997 |
| XGBoost + class weights | 0.997 |
| XGBoost + SMOTE | 0.997 |


**Concepts I learned**
- Precision: (of the flows I called an attack, how many really were)
- Recall: (of the real attacks, how many did I catch)
- Macro-F1: (average F1 across classes, so small classes count equally)
- Confusion matrix normalized by row: (each row sums to 1, so tiny classes are readable)


| XGBoost + SMOTE | 0.997 |

**What I noticed**
- XGBoost is better than Random Forest, but the gap is mostly the "Other" class, which has only 9 test rows. On Bot (F1 0.974 -> 0.989) and Web Attack (0.987 -> 0.990) the gain is small.
- Class weights and SMOTE gave no measurable improvement; all three XGBoost versions tie. Why I think so: (XGBoost already handles this data well, so there was little left to fix)
- Difference between XGBoost and Random Forest: (XGBoost builds trees one after another, each correcting the previous; Random Forest builds independent trees that vote)
- What SMOTE does: (creates synthetic rows by interpolating between a real row and its neighbors)
- Why SMOTE is only applied to the training set: (otherwise synthetic copies leak into the test set and the scores become unrealistic)

**Decision**
- All three XGBoost versions tie, so I will use the simplest one (plain XGBoost) unless Day 7 cross-validation shows a real difference
- I decided this rule before seeing more results, so the choice isn't made to chase a number

**Cautions (limitations)**
- "Other" has 9 test rows and about 38 training rows, so its scores can't be trusted, even with class weights or SMOTE
- Scores are very close to perfect. Possible reason: (attack tools produce many nearly identical flows, and a random split puts similar flows in both train and test). Real-world performance would likely be lower.
- Differences of 0.001-0.003 are within run-to-run noise, so I call those models "comparable

## Day 7: Tuning, error analysis, final model

**What I did**
- Tuned XGBoost with RandomizedSearchCV: 10 random combinations of 6 settings (n_estimators, max_depth, learning_rate, subsample, colsample_bytree, min_child_weight), scored with 3-fold stratified CV on the training set only (9.1 min)
- Decision rule, written before running: use the tuned model only if its CV macro-F1 beats the default by more than the default's standard deviation
- Trained the final model on the full training set and tested it once on the test set
- Studied the errors by original attack type (Label_fine)

**Tuning results**
- Best tuned CV macro-F1: 0.9894 (std 0.0068). The next four candidates: 0.9872-0.9876
- The candidates differ by about 0.002, but the std between folds is 0.006-0.010, so no setting is clearly better
- Decision: kept plain XGBoost (the final model's test scores are identical to plain XGBoost)
- What is a hyperparameter: (a setting chosen before training, like tree depth)
- What is cross-validation: (train and score on rotating parts of the training data to get a stable estimate)
- Why tune on the training set only: (so the test score stays honest)

**Final model (test set)**
| Metric | Value |
|---|---|
| Accuracy | 0.9994 |
| Macro-F1 | 0.997 |
| Macro PR-AUC | 0.9989 |
| Errors | 34 of 54,838 flows (0.062%) |

**Error analysis (34 errors)**
- 17 Benign flows flagged as attacks (false alarms): Bot 7, DoS 4, Port Scan 4, DDoS 1, Web Attack 1
- 7 Port Scan flows misclassified (DoS 4, Web Attack 2, Benign 1)
- 3 slow DoS flows (slowloris 2, Slowhttptest 1) called Web Attack
- 3 Web Attack flows (XSS 2, SQL Injection 1) called DoS
- 4 attacks missed as Benign (Bot 2, DoS Hulk 1, Port Scan 1)
- Finding: more false alarms (17) than missed attacks (4), unlike the Day 5 baselines. Why this matters: (a false alarm costs analyst time, a miss lets an attack through)
- Hypothesis (not proven): slow DoS attacks and web attacks are both HTTP traffic, so they look alike. I will check with SHAP on Day 9.
- Wrong predictions have lower average confidence (0.88) than correct ones (about 1.0). A confidence threshold might flag uncertain flows, but I haven't tested this yet.

**Cautions (limitations)**
- Classes with fewer than 10 test flows (SQL Injection n=1, Heartbleed n=2, Infiltration n=7) can't be judged; they are left out of the error chart
- CV macro-F1 (0.989) is lower than test macro-F1 (0.997). Likely reason: ("Other" has only about 13 rows per CV fold, so one error swings the score)
- I looked at the test set on Days 5 and 6 when comparing models, so the final 0.997 is slightly optimistic
- The dataset is easy: (attack tools produce many near-identical flows, and a random split puts similar flows in both train and test). Real traffic would likely score lower.

**Comparison of all models (macro-F1)**
- Logistic Regression 0.833, Random Forest 0.979, XGBoost plain 0.997, XGBoost + class weights 0.997, XGBoost + SMOTE 0.997, final model 0.997

**Problems I hit and how I fixed them**
- *.csv in .gitignore hid my results tables -> added !results/*.csv so the small result files are tracked and data stays ignored
- Error chart showed 100% for SQL Injection, which is only 1 flow -> filtered the chart to classes with at least 10 test flows
- (anything else that went wrong today)


## Day 8: Anomaly detection

**What I did**
- Trained two anomaly detectors on benign training flows only: Isolation Forest (300 trees) and Local Outlier Factor (20 neighbors, trained on a 20,000-row sample because it is slow)
- Held out 20% of the benign training flows as a calibration set the detectors never saw, and set the thresholds from it (95th and 99th percentile), so the test set was not used to choose thresholds
- Scored the test set and measured ROC-AUC, PR-AUC, precision, recall, and false alarm rate
- Why benign only: (anomaly detection learns what normal looks like and flags what doesn't fit, so it needs no attack labels and could catch unseen attacks)

**Results**
| | ROC-AUC | PR-AUC (test mix) | PR-AUC (2% attacks) |
|---|---|---|---|
| Isolation Forest | 0.771 | 0.903 | 0.060 |
| Local Outlier Factor | 0.857 | 0.938 | 0.102 |

| Detector, threshold | Recall | False alarm rate |
|---|---|---|
| Isolation Forest, 95% | 25.7% | 5.2% |
| Isolation Forest, 99% | 5.6% | 1.1% |
| LOF, 95% | 41.0% | 5.2% |
| LOF, 99% | 2.4% | 1.2% |

- Planned false alarm rates (5% and 1%) matched the test set (5.2% and 1.1%), so choosing thresholds from benign calibration data worked

**What I noticed**
- My test set is about 78% attacks, because I capped the Benign rows. Why this matters: (a random detector already gets PR-AUC about 0.78, so the test-mix numbers look better than they are)
- With only 2% attacks (my illustrative choice, not a measured value), precision at the 95% threshold falls to about 9-14%. Why: (false alerts come from 98% of the traffic, so they outnumber true alerts)
- The two detectors catch different attacks: Isolation Forest finds slow DoS (slowloris 52.7%, Slowhttptest 24.4%, Hulk 12.4%); LOF finds SSH-Patator (15.4%) and Web Attack - Brute Force (14.9%)
- Neither finds Bot, FTP-Patator, or Port Scan (all under 1%)
- DDoS is flagged less often than Benign. Hypothesis (not proven): (thousands of near-identical flows form a dense cluster, so they don't look like outliers). Anomalous does not mean malicious.
- Second-opinion test: the classifier missed 4 attacks and Isolation Forest flagged 0 of them. Flows the classifier called Benign but the detector flagged: 130, all of them normal flows (0 attacks). So the detector adds nothing on top of the classifier here.

**Decision**
- In the dashboard the detector appears as an "unusualness score" next to the classifier's verdict, not as a threat decision

**Cautions (limitations)**
- Only 4 missed attacks, so that test is small
- Never tested on attack types the classifier hasn't seen. Future work: leave-one-attack-out experiment.
- LOF was trained on a 20,000-row sample only
- Classes with fewer than 10 test flows (Infiltration, Heartbleed, SQL Injection) can't be judged

**Concepts I learned**
- Supervised vs unsupervised: (supervised learns from labeled examples of every class; unsupervised learns structure without labels)
- Isolation Forest: (random splits isolate unusual flows in fewer steps)
- Local Outlier Factor: (a flow in a sparse spot surrounded by dense neighbors is suspicious)
- Why thresholds come from held-out benign data: (so test results stay honest)

**Problems I hit and how I fixed them**
- Notebook was created inside a nested notebooks folder, so ../models failed -> moved it to the real notebooks folder
- (anything else that went wrong today)


