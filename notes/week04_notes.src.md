# Week 4 notes: exploratory data analysis and data storytelling

Data Mining for B.Sc. Economics · Module 2 · CO2 (clean, explore and visualise economic data) and CO8 (communicate results)

These notes follow Monday's stations and use the real outputs of Tuesday's lab (NFHS-5 districts) and Wednesday's worked example (Online Retail II). Every number, table and chart below comes from code that was run; the two small examples marked **fictional** are invented for teaching.

## 1. What exploratory data analysis is for

**Exploratory data analysis (EDA)** is the stage where you look at the data before you model it. The statistician John Tukey made the idea popular: first explore with pictures and simple summaries, and only then test or model. EDA has four aims:

1. **Understand** each variable: its unit, range, typical value and spread.
2. **Check** the data: impossible values, codes, gaps, duplicates (Week 3), and notes such as "based on few cases".
3. **Find** patterns: how variables move together and how groups differ.
4. **Question**: turn surprises into questions for the model and for the decision maker.

A simple **workflow** that works for almost every economic dataset:

| Step | Question | Tools | In Tuesday's lab |
| --- | --- | --- | --- |
| 1 Question | What decision or question is this for? | M1 page | Where should a nutrition drive start? |
| 2 Shape | What is one row? How many rows and columns? | `shape`, `head`, `info` | 35,464 rows (long) → 341 districts × 6 indicators (wide) |
| 3 One variable | What does each variable look like? | `describe`, histogram, box plot | Stunting: median {{V:median}}%, range {{V:min}}–{{V:max}}% |
| 4 Two variables | What moves together? | scatter, correlation, heatmap | r = {{V:r}} between women's schooling and stunting |
| 5 Groups | Do groups differ? Does the pattern hold inside groups? | box plots by group, `groupby` | State medians from {{V:low_state_median}}% to {{V:top_state_median}}% |
| 6 Findings | What would you tell a decision maker? | three sentences with numbers | Three findings, then a dashboard |

EDA is not the same as **confirmatory analysis**. A pattern you found by looking at many charts is a **hypothesis**. It needs a model, new data or a design that rules out other explanations before you can call it an effect.

## 2. Distributions: what one variable looks like

A **histogram** cuts the range into bins and counts the values in each. The number of bins changes the picture: too few hide the shape, too many make noise. A **density curve** (kernel density estimate) is a smoothed histogram: good for comparing shapes, but it can draw values that do not exist, such as stunting below 15%. A **box plot** shows five numbers: the **median** (line), the **quartiles** Q1 and Q3 (box), the whiskers, and points beyond 1.5 × IQR (dots).

The six indicators from the lab (real NFHS-5 Phase 1 districts):

{{T:summary}}

![Three views of the distribution of stunting](week04_img/chart1_stunting_distribution.png)

**Skewness** measures asymmetry. Near 0 is symmetric (stunting, {{V:skew_stunt}}). Positive means a long right tail (out-of-pocket spending per delivery, {{V:skew_oop}}): the **mean is pulled above the median** (Rs {{V:oop_mean}} against Rs {{V:oop_median}}). Negative means a long left tail (child anaemia).

**Log scales.** Money variables (income, consumption, prices, spending, firm size) are usually right-skewed. On a **log scale** equal distances are equal **ratios**: Rs 1,000 to Rs 2,000 takes as much space as Rs 5,000 to Rs 10,000. The log of out-of-pocket spending has skewness {{V:skew_logoop}}. A log changes the axis or the variable, not the facts; say so on the chart. A log needs values above zero.

![A right-skewed rupee variable on a normal and a log scale](week04_img/chart2_oop_log_scale.png)

## 3. Relationships: scatter plots, correlation and cause

A **scatter plot** shows two numeric variables, one point per unit (here, per district). The **correlation coefficient** r runs from −1 (perfect downward line) through 0 (no straight-line relationship) to +1 (perfect upward line). The **regression line** y = a + b·x is the straight line with the smallest squared vertical distances; its slope b is the average change in y for one unit more x.

