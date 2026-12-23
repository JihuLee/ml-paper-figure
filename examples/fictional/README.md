# Made-up papers

Every method, benchmark and number here was **invented to test the skill**. None of it is a research claim, and some of the ideas
are close to published work. Each figure was drawn from the short text linked next to it, so you can compare the two.

Why made-up papers: a reader cannot answer from memory, so the figure and its caption have to carry the explanation. A reader
who had only the image and the caption answered the main questions correctly for the first four. The last one predates that check.

## Budgeted Expert Routing

Mixture of experts: each token keeps a different number of experts. [Input text](budgeted-expert-routing/method.md) · [all files](budgeted-expert-routing)

![Two tokens pass a router; the easy one keeps one expert and the hard one keeps four, up to the same cumulative-probability threshold](budgeted-expert-routing/figure1.png)

## Retrieve When Unsure

Retrieval during generation: a decision with two branches inside a loop. [Input text](retrieve-when-unsure/method.md) · [all files](retrieve-when-unsure)

![A draft sentence with no token below the threshold is accepted; otherwise the masked draft is used to retrieve passages and the sentence is generated again](retrieve-when-unsure/figure1.png)

## TwinCheck

Benchmark: one item built, verified and scored. [Input text](twincheck-benchmark/method.md) · [all files](twincheck-benchmark)

![A chart and its edited twin get different answers to the same question, two annotators verify the pair, and a model is scored on both charts](twincheck-benchmark/figure1.png)

## Drift-Corrected Averaging

Federated learning: what server and clients exchange, and how a local step is corrected. [Input text](drift-corrected-averaging/method.md) · [all files](drift-corrected-averaging)

![Clients add the server control minus their own control to each gradient, so the averaged model lands near the global optimum](drift-corrected-averaging/figure1.png)

## Uncertainty-Aware Module

Encoder, new module, decoder. This is the current version, with LaTeX math. [Input text](uncertainty-aware/methods.md)

![A frozen encoder feeds a module that samples features and scales them by one minus the uncertainty before a decoder](../../skills/ml-paper-figure/assets/example-figure1.png)

The [folder](uncertainty-aware) keeps the skill's first run with the [log and images of every critique round](uncertainty-aware/critique-log.md).
That figure passed every lint but left out the "1 − U" of the text, the kind of mistake the source check was later added to catch.
