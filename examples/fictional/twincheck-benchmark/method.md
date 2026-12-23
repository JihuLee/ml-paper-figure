# TwinCheck benchmark (target: NeurIPS)
We introduce TwinCheck, a benchmark that tests whether vision-language models read charts or guess from prior knowledge. Each item is a pair of twins.
Construction: (1) we collect charts with their data tables from public reports; (2) an annotator writes a question whose answer is a value or
comparison in the chart, with the original answer a; (3) we edit one cell of the data table so that the answer to the same question changes to a', and
re-render the chart with the same style; (4) two annotators answer both charts independently, and a pair is dropped if either
disagrees with a or a'. This leaves 2,400 pairs. Evaluation: a model answers the question on each chart separately, without knowing that a twin exists. A pair counts as correct only if
both answers are right (pair accuracy). If the model gives the original answer a on the edited chart, we count it as a prior error. We report pair accuracy
and prior-error rate.