In the lab, stunting = {{V:intercept}} + ({{V:slope}}) × women's schooling, with r = {{V:r}}: districts with 10 percentage points more women with 10+ years of schooling have, on average, {{V:slope10}} points of stunting.

![Scatter plot with a regression line](week04_img/chart3_scatter_school_stunting.png)

**Correlation is not causation.** Three reasons a correlation can mislead:

- **Confounding**: a third variable drives both. Richer districts have more schooled women *and* better food, water and health services.
- **Reverse causation**: y may drive x. Districts with more sick children may spend more on health care, so illness and spending rise together even if the spending helps.
- **Ecological fallacy**: a correlation between **district averages** does not tell you about **individual** mothers and children.

So write "goes with", "is associated with", "districts with more … have less …", never "causes", "reduces" or "leads to", unless the design supports it (later in the course).

**Anscombe's quartet.** The statistician Francis Anscombe built four small data sets with the same summary statistics:

{{T:anscombe}}

![Anscombe's quartet](week04_img/anscombe.png)

Set I is a noisy straight line; II is a curve; III is a perfect line with one outlier; IV has one point that creates the whole correlation. Same numbers, different stories: **always plot the data**.

## 4. Comparing groups, and Simpson's paradox

To compare groups, put them on the **same axis**: box plots side by side (with the dots when groups are small), grouped bars for averages, or **small multiples** (the same small chart repeated for each group). Order groups by the statistic, not alphabetically, and always show how many units each group has.

![Stunting by state](week04_img/chart5_stunting_by_state.png)

**Simpson's paradox**: a comparison of totals can reverse when you look inside groups. A **fictional** example about daily wages in two states:

{{T:simpson}}

![Simpson's paradox with fictional wages](week04_img/simpson.png)

State A pays more in **both** groups, yet State B pays more **overall**, because 70% of B's workers are graduates against 20% of A's. The overall comparison mixes two things: what each state pays a given worker, and **who works there** (the composition). Which comparison is right depends on the question: for "is a graduate better paid in A or B?", compare within groups.

**A real check in the lab.** Is the schooling–stunting link a between-state effect?

{{T:within}}

No reversal: the link is negative overall, between state averages and within states. But it is weaker within states ({{V:r_within}}) than between them ({{V:r_between}}), so part of the overall pattern is about **which state** a district is in.

## 5. Choosing the right chart

Start from the **question**, not from the chart menu.

| Question | Chart | Avoid |
| --- | --- | --- |
| How is one numeric variable spread? | Histogram, box plot, density | Pie, bar of every value |
| How do groups compare on an average? | Bar chart (axis from 0), sorted | 3-D bars, unsorted bars |
| How do groups compare on a distribution? | Box plots or strip plots side by side | A bar of means alone |
| Do two numeric variables move together? | Scatter plot (with a line if useful) | Two line charts |
| How does something change over time? | Line chart | Bar charts of many periods, pies |
| What share does each part have of a whole? | Stacked bar, or a pie with 2–4 slices | 3-D pie, pie with 10 slices |
| Where is it high or low? | Map (choropleth), or a ranked bar | Map without a legend or with raw counts |
| What are the exact values? | Table | A chart with 40 labels |

## 6. Misleading charts

**Truncated axis.** A bar's length encodes its value, so a bar chart's axis must start at 0. With the axis starting at {{V:trunc_base}}, Bihar's bar (mean stunting {{V:trunc_bihar}}%) is drawn {{V:trunc_drawn}} times as long as Kerala's ({{V:trunc_kerala}}%), although the real ratio is {{V:trunc_true}}. Line charts and scatter plots may start elsewhere, because they encode position, not length.

![The same four numbers with a truncated and a full axis](week04_img/truncated_axis.png)

**Dual axes.** Two series with two different y-axes can be made to cross, diverge or move together just by choosing the two scales. If you must compare two series in different units, use two panels on one time axis, or index both to 100 in a base period.

**3-D and pie charts.** In a 3-D pie the slices at the front look bigger than equal slices at the back, and the eye judges angles and areas badly. A sorted bar chart shows the same shares more accurately.

Other common tricks: cherry-picked time windows, missing units, area or bubble sizes scaled by radius instead of area, and colours that suggest a meaning (red for "bad") the data do not support.

## 7. Dashboards

A **dashboard** is a single screen or page that helps a person **monitor or decide**. Rules that work:

1. **One dashboard, one decision.** Write the decision as the title, as a question ("Where should a nutrition drive start?").
2. **KPI tiles** first: three to five big numbers with a short label and a unit (a KPI is a key performance indicator). Use red only for the number that calls for action.
3. **Layout** follows reading order: top left is read first, so put the most important element there; then the main comparison; detail and tables at the bottom or the right.
4. **Colour for meaning**: one highlight colour for what matters, grey for context. Do not give each category its own colour unless the reader needs to tell them apart.
5. **Few elements**: four to six. If you need more, you need two dashboards.
6. **Source, coverage and date** on the page: dashboards travel without their reports.

The lab's dashboard follows these rules:

![The lab dashboard](week04_img/dashboard_nfhs5_stunting.png)

## 8. Storytelling with data

The ideas below follow Cole Nussbaumer Knaflic's book *Storytelling with Data* (2015), in our own words.

- **Context first.** Who is the audience, what do they need to know or do, and how will they see it (a meeting, an email, a phone)?
- **One big idea.** Say it in one sentence with a point of view and what is at stake: "{{V:n40}} of {{V:n_dist}} Phase 1 districts have 40% or more of children stunted; {{V:n40_first}} are in {{V:n40_first_state}}; the drive should start there."
- **Choose the right visual** (Section 5), then **remove clutter**: borders, heavy gridlines, 3-D effects, legends that could be direct labels.
- **Focus attention** with colour, size and position: one highlight, everything else grey.
- **Titles that say the so-what.** "Stunting by state" describes the chart; "Bihar has the most districts with high stunting" tells the reader what to see.
- **Tell a story**: beginning (the situation), middle (the evidence and the tension), end (the action you recommend). For an economist the end is a decision, with its limits stated.

Audience changes the story: a minister needs the decision and its cost; a district officer needs her district's position and what to do; the public needs the meaning in plain words and the caution that these are survey estimates.

## 9. In the project: data preparation (Studio P2)

On Wednesday each team cleans its project data. The worked example cleaned **UCI Online Retail II**: two Excel sheets that overlap for 1–9 December 2010 ({{V:b_overlap_inv}} invoices in both), duplicates, cancellations, write-offs, zero prices, service codes and missing customers. The cleaning log reconciles every row and every pound:

{{T:retail_log}}

From {{V:b_raw}} raw lines to {{V:b_sales}} clean sales lines and {{V:b_cust_lines}} lines from {{V:b_customers}} customers. The cancellations are kept in their own file. Clean sales are worth GBP {{V:b_rev_sales}} million, more than the raw net GBP {{V:b_rev_raw}} million, because cancellations and bad-debt adjustments were negative.

## 10. Practice questions

1. Name the four aims of EDA and give an example of each from the NFHS-5 lab.
2. A variable has mean 4,214 and median 3,671. Is it skewed? In which direction? What chart scale would you try?
3. Why can a density curve mislead for a percentage that cannot go below 0?
4. r = −0.55 between women's schooling and stunting across districts. Write one correct and one incorrect sentence about it.
5. Give one confounder for the schooling–stunting association, and explain how it could create the pattern.
6. What do Anscombe's four data sets have in common, and what is the lesson?
7. In the fictional wage example, compute each state's overall average wage. Explain why the overall comparison reverses.
8. Which chart would you use for (a) monthly revenue over two years, (b) the share of revenue from five countries, (c) stunting against sanitation across districts, (d) stunting by state?
9. A bar chart of mean stunting starts its axis at 20. Bihar is 42.6 and Kerala 23.3. How many times longer is Bihar's bar than Kerala's, and what is the real ratio?
10. List the six rules for a dashboard. Which one does a dashboard with ten charts break?
11. Rewrite the title "Stunting by state, NFHS-5" so that it states the so-what.
12. In Online Retail II, why are cancellations set aside rather than deleted, and why is clean revenue higher than raw revenue?

{{ANSWERS}}
