# Literature and similar applications, verified

Every entry below was opened and read during this run. Metadata for the papers was taken from the
DOI registration record (api.crossref.org) and the description of what each paper does comes from
its own abstract or introduction, on the publisher page or the authors' copy. Nothing here is from
memory. Anything that could not be verified is listed at the end, separately.

Verified 10 December 2026.

---

## 1. Literature review: six papers

| # | Paper | Venue, year | DOI | What it did | Relation to this project |
|---|---|---|---|---|---|
| 1 | M. Rebai, M. Le Berre, H. Snoussi, F. Hnaien, L. Khoukhi, "Sensor deployment optimization methods to achieve both coverage and connectivity in wireless sensor networks" | Computers & Operations Research, vol. 59, pp. 11-21, 2015 | 10.1016/j.cor.2014.11.002 | Covers an area with the minimum number of sensors while keeping them connected. Formulates an integer linear program solved exactly with CPLEX, plus a local search and a genetic algorithm as approximate methods. Reports that the ILP is optimal on small and medium instances and that all three beat regular deployment patterns. | Closest problem statement to ours: same objective (minimum sensors, both coverage and connectivity), and it already contains both a local search and a GA, which is the pair we compare. It assumes a continuous area with a distance-based link model and no obstacles; we work on a grid with opaque obstacles that block both sensing and communication, and we compare GA against MA under an equal evaluation budget rather than ILP against patterns. |
| 2 | P. A. Q. de Assis, L. R. Rodrigues, R. K. H. Galvao, R. J. M. Afonso, "A genetic algorithm method for improving suboptimal sensor arrangements in coverage and connectivity problems" | Applied Soft Computing, vol. 166, art. 112047, 2024 | 10.1016/j.asoc.2024.112047 | Places sensors to fully cover a field of interest with a connected network while opaque obstacles impair both sensing and communication. Tessellates free space with polygon set operations, defines CR-visibility, solves the minimum-sensor problem as an ILP with two alternative connectivity constraint sets, then refines the solution with a GA over integer variables. Shows a GA from random initialisation needs more sensors than the ILP, and that seeding the GA with the ILP solution lets it find a placement with fewer sensors. | The closest model to ours in the literature: obstacles block line of sight for sensing and for communication, exactly as in `wsn/terrain.py`. Its finding that a GA from random starts is weaker than a structured solution, and that seeding the population fixes it, is the same effect our grid-start initialisation and our memetic local search are built around. It has no MA and no memetic local search. |
| 3 | Y. Yoon, Y.-H. Kim, "Maximizing the coverage of sensor deployments using a memetic algorithm and fast coverage estimation" | IEEE Transactions on Cybernetics, vol. 52, no. 7, pp. 6531-6542, 2022 | 10.1109/TCYB.2021.3075986 | Derives upper and lower bounds on the coverage of a 2-D static deployment, then uses them to estimate coverage quickly under a pairwise-intersection assumption. The estimate is fast enough to sit inside a local search, which is used as part of a memetic algorithm that deploys a fixed set of sensors for maximum coverage. Reports better speed and coverage than previous techniques. | Direct support for the design choice that a local search inside a GA is what makes coverage optimisation tractable: it is the same architecture as our MA. The objective differs: it maximises coverage for a given sensor count, we minimise sensors under a coverage and connectivity requirement. It also estimates coverage while we compute it exactly on a 100 x 100 grid. |
| 4 | Z. Chen, S. Li, W. Yue, "Memetic algorithm-based multi-objective coverage optimization for wireless sensor networks" | Sensors, vol. 14, no. 11, pp. 20500-20518, 2014 | 10.3390/s141120500 | Models coverage control as a multi-objective problem (network coverage, effective node utilisation, residual energy) and solves it with MOCADMA, a memetic algorithm with a dynamic local search, using matrix-form chromosomes. | Shows the memetic pattern applied to coverage with more than one objective. Our objective is a single weighted sum with no energy term, which is a limitation we state in the report; this paper is the natural citation for the future-work step of moving to a Pareto formulation. |
| 5 | C.-P. Chen, S. C. Mukhopadhyay, C.-L. Chuang, T.-S. Lin, M.-S. Liao, Y.-C. Wang, J.-A. Jiang, "A hybrid memetic framework for coverage optimization in wireless sensor networks" | IEEE Transactions on Cybernetics, vol. 45, no. 10, pp. 2309-2322, 2015 | 10.1109/TCYB.2014.2371139 | Formulates permanent full coverage as a hybrid of disjoint set covers and dynamic coverage maintenance, and solves it with Hy-MFCO: an MA-based scheduling strategy with a dynamic chromosome structure to build disjoint sets, plus a heuristic recursive algorithm that wakes hibernating nodes when a set fails. Validated on a real WSN test-bed and in simulation. | Same metaheuristic family, different decision: it schedules which sensors are awake over time, we choose where sensors go. It is the citation for "memetic algorithms in WSN coverage" as a class, and a contrast for the fact that our problem has no time dimension. |
| 6 | H. Zhang, J. C. Hou, "Maintaining sensing coverage and connectivity in large sensor networks" | Ad Hoc & Sensor Wireless Networks, vol. 1, no. 1-2, pp. 89-124, 2005 | none in the journal version (book-chapter version: 10.1201/9780203323687.ch28) | Proves that if the radio range is at least twice the sensing range, complete coverage of a convex area implies connectivity among the working nodes, derives optimality conditions for selecting a working subset, and builds the decentralised OGDC density-control algorithm on them. | This is the connectivity threshold result the project's ranges are chosen against: our rc = 15 and rs = 10 give rc = 1.5 rs, below 2 rs, and the terrain is not convex, so coverage does not imply connectivity here and connectivity has to be a real term in the fitness. The report should state the theorem and then say explicitly that it does not apply to this setting. |

