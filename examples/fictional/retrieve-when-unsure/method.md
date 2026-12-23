# Retrieve When Unsure (target: ACL, two-column width figure*)
Standard retrieval-augmented generation retrieves passages once, using the question, before generation starts. Our method
retrieves during generation, only when the model is unsure. A frozen language model generates an answer sentence by sentence. After each
draft sentence s_k we take the lowest token probability in the sentence, c_k. If c_k is at least a threshold delta, the sentence is
accepted and appended to the answer. If it is lower, the draft is discarded: tokens with probability below delta are masked out of the draft, the
masked draft is used as the query to a dense retriever over a document index, and the top-3 passages are added to the
prompt. The model then regenerates the sentence with these passages, and the regenerated sentence is accepted without a second check. Generation stops at the end-of-sequence token.
Nothing is trained; the language model and the retriever are used as released.
