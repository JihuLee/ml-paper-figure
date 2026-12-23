# Budgeted Expert Routing (target: ICML, two-column width figure*)
Sparse mixture-of-experts layers run a fixed number of experts for every token, although tokens differ in difficulty.
We replace the fixed count with a per-token budget. A transformer block receives hidden states h_t for t = 1..T. A
linear router scores M = 8 expert feed-forward networks, p_t = softmax(W h_t). Experts are sorted by p_t and kept until
their cumulative probability reaches a threshold tau; the kept set is S_t. Easy tokens therefore keep one expert and hard tokens keep
several. Only the experts in S_t run. The layer output is o_t = sum over i in S_t of p~_{t,i} E_i(h_t), where p~ is p
renormalised over S_t. The attention sub-layer and the residual connections are unchanged. The router and the experts are trained
jointly with the language-modelling loss plus a budget loss L_budget = (mean |S_t| - b)^2, which keeps the average number of
experts per token near a target b. At inference the same threshold rule is used and no loss is computed.
