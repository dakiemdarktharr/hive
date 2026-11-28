[Sun18] Using counterfactual queries to improve models for decision-support (2018)
Unknown Journal
By Iiris Sundin, Peter F. Schulam, E. Siivola, A. Vehtari, Suchi Saria, S. Kaski - 1 citations - 0.1 cit./yr
PDF X

In this extended abstract, we generalize active learning to tasks where a human has to choose which action a to take for a target after observing its covariates ˜ x and predicted outcomes p (˜ y | ˜ x, a ) . An example case is personalized medicine and the decision of which treatment to give to a patient. We show that standard active learning, which is not aware of the ﬁnal task, would be very inefﬁcient, and we introduce a new problem of decision-making-aware active learning. We formulate the problem as ﬁnding the query with the highest information gain for the speciﬁc decision-making task, assuming a rational decision-maker. The problem can be solved particularly efﬁciently assuming an expert able to answer queries about counterfactuals. We demonstrate the effectiveness of the proposed method in a binary outcome decision-making task using simulated data, and in a continuous-valued outcome task on the medical dataset IHDP with synthetic treatment outcomes. The outcomes are predicted using Gaussian processes.
[Li24g] Distribution Guided Active Feature Acquisition (2024)
ArXiv
Date: 2024-10-04
By Yang Li, Junier B. Oliva - 3 citations - 1.4 cit./yr
PDF ✓

Human agents routinely reason on instances with incomplete and muddied data (and weigh the cost of obtaining further features). In contrast, much of ML is devoted to the unrealistic, sterile environment where all features are observed and further information on an instance is obviated. Here we extend past static ML and develop an active feature acquisition (AFA) framework that interacts with the environment to obtain new information on-the-fly and can: 1) make inferences on an instance in the face of incomplete features, 2) determine a plan for feature acquisitions to obtain additional information on the instance at hand. We build our AFA framework on a backbone of understanding the information and conditional dependencies that are present in the data. First, we show how to build generative models that can capture dependencies over arbitrary subsets of features and employ these models for acquisitions in a greedy scheme. After, we show that it is possible to guide the training of RL agents for AFA via side-information and auxiliary rewards stemming from our generative models. We also examine two important factors for deploying AFA models in real-world scenarios, namely interpretability and robustness. Extensive experiments demonstrate the state-of-the-art performance of our AFA framework.
[Min25] Information Acquisition with Uncertain Signal Structure (2025)
SSRN Electronic Journal
By Weicheng Min - 1 citations - 0.5 cit./yr
PDF X

Abstract unavailable
[Vat14] Active Learning for Undirected Graphical Model Selection (2014)
International Conference on Artificial Intelligence and Statistics, pp. 958-967
Date: 2014-04-01
By Divyanshu Vats, R. Nowak, Richard Baraniuk - 8 citations - 0.6 cit./yr
PDF ✓

This paper studies graphical model selection, i.e., the problem of estimating a graph of statistical relationships among a collection of random variables. Conventional graphical model selection algorithms are passive, i.e., they require all the measurements to have been collected before processing begins. We propose an active learning algorithm that uses junction tree representations to adapt future measurements based on the information gathered from prior measurements. We prove that, under certain conditions, our active learning algorithm requires fewer scalar measurements than any passive algorithm to reliably estimate a graph. A range of numerical results validate our theory and demonstrates the benefits of active learning.
[Dia24] Information-directed policy sampling for episodic Bayesian Markov decision processes (2024)
IISE Transactions, pp. 905 - 919
Date: 2024-08-19
By Victoria Díaz, A. Ghate - 1 citations - 0.4 cit./yr
PDF X

