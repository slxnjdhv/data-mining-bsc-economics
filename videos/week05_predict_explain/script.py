"""Week 5 explainer narration: "Predict or Explain?" (B.Sc. Economics, Data Mining hands-on course).

Every number comes from labs/week05 (real runs on 341 NFHS-5 districts, seeded simulations)
or from notes/week05_notes.md, so the video, the notes and the lab agree.
One segment = one beat. Record one file per segment in audio_mine/ to replace the draft voice.
"""

SEGMENTS = [
    # Hook and promise
    ("s01_hook", "You already know regression. You have used it to ask: does schooling raise income? This week, the very same regression is used for a completely different job. And if you mix up the two jobs, you will draw the wrong conclusions."),
    ("s02_promise", "In this video you will learn five things. The words of prediction. The difference between predicting and explaining. How to measure prediction error honestly. What overfitting is. And how a decision tree makes its choices."),

    # Vocabulary
    ("s03_vocab_intro", "Let us start with the words. Think of a bank deciding whether a new loan applicant will default."),
    ("s04_target", "The column we want to predict is the target, written y. Here, defaulted: yes or no. In econometrics you called it the dependent variable."),
    ("s05_features", "The columns we use to predict it are the features, written X. Income, existing E M Is, age, loan amount. You called them explanatory variables."),
    ("s06_train_test", "Past cases with a known answer are the training data. The model learns from them. A few cases are kept aside, never used for learning, to check the model later. That is the test data."),
    ("s07_task_type", "One more rule. The type of target decides the task. A number, like the percent of children stunted, gives a regression task. A category, like default or no default, gives a classification task."),
    ("s08_leakage", "And one warning from day one. A feature must be known at the moment you predict. Missed E M Is after the loan was given predict default very well, but the bank does not have them when the applicant walks in. Using such a column is called leakage."),

    # y-hat vs beta-hat
    ("s09_two_jobs", "Now the big idea of the week. Two economists, Mullainathan and Spiess, put it in one line. Machine learning is good at y hat problems. Applied econometrics is mostly about beta hat problems."),
    ("s10_yhat", "A y hat problem asks: what will y be for this new case? Which applicants will default next year? What will wheat yield be in each district? It is judged by its error on new data."),
    ("s11_betahat", "A beta hat problem asks: how much would y change if we changed x? Does microcredit raise business profits? Does a fertiliser subsidy raise yields? It is judged by whether the estimate is a true causal effect, and that needs a research design."),
    ("s12_quiz", "Quick check. Which districts not yet surveyed probably have the most stunted children? Pause and decide. Is it y hat, or beta hat?"),
    ("s13_quiz_answer", "It is y hat. We only want to fill in the unknown from what is known. But: would more schooling for women reduce stunting? That is beta hat. It asks what happens if we change something."),

    # Good prediction, meaningless coefficients
    ("s14_coef_intro", "Here is the surprise. A model can predict well while its coefficients mean nothing. In Tuesday's lab, we refitted the same regression on twenty different random samples of the districts."),
    ("s15_coef_flip", "Look at electricity. In one sample its coefficient is minus zero point two six. In another it is plus zero point two. The sign flips. The same happens to clean fuel."),
    ("s16_coef_why", "Why? Richer districts have more of everything: electricity, clean fuel, schooling. They move together, so the data cannot say which one deserves the credit. Yet the test error stayed between about five and seven percentage points in every sample. So never read the coefficients of a prediction model as effects."),

    # Good causal estimate, bad prediction
    ("s17_rct", "The reverse is also true. Take a simulated trial. Two thousand households, half offered microcredit at random. The true effect on monthly profit was set at four hundred and fifty rupees."),
    ("s18_rct_result", "The regression estimates three hundred and eighty two rupees, more than twice its standard error. A good causal estimate. But the R squared is zero point zero zero four. As a predictor of any one household's profit, it is nearly useless. R squared is not a test of a causal estimate."),

    # Recipe and error
    ("s19_recipe", "So how do we judge a prediction model? Four steps. Split the data at random into training and test. Fit the model on training only. Predict the test cases. Measure the errors, and compare with a simple baseline."),
    ("s20_error_example", "Error means actual minus predicted. Four test districts. Actual stunting thirty, forty, twenty five, forty five. Predicted thirty three, thirty six, twenty seven, forty. The errors are minus three, four, minus two and five."),
    ("s21_mae", "M A E, the mean absolute error, drops the signs and averages. Three plus four plus two plus five is fourteen. Divide by four: three point five percentage points. On average, we are off by three and a half points."),
    ("s22_rmse", "R M S E squares the errors first. Nine, sixteen, four, twenty five. Their average is thirteen point five. The square root is three point six seven. It is bigger than M A E, because the five point miss counts extra once squared."),
    ("s23_lab_table", "Now the real lab. Three hundred and forty one N F H S five districts, predicting the percent of children stunted. The baseline simply predicts the average for every district. Its test R M S E is eight point six one."),
    ("s24_lab_lr", "Linear regression cuts that to five point nine seven. Its training and test errors are close, so it is not overfitting."),
    ("s25_lab_tree", "A depth three decision tree fits the training districts slightly better. But on the test districts it is worse: seven point two. Better on data it has seen, worse on new data. That pattern has a name."),

    # Overfitting
    ("s26_overfit_def", "Overfitting. A flexible model can learn the noise in the training data, not only the pattern. Training error keeps falling. Test error falls, reaches a bottom, then rises."),
    ("s27_poly_setup", "Here is a picture. Simulated crop yields: too little rain is bad, too much rain is bad. Fourteen training farms, and sixty new farms for testing."),
    ("s28_poly_line", "A straight line cannot bend. Test error zero point five five. That is underfitting."),
    ("s29_poly_good", "A curve of degree two finds the inverted U. Test error zero point three one, about the size of the noise itself. Just right."),
    ("s30_poly_wild", "Degree twelve has thirteen coefficients for fourteen farms. It passes almost through every training point. Training error zero point zero three. But it swings wildly at the edges, and the test error explodes to thirty three point eight."),
    ("s31_depth", "Trees behave the same way. In the lab, deeper trees always fit the training districts better. But test error was lowest at depth two, and rose after that. Flexibility helps, up to a point."),

    # Test set once
    ("s32_test_once", "Which brings us to a golden rule. Touch the test set once. If you try ten tree depths and pick the one with the best test score, you have used the test set to choose. It is like sitting the same exam ten times and reporting your best mark."),
    ("s33_test_how", "Make all choices on the training data, with a validation set or cross validation, which comes in week eight. Open the test set once, at the end, and report that number."),

    # Decision tree
    ("s34_tree_intro", "Finally, the decision tree. It predicts by asking yes or no questions, one after another. Here are sixteen fictional loan applicants, with income and E M I share. Six of them defaulted."),
    ("s35_gini", "How does the tree pick a question? It wants groups that are pure, all default or all repay. Purity is measured by Gini impurity: one minus the sum of squared shares. A pure group scores zero. A fifty fifty group scores zero point five."),
    ("s36_root", "At the start, six of sixteen defaulted. Gini equals one minus six sixteenths squared, minus ten sixteenths squared. That is zero point four six nine."),
    ("s37_split1", "The tree tries every feature and every cut off. The best first question is: is the E M I share at most forty six point five percent? Yes: nine applicants, none defaulted. A pure group. No: seven applicants, six defaulted."),
    ("s38_weighted", "The left group's Gini is zero. The right group's is zero point two four five. Weighted by size, the Gini after the split is zero point one zero seven. A big fall from zero point four six nine."),
    ("s39_split2", "The right group is split again: is income at most fifty one thousand five hundred rupees? Five applicants, all five defaulted. The other two are a tie, one each, which the tree settles as no default."),
    ("s40_new_app", "Now a new applicant. Income forty thousand rupees, E M Is fifty five percent of income. Fifty five is more than forty six point five, so go right. Forty thousand is below fifty one thousand five hundred, so go left. Five out of five past applicants here defaulted. Prediction: default."),
    ("s41_not_causal", "One caution. In the lab, the tree's first question was about child marriage. That means it was the most useful single question for sorting districts. It does not mean child marriage causes stunting. A split is a prediction rule, not an effect."),

    # Policy and recap
    ("s42_policy", "So when is prediction enough? Whether to carry an umbrella depends on a forecast of rain. That is y hat. Whether a rain dance brings rain is a causal question. That is beta hat. A good prediction tells you where to act. It does not tell you what works."),
    ("s43_recap", "Three things to remember. One: y hat asks what will happen, beta hat asks what would change it. Two: judge predictions on test data, never on training fit. Three: more flexibility is not always better. Watch for overfitting."),
    ("s44_next", "Next week: Naive Bayes, k nearest neighbours and logistic regression, three ways to classify a loan applicant. Do Tuesday's lab before then. See you in class."),
]

