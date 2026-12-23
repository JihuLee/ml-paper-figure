# Drift-Corrected Federated Averaging (target: ICML, two-column width figure*)
In federated learning, K clients hold private data that never leaves the device. In each round the server sends the global model w to all
clients, each client k runs several local gradient steps on its own data, and the server averages the returned models. Because client data differ,
the local models drift toward their own optima w_k*, and their plain average lands away from the global optimum. We correct the drift during local training. The server keeps
a control vector c, and each client keeps its own control vector c_k, both estimates of a gradient direction: c for all clients
together, c_k for client k alone. In every local step the client adds the correction c - c_k to its gradient g_k, so it moves in the direction
all clients agree on instead of its own. After the local steps the client sends the model change Delta w_k and the control change Delta c_k to the server. The
server adds the mean of Delta w_k to w and the mean of Delta c_k to c, and the next round starts. The method sends twice as much per round as
plain averaging. Raw data are never sent.