Verified extras, available if a seventh or eighth citation is wanted: J.-A. Jiang et al., "CoCMA:
energy-efficient coverage control in cluster-based wireless sensor networks using a memetic
algorithm", Sensors 9(6):4918-4940, 2009, doi:10.3390/s90604918 (abstract read); C.-K. Ting,
C.-C. Liao, "A memetic algorithm for extending wireless sensor network lifetime", Information
Sciences 180(24):4818-4833, 2010, doi:10.1016/j.ins.2010.08.021 (full text read; it also states the
Zhang and Hou theorem as its own premise).

### Where the metadata was checked

| Paper | Crossref record | Description read at |
|---|---|---|
| 1 | api.crossref.org/works/10.1016/j.cor.2014.11.002 | sciencedirect.com/science/article/abs/pii/S0305054814002780 (abstract and introduction) |
| 2 | api.crossref.org/works/10.1016/j.asoc.2024.112047 | sciencedirect.com/science/article/abs/pii/S1568494624008214 (highlights and abstract) |
| 3 | api.crossref.org/works/10.1109/TCYB.2021.3075986 | api.semanticscholar.org record for the same DOI (abstract; Crossref has no abstract for IEEE) |
| 4 | api.crossref.org/works/10.3390/s141120500 | Crossref abstract (MDPI deposits it) |
| 5 | api.crossref.org/works/10.1109/TCYB.2014.2371139 | researchers.mq.edu.au publication page (abstract; Crossref has no abstract for IEEE) |
| 6 | no DOI in Crossref for the journal version; Crossref has the book chapter 10.1201/9780203323687.ch28 | oldcitypublishing.com AHSWN 1.1-2 p.89-124 page (abstract, including the theorem) |

Small corrections to the version in the old PDF: paper 1 is 2015 (volume 59), which the old PDF has
right, and paper 3 is 2022 in the journal issue even though the IEEE early-access date is 2021.
Nothing in the old PDF's bibliography was wrong.

---

## 2. Similar applications: five tools, read from their own pages