GAP_AFTER = {
    "s01_hook": 0.8, "s02_promise": 0.8, "s08_leakage": 0.8, "s09_two_jobs": 0.6,
    "s12_quiz": 2.5, "s13_quiz_answer": 0.8, "s16_coef_why": 1.0, "s18_rct_result": 1.0,
    "s22_rmse": 0.8, "s25_lab_tree": 1.2, "s30_poly_wild": 1.0, "s33_test_how": 0.8,
    "s38_weighted": 0.8, "s40_new_app": 1.0, "s41_not_causal": 0.8, "s42_policy": 0.8, "s43_recap": 1.0,
}
DEFAULT_GAP = 0.45

EPISODE = {
    "scene": "Week05",
    "file": "Week05_Predict_or_Explain_explainer",
    "series": "Data Mining (B.Sc. Economics), hands-on course",
    "session": "Week 5: prediction versus causal inference; regression and a first tree",
    "title": "Predict or Explain? Prediction vs Causal Inference, Overfitting and Decision Trees | Week 5",
    "description": """
The same regression can do two jobs: predict y for new cases (a y-hat problem) or measure the effect of x on y
(a beta-hat problem). This Week 5 explainer covers the vocabulary of prediction, y-hat versus beta-hat, why a good
predictor can have meaningless coefficients, MAE and RMSE with a worked example, train/test splits, overfitting
(polynomials and tree depth), touching the test set once, and how a decision tree chooses its questions with Gini
impurity. Lab numbers come from 341 NFHS-5 districts; the loan applicants, crop farms and microcredit trial are
simulated practice data.
""",
    "chapters": [
        ("s01_hook", "One regression, two jobs"),
        ("s03_vocab_intro", "The words of prediction"),
        ("s09_two_jobs", "y-hat versus beta-hat"),
        ("s14_coef_intro", "Good predictions, meaningless coefficients"),
        ("s17_rct", "Good causal estimate, poor predictor"),
        ("s19_recipe", "Measuring prediction error: MAE and RMSE"),
        ("s23_lab_table", "The lab: baseline, regression, tree"),
        ("s26_overfit_def", "Overfitting"),
        ("s32_test_once", "Touch the test set once"),
        ("s34_tree_intro", "How a decision tree chooses: Gini"),
        ("s42_policy", "Prediction policy problems and recap"),
    ],
    "tags": ["DataMining", "MachineLearning", "Economics", "Prediction", "CausalInference", "Overfitting", "DecisionTree"],
}