Abstract We consider finite-stage Markov Decision Processes (MDPs) under incomplete information, where the decision-maker only knows that the true transition probability and reward matrices belong to given, finite sets. The decision-maker interacts with the system over a finite number of episodes. The first episode begins with a probabilistic belief about the true probability and reward matrices. This belief is updated at the end of each episode using observed events. The goal is to maximize the expected total reward earned over all episodes. In the resulting model-based episodic Bayesian MDP, it suffices to only consider (the known) policies that are optimal to each one of the possible probability and reward matrices. Nevertheless, the decision-maker should execute policies that provide information about the true probabilities and rewards (exploration), but also exploit this knowledge to increase rewards. We propose a framework called Information-Directed Policy Sampling (IDPS). In each episode, the decision-maker balances the exploitation-exploration trade-off by executing a randomized policy that minimizes a so-called convex information ratio. We derive a regret bound that is independent of state- and action-space cardinalities when the set of matrices is exogenously determined. Numerical experiments show IDPS outperforming a state-of-the-art approach called Posterior Sampling.
[Lia17] Dynamic Information Acquisition from Multiple Sources (2017)
Unknown Journal
Date: 2017-03-18
By An-Nie Liang, Xiao-Sheng Mu, Vasilis Syrgkanis - 9 citations - 0.9 cit./yr
PDF ✓

Consider a decision-maker who dynamically acquires Gaussian signals that are related by a completely flexible correlation structure. Such a setting describes information acquisition from news sources with correlated biases, as well as aggregation of complementary information from specialized sources. We study the optimal sequence of information acquisitions. Generically, myopic signal acquisitions turn out to be optimal at sufficiently late periods, and in classes of informational environments that we describe, they are optimal from period 1. These results hold independently of the decision problem and its (endogenous or exogenous) timing. We apply these results to characterize dynamic information acquisition in games.
[Aru21] Deciding What to Learn: A Rate-Distortion Approach (2021)
ArXiv
Date: 2021-01-15
By Dilip Arumugam, Benjamin Van Roy - 34 citations - 5.8 cit./yr
PDF ✓

Agents that learn to select optimal actions represent a prominent focus of the sequential decision-making literature. In the face of a complex environment or constraints on time and resources, however, aiming to synthesize such an optimal policy can become infeasible. These scenarios give rise to an important trade-off between the information an agent must acquire to learn and the sub-optimality of the resulting policy. While an agent designer has a preference for how this trade-off is resolved, existing approaches further require that the designer translate these preferences into a fixed learning target for the agent. In this work, leveraging rate-distortion theory, we automate this process such that the designer need only express their preferences via a single hyperparameter and the agent is endowed with the ability to compute its own learning targets that best achieve the desired trade-off. We establish a general bound on expected discounted regret for an agent that decides what to learn in this manner along with computational experiments that illustrate the expressiveness of designer preferences and even show improvements over Thompson sampling in identifying an optimal policy.
[Nag13] Noisy Bayesian active learning (2013)
2012 50th Annual Allerton Conference on Communication, Control, and Computing (Allerton), pp. 1626-1633
Date: 2013-12-09
By Mohammad Naghshvar, T. Javidi, K. Chaudhuri - 24 citations - 1.9 cit./yr
PDF ✓

Consider the problem of noisy Bayesian active learning given a sample space, a finite label set, and a finite set of label generating functions from the sample space to the label set, also known as the function class. The objective is to identify the function in the function class that generates the labels using as few label queries as possible and with low probability of error despite possible corruption by independent noise. The key to achieving this objective relies on the selection of queries in a strategic and adaptive manner. The problem generalizes the problem of noisy generalized binary search [1]. This paper explores the connection between the above Bayesian active learning problem and the problem of information acquisition in which a Bayesian decision maker is responsible for dynamically collecting noisy observations so as to enhance her/his information in a speedy manner about an underlying phenomena of interest with a constraint on the probability of error. This view of the problem allows for developing a general lower bound on the expected number of queries to identify the function that generates the labels in terms of the observation noise statistics, the desired probability of error, and the cardinality of the function class. Furthermore, viewing the problem as an information acquisition problem enables a deterministic and Markov heuristic policy based on greedy maximization of Extrinsic Jensen-Shannon divergence [2]. The performance of this heuristic is compared with the state of the art strategies for noisy generalized binary search. In the case where the function class is sample-rich, it is shown that this heuristic is better than previous results and, in particular, matches the earlier proposed lower bound asymptotically.

PDF symbols - ✓ PDF available; X No PDF available; … PDF download attempt in progress

When presenting papers in your reply, fetch their DOIs with get_paper_info (show_doi=true) and present cite keys as [[cite_key]](https://doi.org/<DOI>). Use the Link returned by get_paper_info for papers without a DOI.

If you found relevant papers, show the best ones with display_references once you have finished searching. Users expect to see papers in a reference card (at most one per turn).