| # | Tool | What it actually does | URL | How it differs from this project |
|---|---|---|---|---|
| 1 | ns-3 | "a discrete-event network simulator, targeted primarily for research and educational use", GPLv2, with models for Wi-Fi, WiMAX, LTE, routing protocols such as OLSR and AODV, and a real-time scheduler for emulation. | https://www.nsnam.org/about/ | It simulates what protocols do on a topology you hand it. It does not choose where the nodes go, has no coverage objective and no search: you place nodes in the script, it runs packets. |
| 2 | OMNeT++ | "an extensible, modular, component-based C++ simulation library and framework, primarily for building network simulators"; sensor networks come from separate model frameworks, and the INET Framework is its standard protocol library. Models are described in NED and C++, run through an Eclipse-based IDE or the command line. | https://omnetpp.org/intro/ | Same category as ns-3: a simulation platform, not a planner. It gives no placement optimisation and no notion of a sensing field; the deployment is part of the model the user writes. |
| 3 | Cooja (Contiki-NG) | The network simulator shipped with Contiki-NG. You create a simulation, add motes, and watch the network panel, mote output, timeline and radio messages while real Contiki-NG firmware runs on simulated nodes. | https://docs.contiki-ng.org/en/master/doc/tutorials/Running-Contiki-NG-in-Cooja.html | It runs firmware on a layout you create by hand. Its value is protocol and firmware behaviour, not the choice of positions, and it has no coverage metric or optimiser. |
| 4 | iBwave Design | Commercial wireless network design software for indoor and outdoor environments: propagation models and a component database, coverage, throughput and capacity prediction in 3D from CAD or floor plans, and, in its own words, "AI-powered building modeling, automatic AP and small cell placement, cable alignment, and built-in error checking". Outputs coverage maps, KPI-compliance reports and a bill of materials. | https://www.ibwave.com/products/ibwave-design | The only tool here that places equipment automatically, and the closest commercial analogue to what this project does. Differences: it plans Wi-Fi, DAS, private LTE/5G and public safety networks for buildings and campuses, with RF propagation and capacity models and a licensed component database, and its placement step is a built-in feature of a closed product. This project is an open teaching implementation of the minimum-sensor coverage and connectivity problem with a GA/MA comparison under a fixed evaluation budget, on a synthetic grid with binary disk sensing. |
| 5 | NeoSensors Network Planner | Free browser-based LPWAN coverage planner: you click the map to drop a LoRaWAN gateway or NB-IoT base station, pick one of five RF propagation models (Okumura-Hata, COST-231 Hata, free space, log-distance, ITU indoor), set terrain and device parameters, and read the coverage zone; it also builds an elevation profile to check line of sight, and exports to JSON or PNG. Its own FAQ says results suit "early planning and site selection" and should be validated with an on-site survey. | https://neosensors.com/network-planner | Gateway placement is manual, one click per site, and there is no search over placements and no sensor-count objective. It predicts radio coverage from propagation models; this project decides where the nodes go to cover every cell and stay connected. |

A sixth was read and is available if wanted: Tetcos NetSim, IoT and WSN module
(https://www.tetcos.com/netsim-iot.html). It models a WSN behind a 6LoWPAN gateway with 802.15.4
PHY and MAC, AODV and RPL routing and per-node energy, and offers a "quick-placement utility" for
building large sensor deployments. Like the simulators above it places nodes for convenience and
then simulates the stack; it does not optimise the placement.

### One claim in the old PDF that does not hold

The old report listed Actility ThingPark as "LoRaWAN coverage planning". I read
https://www.actility.com/thingpark-wireless/ and it describes ThingPark as an IoT mediation
platform and LoRaWAN network server (device catalogue, APIs, cloud connectors, network
administration), with no coverage or placement planning feature mentioned; the page also now says
Actility has been acquired by Netmore. Either find a separate Actility planning product page that
does claim coverage planning, or drop Actility and use one of the tools above. As written, that row
is not supported by the page.

---

## 3. Notes for the report

1. The gap statement for section 1.3 can be made precisely from these six. Rebai et al. have the
   same objective but a continuous area and no obstacles. de Assis et al. have obstacles blocking
   both sensing and communication, but no memetic local search and no equal-budget GA/MA
   comparison. Yoon and Kim use a memetic algorithm for coverage but maximise coverage for a fixed
   number of sensors. Chen et al. (2015) and Chen, Li and Yue (2014) apply memetic algorithms to
   scheduling and multi-objective coverage. None of them compares a GA and a memetic algorithm on
   the minimum-sensor, coverage-and-connectivity problem with line-of-sight obstacles under a
   matched evaluation budget. That is what this project contributes, and it is a modest claim.
2. Zhang and Hou is the only paper here whose result the project actively relies on, and it is a
   negative use: rc = 1.5 rs is below their 2 rs threshold and the terrain is not convex, so their
   implication fails and connectivity must be optimised. Quote the theorem, then say why it does
   not apply.
3. The repo itself cites no paper. The threshold result and the seven-paper bibliography live only
   in the stale `WSN-Deployment-Report.pdf`; `README.md` and the code contain no references. If the
   report is rewritten, the citation of Zhang and Hou has to be carried over by hand.
