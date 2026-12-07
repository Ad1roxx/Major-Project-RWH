# New slides since the last review

Content for the updated deck. Each slide gives bullets, speaker notes, a visual and its
source.

- **Paper:** `RWH_PAPER_FINAL (2).pdf` (15 Nov 2026), the newest version. Its text and
  numbers match `RWH_PAPER_FINAL (2).docx`. It is newer than `rwh_journal_paper_v5.tex`;
  see "Notes for us".
- **Figure paths:** relative to the repository root. The paper's figure numbers map to
  repository files as listed in "Notes for us".

---

## A. Framing and problem

### Slide 1: The real problem is runoff loss
Section: Problem and motivation
Replaces / follows old slide: replaces old slide 2 "Problem Definition"
Bullets:
- Chandrapur gets plenty of monsoon rain, but most of it runs off within days.
- Rain falls on clay-rich soils and mostly cropland, which shed water fast.
- For a typical heavy storm, about two-thirds of the rain becomes runoff.
- So we map where surface runoff can be captured, not where rain is short.

Speaker notes:
In our last review we framed this as a water-shortage problem. Once we put better data
behind it, that framing didn't hold. The district averages about 1,490 mm of rain a year,
almost all between June and September. The trouble is what happens to it. Ninety-six
percent of the soil is Clay Loam or Clay, two-thirds of the land is cropland, and for a
100 mm storm the runoff coefficient averages 0.64. The water leaves through the Wardha
and Wainganga rivers within days. So the project is now about capturing surface runoff:
where it can be held, given the rain, slope, soil, land cover and nearby demand.

Visual: `outputs/figures/fig01.png` (study area, Fig. 1 in the paper)
Source: Paper §1.1, §1.2, §4.6

### Slide 2: What the groundwater record actually says
Section: Problem and motivation
Replaces / follows old slide: replaces old slides 3 "Motivation" and 4 "Necessity of the Project"
Bullets:
- Government assessments rate every block in the district "Safe" for groundwater.
- Extraction is rising, but it remains far below the level that raises concern.
- We no longer claim groundwater depletion or a groundwater crisis.
- Recharging the aquifer is one possible use of the captured water, not the goal.

Speaker notes:
Our earlier slides said groundwater was being depleted. When we read the official
assessments, that wasn't supported. The Central Ground Water Board rated Chandrapur Safe
in its 2017 estimation, and the 2023 assessment by the state agency and the Board keeps
all fifteen blocks Safe, with district extraction around 29% against a 70% Safe
threshold. So we corrected the framing. The project maps surface rainwater-harvesting
suitability. Whether that water should recharge the aquifer depends on the aquifer, and
we come back to that near the end, where the Board's own recharge plan comes in.

Visual: one simple diagram: "Rain → runoff (most) → capture structure → recharge OR storage"
Source: Paper §1.1

---

## B. Data and pipeline changes since the last review

### Slide 3: An eleven-year rainfall surface
Section: Data and preprocessing
Replaces / follows old slide: replaces old slide 21 "Chandrapur - Precipitation"
Bullets:
- Rainfall now comes from eleven years of CHIRPS annual totals, not two years of months.
- We build the surface in code, with its source written into the file.
- The files used an undeclared fill value that could turn the mean wildly negative.
- We treat any impossible value as missing, so that can't happen.

Speaker notes:
The old slide used monthly data for 2024 and 2025. We replaced it with the mean of the
eleven CHIRPS version 3 annual totals from 2014 to 2024, built entirely in our own code.
We hit a hidden trap: CHIRPS stores minus 9,999 for missing cells but doesn't declare it
in the file header. On one file the naive mean came out at about minus 6,950 mm instead of
about 890. We now treat anything at or below minus 100 as missing. The decade mean is
about 1,490 mm, wetter than the older normal of about 1,245 mm usually quoted. We use the
recent decade because the criterion should describe the water available now.

Visual: two-number callout "naive mean −6,947 mm → guarded mean 889.6 mm", beside the
rainfall layer from `outputs/figures/fig06.png`
Source: Paper §3.3

### Slide 4: The soil-legend error we found
Section: Data and preprocessing
Replaces / follows old slide: replaces old slide 22 "Chandrapur - Soil Texture"
Bullets:
- A desktop re-export silently dropped the soil file's legend.
- Our class names were assumed, and three of the four were wrong.
- The dominant class is Clay Loam, not Silt Loam, and was scored as the best soil.
- We recovered the original metadata, corrected the mapping and re-ran everything.
- This one fix moved the map more than any algorithm choice.

Speaker notes:
This is the most important correction in the project, and we found it ourselves. The soil
raster lost its legend when it was re-exported in desktop GIS, and the earlier version
assigned names by assumption. Code 4 covers about 78% of the district. We had read it as
Silt Loam and given it the top score, but it's actually Clay Loam. Two other classes were
also swapped. We went back to the original SoilGrids download, read the legend from its
metadata and fixed the lookup on 2 October 2026. Every result was regenerated. The High
share fell by about 12 percentage points, more than switching any algorithm. The old
slide 22 legend and every result on old slides 35 to 50 are from before this fix.

Visual: before/after soil legend side by side (Sand / Silt Loam / Sandy Clay Loam /
Silt Clay Loam → Clay / Clay Loam / Sandy Clay Loam / Loam), with the soil layer from
`outputs/figures/fig06.png`
Source: Paper §3.5, §5.4; `docs/SOIL_LEGEND_CORRECTION.md`

### Slide 5: Getting the grid right
Section: Data and preprocessing
Replaces / follows old slide: follows old slide 27 "Our Implemented Methodology"
Bullets:
- Every layer goes onto one grid of about 123,000 cells inside the district.
- Class layers use nearest-neighbour resampling: averaging class codes invents fake classes.
- Area statistics use each cell's true area, because cells shrink with latitude.
- Small gaps at the district edge are filled from the nearest real value.
- A cell is scored only when most of the total weight has real data.

Speaker notes:
These are small decisions that change results if you get them wrong. Averaging two land
cover codes, cropland 12 and cropland mosaic 14, gives 13, which is urban land, so class
layers are resampled by nearest neighbour. The grid is in latitude and longitude, so
cells get narrower further north, and every area figure uses the true cell area. Our
computed district area matches the official figure to 99.7%, which checks both the mask
and that correction. Layers stop at slightly different places along the edge, so we fill
those small gaps. The coverage gate came from a real problem: early on, many of our top
sites sat on cells scored from only two criteria.

Visual: `outputs/figures/fig03.png` (preprocessing chain, Fig. A1)
Source: Paper §3.2, §4.3

### Slide 6: How rainfall and settlement are scored now
Section: Methodology
Replaces / follows old slide: replaces old slide 39 "How Each Criterion Is Scored"
Bullets:
- Rainfall is scored by rank within the district, because the whole district is wet.
- Every other continuous criterion keeps fixed, physically justified anchor points.
- Settlement uses a gentle peak instead of a flat four-kilometre plateau.
- The flat plateau gave many cells identical scores and produced tied sites.

Speaker notes:
Old slide 39 said rainfall used a fixed ramp. It doesn't. In absolute terms every cell in
Chandrapur is wet, so fixed rainfall bands would give almost everyone the same score.
We score rainfall by its position within the district, from 0.2 for the driest cell to
1.0 for the wettest. The cost is that a cell would score differently in a wetter
district, and we say so openly. Slope, drainage and settlement keep fixed anchors, so a
4 degree slope scores the same anywhere. For settlement, a flat top between 1 and 5 km
gave many cells identical scores, so it now peaks at 3 km and falls away gently.

Visual: `outputs/figures/fig05.png` (scoring functions, Fig. A2)
Source: Paper §4.2, Table 4

### Slide 7: Checking our weights two ways
Section: Methodology
Replaces / follows old slide: follows old slides 30 "AHP Working Process" and 37 "Combination 3"
Bullets:
- Our first Fuzzy-AHP silently reproduced the ordinary weights.
- Its spread cancelled out mathematically; an additive spread fixed it.
- With no record of how the weights were agreed, we stress-tested the matrix.
- Our matrix sits in the middle of the range of acceptable matrices.

Speaker notes:
Two checks on the weighting. First, our original Fuzzy-AHP multiplied every judgement by
the same spread factor. That scales every row equally, the factor cancels when the
weights are normalised, and we got back the ordinary weights to three decimals. That
looks like confirmation, but it compares nothing. We switched to an additive spread of
one Saaty step. Second, the matrix was agreed once with no revision history, so we
audited it. We moved each of the 15 judgements one step either way, and generated 4,000
random matrices, keeping the 1,013 that are consistent and rank the criteria the same way.
Every one of our weights falls between the 40th and 63rd percentiles of those.

Visual: diagram of a weight distribution from the accepted random matrices with "our
weight" marked near the middle
Source: Paper §4.2.1, §4.2.2

---

## C. New and revised findings

### Slide 8: The updated baseline map and shortlist
Section: Results
Replaces / follows old slide: replaces old slides 40 "Baseline Result" and 41 "Top-Ranked Candidate Sites"
Bullets:
- About 6% of the district is now highly suitable, a much more selective zone.
- Sites now span Loam, Sandy Clay Loam and Clay Loam, not one misread class.
- Most of the top five sit on Loam, a scarce soil.
- Almost every site is on cropland, the district's dominant land cover.

Speaker notes:
With the corrected data, 6.44% of the district, about 735 square kilometres, is highly
suitable, against 18.51% in our last review. The weights didn't change; the soil
correction did most of this. The 25 sites score from 0.957 down to 0.854. Before the fix
every site sat on the same misread soil class. Now there are 10 on Clay Loam, 9 on Loam
and 6 on Sandy Clay Loam. Four of the top five are on Loam, which covers less than half
a percent of the district, so the model is picking out a scarce favourable soil. We test
how much the shortlist depends on that later.

Visual: `outputs/figures/fig07.png` (baseline map with 25 sites, Fig. 4)
Source: Paper §5.1, §5.2, Tables 6 and 7

### Slide 9: Analyst decisions outweigh algorithm choice
Section: Results
Replaces / follows old slide: replaces old slide 45 "Finding: Aggregation Matters More Than Weighting"
Bullets:
- Choices made before any algorithm runs move the map the most.
- How rainfall is scored, and where class cutoffs sit, matter most.
- Whose judgements set the weights, and data errors, come next.
- Switching between the four algorithms moves the High share by under two points.

Speaker notes:
This is our main finding, and it replaces the old "aggregation matters more than
weighting" slide. We measured every decision on the same surface. Switching rainfall from
percentile to fixed bands moves the High share by about 31 percentage points. The choice
of class cutoff scheme spans about 36 points. The five scenarios, which only change the
judgements, span about 16. The soil fix moved it by about 12. Against that, switching
from WLC to TOPSIS moves it by about 1 point and AHP to Fuzzy-AHP by about half a point.
So the analyst's decisions are 13 to 38 times larger than the algorithm effects.

Visual: `outputs/figures/fig12.png` (effect sizes, Fig. 7)
Source: Paper §5.4, Fig. 7

### Slide 10: The algorithm changes sites, not area
Section: Results
Replaces / follows old slide: replaces old slides 36–38, 44 (the four combinations)
Bullets:
- TOPSIS and WLC classify almost the same amount of land as High.
- But TOPSIS replaces half of the top ten sites.
- Fuzzy-AHP changes neither the area nor the top ten.
- Part of TOPSIS's effect comes from using one set of cutoffs on two differently shaped scores.

Speaker notes:
On area, the algorithm barely matters. The four variants put between about 5% and 6.4% of
the district in High. Where it does matter is the shortlist. WLC adds scores up, so a
strong criterion can make up for a weak one. TOPSIS squares each shortfall, so one weak
criterion hurts more. That reorders the closely packed top candidates, and TOPSIS shares
only 5 of the baseline's top 10. TOPSIS scores also sit lower and spread wider, so the
same 0.65 and 0.85 cutoffs aren't neutral between the two methods. When we matched the
class sizes, about half the disagreement turned out to be the cutoffs and half was
genuine re-ranking.

Visual: `outputs/figures/fig10.png` (four variants, Fig. 5); optional `outputs/figures/fig21.png`
Source: Paper §5.3, §5.4, Table 8

### Slide 11: A matching map can still pick different sites
Section: Results
Replaces / follows old slide: new (refines old slide 45's "Correlation ≠ ranking stability")
Bullets:
- Two maps can correlate almost perfectly and still recommend different places.
- The top candidates score very close together, so small changes reorder them.
- Surface robustness and decision robustness are different questions.
- We report both: map agreement and how many top sites are shared.

Speaker notes:
This refines a point we made last time. The TOPSIS surface correlates with the baseline
at 0.964 in rank terms and gives the same class to 87% of the district. A study reporting
only correlation would say the method doesn't matter. Yet TOPSIS replaces half of the top
ten. Candidate scores near the top are tightly bunched, so small differences reorder them
without visibly changing the map. A planner visits sites, not a correlation coefficient,
so we report surface agreement and top-site overlap side by side.

Visual: simple diagram: two near-identical maps, with the top-10 lists beside them
sharing 5 of 10
Source: Paper §5.3, Table 10

### Slide 12: Why rainfall is scored within the district
Section: Results
Replaces / follows old slide: new
Bullets:
- We tried scoring rainfall against fixed, absolute bands instead.
- Almost the whole district then scores high on rainfall.
- The High share jumps, and the entire top ten is replaced.
- Within one district, ranking rainfall is the only way it separates places.

Speaker notes:
Rainfall carries 43% of the weight, and it's the one criterion scored against the
district's own spread. We checked what happens with fixed bands instead. Chandrapur's
1,189 to 1,714 mm falls entirely in the top three bands, so rainfall becomes nearly
uniform. The High share rises to about 38%, Low almost vanishes, and none of the top ten
survive. It's the largest single effect in the study. Fixed bands would make the model
easier to move to another district, but inside this one the most heavily weighted
criterion would barely separate locations, so we keep the percentile and state its cost.

Visual: two small maps side by side, "percentile rainfall" vs "fixed bands", or a bar
of High share (about 6% vs about 38%)
Source: Paper §5.6, Table 12

### Slide 13: Five planning scenarios
Section: Results
Replaces / follows old slides: replaces old slides 46 "Scenario Comparison" and 47 "Five Planning Scenarios"
Bullets:
- Five scenarios apply different planning priorities to the same data.
- They move the map far more than any algorithm does.
- Most scenarios still pick the same top site.
- Fertile farmland is now complete; it and low-earthwork are proxies.

Speaker notes:
The scenarios change only the expert judgements. Together they move the High share
across a range of about 16 percentage points, roughly 17 times the aggregation effect.
Some directions aren't intuitive: "maximise recharge" lowers the High share, because it
raises the weight on soil, and the dominant soil scores only 0.60. "Low-earthwork"
raises it most, because nearly the whole district is flat. The shortlists are steadier
than the areas. Four of the five scenarios pick the same top site, and the baseline's
is about 3.5 km away. Fertile farmland, marked "to be confirmed" last time, passes the
consistency check and is now in every comparison.

Visual: `outputs/figures/fig15.png` (scenario weights and High share, Fig. 8)
Source: Paper §4.5, §5.7, Tables 13 and 14

### Slide 14: Where all methods agree
Section: Results
Replaces / follows old slide: new
Bullets:
- 15 sites are chosen by every algorithm variant.
- About 530 km² is classed High by every variant.
- We propose these as the priority zone for field screening.
- Agreement means stability across methods, not that the sites are correct.

Speaker notes:
We combined the four variants' shortlists with a Borda count: a site earns points for
its rank in each method's list, and nothing from a method that didn't pick it. Of 35
proposed locations, 15 are chosen by all four. Across the scenarios agreement is much
weaker, 2 of 61, because changing the planning question moves the answer more than
changing the arithmetic. The 15 sites and 528.5 square kilometres don't depend on which
method a planner trusts, so they're our field-screening priority. But agreement isn't
correctness. All four methods share the same data, so they can agree and be wrong
together. The soil error showed exactly that.

Visual: `outputs/figures/fig16.png` (agreement rasters, Fig. 9)
Source: Paper §4.5, §5.8, Tables 15 and 16

### Slide 15: Weight is a poor guide to influence
Section: Results
Replaces / follows old slide: replaces old slides 48 "Three Independent Sensitivity Tests", 49 "Map Removal Sensitivity" and 50 "Assigned Weight vs Effective Weight"
Bullets:
- "Importance" means three things: the weight, how far the map moves, which sites change.
- Slope raises every score but separates few places; rainfall separates places.
- Within the High zone, a criterion reorders sites only if its contribution still varies.
- Rainfall and soil overlap mildly, too weakly to explain the method differences.

Speaker notes:
We replaced "effective weight" with a cleaner idea. A criterion that scores high almost
everywhere, like slope in a flat district, lifts every score without telling places apart.
Slope supplies 1.4 times its weight in level but only 0.43 times in variance, while
rainfall supplies 72% of the variance. Inside the High zone, where every candidate
already scores well, a criterion can only reorder sites if its weighted contribution
still differs between them, and that predicts which removals disrupt the shortlist.
Under plus or minus 20% weight changes, about 88% of the top ten stays. On overlap:
rainfall and soil correlate at 0.45, a weak dependence.

Visual: `outputs/figures/fig18.png` (level vs variance, Fig. 11); optional `outputs/figures/fig17.png`
Source: Paper §5.5, §5.9, Tables 18 and 19

### Slide 16: The Loam test
Section: Results
Replaces / follows old slide: new
Bullets:
- We lowered Loam's score to the next soil class's and re-ran everything.
- The map barely changes.
- The head of the shortlist reshuffles: most of the top five change.
- The top sites depend on Loam being mapped correctly at 250 m.

Speaker notes:
Four of our top five sites sit on Loam, which covers only 0.38% of the district. So we
asked how much rides on that. We rescored Loam from 1.00 to 0.80, the score of Sandy Clay
Loam. The High share moved from 6.44% to 6.40%, so the map doesn't depend on it. But only
2 of the top 5 survived, along with 6 of the top 10 and 20 of the top 25. The top site
survived, shifting 1.7 km within its cluster. The head of the shortlist is conditional on
Loam being mapped correctly at the 250 m resolution of SoilGrids, which a field check
should confirm.

Visual: `outputs/figures/fig09.png` (site dispersion; see "Notes for us" on the figure mapping)
Source: Paper §5.2, §5.9

---

## D. Agreement with recorded water works

### Slide 17: Comparing the maps with recorded works
Section: Agreement test
Replaces / follows old slide: replaces old slide 28's "Validation plan" bullet (now carried out)
Bullets:
- We compared every map with geotagged government water works from NRSC's Bhuvan portal.
- AUC measures how often a work outranks a random cell; 0.5 means random.
- Every map we built ranks recorded works above random land.
- High land holds about twice its area share of works.

Speaker notes:
Last time this was a plan. We pulled 82,289 MGNREGA geotags for all fifteen blocks from
Bhuvan, kept the two water-work categories, and thinned them to one per small
neighbourhood: 3,119 works. Against 10,000 random district cells, the baseline scores
an AUC of 0.661, and all 20 surfaces, four methods times five scenarios, fall between
0.63 and 0.72 with intervals above 0.5. As a control we shuffled the map randomly, and
that gives 0.496, exactly what chance should give. High land holds 1.93 times its share
of works, and Low land about half.

Visual: `outputs/figures/fig_val_roc.png` and `outputs/figures/fig_val_gain.png` (Fig. 12)
Source: Paper §4.7, §5.10, Table 20

### Slide 18: What the "water works" really are
Section: Agreement test
Replaces / follows old slide: new
Bullets:
- Two of us labelled geotag photos blind, without knowing each work's category.
- Most recorded "water works" turned out not to be harvesting structures.
- So our agreement figure is a lower bound, not accuracy.
- Our two labellers agreed only moderately, which we report.

Speaker notes:
The government records only give a category code, so we checked what they contain. Two
of us coded 240 blinded geotag photos. Depending on how strict the rule is, only about
17% to 50% of the water-category works show a harvesting structure. That means between
half and five-sixths of our "presence" points aren't structures at all, which pulls every
AUC towards 0.5. So the 0.66 is a lower bound on agreement with real structures. Our
labellers agreed on 76% of photos, a kappa of 0.46, which is moderate. Using only
photo-confirmed works gives higher figures, but on very small samples.

Visual: grid of four example photo categories (structure / not a structure), without
people visible
Source: Paper §4.7, §5.10, §5.13

### Slide 19: What agreement can't tell us
Section: Agreement test
Replaces / follows old slide: new
Bullets:
- Works are built where land, budgets and administration allow, not only where suitable.
- Agreement means "closer to where works were built", not "better for harvesting".
- The fertile-farmland scenario scores highest only because these works sit on cropland.
- A shuffled-map control gives random, so the agreement isn't an artefact.

Speaker notes:
We have to be careful about what this shows. Agreement with where MGNREGA built works
isn't agreement with an ideal. The fertile-farmland scenario gets the highest AUC, 0.71,
but that's because 88% of works sit on cropland against 61% of random cells, and that
scenario raises the land-cover weight. It means closer to where works were built, not
better for harvesting, so we can't use it to rank scenarios. The method ordering does
hold: changing the judgements moves agreement more than changing the aggregation rule,
which moves it more than changing the weighting method, the same order as the map.

Visual: `outputs/figures/fig_val_map.png` (works over the baseline classes, Fig. 13)
Source: Paper §5.10, §5.13

---

## E. Surface suitability against aquifer capacity

### Slide 20: The Board's recharge sites fall on our Low land
Section: Agreement test
Replaces / follows old slide: new
Bullets:
- The Central Ground Water Board proposes recharge structures across the district.
- Most of them fall on land our model classes Low.
- The two maps answer different questions: capturing runoff, or aquifer room.
- North-eastern blocks judged unfit for recharge hold much of our High area.

Speaker notes:
We also scored the Board's 418 proposed recharge structures. Against the same random
cells the AUC is 0.36, below chance, and 70% of them sit on our Low land. That isn't a
contradiction. Our model asks where plenty of rain falls on gentle, farmed land with
drainage and demand nearby, which favours the wetter north-east. The Board asks where
the aquifer has empty space, which favours the drier west and south. It judges recharge
infeasible in six north-eastern blocks where the water table is shallow and rising.
Those blocks hold 43% of our High area and 13 of our top 25 sites.

Visual: map of the six recharge-infeasible blocks over our High zone, with the Board's sites as points
Source: Paper §5.11

### Slide 21: Using both maps together
Section: Discussion
Replaces / follows old slide: new
Bullets:
- Our map finds runoff worth capturing; the Board's map says what to do with it.
- Where recharge is feasible: percolation tanks, check dams, recharge shafts.
- Where it isn't: storage, such as farm ponds and village tanks.
- Our scoring favours permeable soils; storage structures would prefer clay.

Speaker notes:
We didn't tune our model to the Board's points, and we don't think we should. Doing so
needs depth-to-water and aquifer data we don't have, and it would be circular. The fair
use is at block level. A High zone in a block where recharge is feasible suits recharge
structures. A High zone where the water table is already shallow suits storage, ponds
and tanks for dry-season use. There's one more caveat: our soil scoring ranks Loam above
Clay because it favours water soaking in at the structure. A storage-oriented version
would reverse that order, and it's on our future work list.

Visual: 2 × 2 decision grid: "our map High/Low" × "recharge feasible / not" → structure type
Source: Paper §5.11, Table 21, §4.2

---

## F. Hydrology update

### Slide 22: Runoff is higher than we showed before
Section: Results
Replaces / follows old slide: replaces old slide 42 "Derived Hydrological Surfaces"
Bullets:
- We recomputed the runoff surfaces with the corrected soil groups.
- Clay soils shed far more water than the misread legend suggested.
- For a heavy storm, about two-thirds of the rain now runs off.
- This supports the runoff-loss framing; runoff stays outside the weighted model.

Speaker notes:
The Curve Number method estimates runoff from land cover and soil group. With the soil
legend corrected, most of the district moved into the group that sheds the most water.
For a 100 mm design storm the mean runoff coefficient is now 0.64, up from 0.35 on our
old slide 42, and Curve Number 89 covers about 63% of the district. That's why the
problem is runoff loss. We keep these surfaces out of the weighted model on purpose,
because runoff depends on land cover, soil and rainfall, which are already weighted.

Visual: `outputs/figures/fig_hydrology.png` (Fig. A13)
Source: Paper §4.6, §5.12, Table 22

---

## G. Outputs, deliverables and status

### Slide 23: The application today
Section: Implementation
Replaces / follows old slide: follows old slide 10 "Workflow Diagram"
Bullets:
- The app now has five pages: Map, Candidate sites, Robustness, Agreement, Method.
- Weights can be edited in a pairwise-matrix dialog with a live consistency check.
- The map adds data layers, algorithm site overlays, recorded works and collapsible panels.
- Sites can be listed for any method and scenario, and shown on the map.

Speaker notes:
The application has grown since the last review. It's a Streamlit app with a shared
sidebar for scenario, algorithm and weights, and five pages. The map lets you inspect any
input layer by clicking, overlay each algorithm's sites, and show the MGNREGA works and
photo-confirmed structures. The Candidate sites page lists the top sites for any method
and scenario combination, compares two sites side by side, and opens any site on the
map. The Robustness page runs sensitivity, consensus and the algorithm comparison, and
says which settings each result was computed for. Every page keeps the caveats in view.

Visual: `docs/ui_after/phase3/1440_map.png` and `docs/ui_after/phase3/1440_site_cards_farmland.png`
Source: git log `bc35bec`, `1eb23f1`, `075776c`, `026829f`, `b7e8afe`; `docs/UI_CHANGES.md`

### Slide 24: Limitations and future scope
Section: Conclusion
Replaces / follows old slide: new (extends old slide 53)
Bullets:
- No aquifer or depth-to-water layer; storage isn't modelled.
- Recorded works are presence-only category codes; one district; one team's judgements.
- Next: verify works record by record, and add aquifer and geology layers.
- Next: a storage variant, and a learned model compared with our weights.

Speaker notes:
We want to be clear about what this work doesn't show. Our criteria are surface
controls, with no depth-to-water or aquifer layer, and the Board's comparison shows that
matters. Storage structures aren't modelled. The recorded works are category codes,
built where people had land and budgets, and we only have presence points. Everything is
one district, and the weights are one consistent view from our team. Next we'd verify
works individually, add the Board's depth-to-water and feasibility maps plus geology,
build a storage-oriented variant with the soil order reversed, and fit a learned model to
compare against the AHP weights.

Visual: two columns, "Not covered" and "Next step"
Source: Paper §5.13, §5.14

### Slide 25: Status: paper and progress
Section: Conclusion
Replaces / follows old slide: replaces old slides 51 and 52 "Project Progress"
Bullets:
- All five phases are now complete, including testing and the agreement test.
- The full journal manuscript is written, with every figure reproducible from code.
- The target journal is still to be chosen.
- Natural-language query handling was dropped from scope.

Speaker notes:
Phase 5 was "ongoing" last time. Testing now includes an end-to-end check of the whole
app, re-scoring takes about a tenth of a second, the interface has been rebuilt, and the
real-world comparison with recorded works is done. The journal manuscript covers the
scoring, the sensitivity work, the method comparison and the agreement test. Every table
and generated figure is regenerated by scripts in our repository, with random steps
seeded. We haven't chosen a target journal yet. "Complex query handling" from the old
slide was a natural-language interface, and we removed it from scope to focus on the
analysis.

Visual: the old phase diagram with every phase marked complete
Source: Paper "Data availability and reproducibility"; `CHANGELOG.md` (2026-07-29, natural-language layer removed; "The target journal is deferred"); `tools/smoke_test.py`

### Slide 26: Conclusion
Section: Conclusion
Replaces / follows old slide: replaces old slide 53 "Conclusion"
Bullets:
- About 6% of Chandrapur is highly suitable for capturing surface runoff.
- Analyst decisions move the map far more than the choice of algorithm.
- 15 sites chosen by every method form the priority zone for field screening.
- The map agrees with recorded works, and must be read beside aquifer capacity.

Speaker notes:
To close: the district's problem is runoff loss, not a groundwater crisis, and we map
where that runoff can be captured. Under the corrected data, 6.44% of the district is
highly suitable, with 25 explained candidate sites. The decisions an analyst makes,
how rainfall is scored, where cutoffs sit, whose judgements set the weights, and whether
the data are right, outweigh the algorithm. Fifteen sites survive every method, and we
propose them for field screening. The map agrees with where government water works were
built, as a lower bound, and the Board's recharge plan shows it has to be read with an
aquifer-capacity map before anything is built.

Visual: `outputs/figures/fig04.png` (illustrated framework, Fig. 2)
Source: Paper §6

---

## Old slides that are now out of date

- **Slide 2, Problem Definition:** claims groundwater depletion. **Replace with new slide 1.**
- **Slide 3, Motivation:** "groundwater levels are declining". **Replace with new slide 2.**
- **Slide 4, Necessity of the Project:** "increasing water scarcity". **Replace with new slide 2.**
- **Slide 5, Literature Review (papers [1]–[4]):** LLM and natural-language papers. That
  layer was removed from scope, and the paper doesn't cite them. **Delete.**
- **Slide 13, Technology Details:** missing Streamlit, Folium, SciPy and pandas. **Edit:**
  "Python · GeoPandas, Rasterio, NumPy, SciPy, pandas · Streamlit and Folium app ·
  QGIS and Matplotlib figures".
- **Slide 14, Gaps Identified:** "No real-time/IoT systems [1], [2], [3]" cites dropped
  papers. **Edit:** delete that bullet.
- **Slide 16, Geographic Stats:** rainfall ~1245 mm is the older normal. **Edit:** "Mean
  annual rainfall 2014–2024: about 1,490 mm (older normal about 1,245 mm)."
- **Slide 17, Criteria Finalization:** says every criterion appears in all of papers
  [5]–[12]; the paper's coding finds settlement in two of eight. **Edit:** "Slope and land
  cover appear in all eight studies; settlement proximity in two, included for demand."
- **Slide 20, Chandrapur - Slope:** "Units: degrees or percent". **Edit:** "Units: degrees
  (GDAL Horn method)."
- **Slide 21, Chandrapur - Precipitation:** 2024–2025 monthly data. **Replace with new slide 3.**
- **Slide 22, Chandrapur - Soil Texture:** wrong legend (Sand, Silt Loam, Silt Clay Loam).
  **Replace with new slide 4.**
- **Slide 23, Chandrapur - Land Use Land Cover:** period "2024 to 2025". **Edit:** "MODIS
  MCD12Q1 v6.1, 2024 product, about 463 m."
- **Slide 25, Chandrapur-Rivers:** drainage density "e.g., 1 km × 1 km". **Edit:** "Drainage
  density: channel length within a 2.5 km radius, divided by the window's true area."
- **Slide 27, Our Implemented Methodology:** drainage as distance-to-river by chamfer
  transform; land cover and population "optional". **Edit:** "Drainage density (2.5 km
  window); all six criteria required; coverage gate at 80% of weight."
- **Slide 28, Proposed Methodology:** TOPSIS, Fuzzy-AHP, scenarios, editable weights,
  sensitivity and the works comparison are now done. PROMETHEE and Boolean exclusion masks
  were not built. **Edit:** "Implemented: TOPSIS, Fuzzy-AHP, five scenarios, editable
  weights, sensitivity, agreement test. Not built: PROMETHEE, exclusion masks."
- **Slide 31, Working of MCDA:** classification by 33rd/67th percentiles; min–max-style
  rescaling. **Edit:** "Classes use fixed cutoffs: Low ≤ 0.65 < Medium ≤ 0.85 < High.
  Criteria use anchored ramps, lookups or district percentile."
- **Slide 32, MCDA Workflow (graphic):** shows percentile classes and a 2 km separation.
  **Edit:** relabel Step 3 "fixed cutoffs 0.65 / 0.85" and the separation "5 km".
- **Slide 34, What We Corrected Since the Last Review:** "25 sites span 0.866–0.984" is
  superseded, and 97.4% was measured on the whole raster. **Edit:** "In-district, min–max
  left 95.8% of slope cells above 0.90; the 25 sites now span 0.854–0.957."
- **Slide 35, Combination 1 - AHP with WLC:** High 18.51%, 2,112.6 km², scores
  0.866–0.984, all from before the soil fix. **Replace with new slide 8.**
- **Slide 36, Combination 2 - AHP with TOPSIS:** 13.62%, 9/10, 74.5% are superseded (now
  5/10 shared, 87.17% agreement). **Replace with new slide 10.**
- **Slide 37, Combination 3 - Fuzzy-AHP with WLC:** "only seven of the top ten" is
  superseded (now 10/10). **Replace with new slides 7 and 10.**
- **Slide 38, Combination 4 - Fuzzy-AHP with TOPSIS:** 12.92%, 9/10, 74.9% are superseded.
  **Replace with new slide 10.**
- **Slide 39, How Each Criterion Is Scored:** says rainfall uses a ramp, and gives an old
  settlement curve. **Replace with new slide 6.**
- **Slide 40, Baseline Result:** zones 18.51 / 54.79 / 26.70 are superseded. **Replace
  with new slide 8.**
- **Slide 41, Top-Ranked Candidate Sites:** all sites "Silt Loam", scores up to 0.984.
  **Replace with new slide 8.**
- **Slide 42, Derived Hydrological Surfaces:** CN mean 70.5 and coefficient 0.354 are
  superseded. **Replace with new slide 22.**
- **Slide 43, Two Independent Choices in MCDA:** still correct. **Keep.**
- **Slide 44, Four Algorithm Variants on One Criteria Stack:** table superseded. **Replace
  with new slide 10.**
- **Slide 45, Finding: Aggregation Matters More Than Weighting:** finding revised.
  **Replace with new slides 9 and 11.**
- **Slide 46, Scenario Comparison:** all shares superseded. "Baseline (balanced)" is now
  "Baseline (rainfall-led)", and fertile farmland is no longer TBC. **Replace with new
  slide 13.**
- **Slide 47, Five Planning Scenarios:** baseline name. **Edit:** rename the first row
  "Baseline (rainfall-led)". Otherwise merge into new slide 13.
- **Slide 48, Three Independent Sensitivity Tests:** 90% / 70% / drainage most sensitive
  are superseded (now about 88% average, 60% worst, soil most sensitive). **Replace with
  new slide 15.**
- **Slide 49, Map Removal Sensitivity:** values superseded. **Replace with new slide 15.**
- **Slide 50, Assigned Weight vs Effective Weight:** "effective weight" replaced by level
  and variance shares. **Replace with new slide 15.**
- **Slide 51, Project Progress (Phases 1–3):** still correct, but merge. **Replace with
  new slide 25.**
- **Slide 52, Project Progress (Phases 4–5):** Phase 5 "Ongoing" and "Complex Query
  Handling". **Replace with new slide 25.**
- **Slide 53, Conclusion:** framed as groundwater recharge planning. **Replace with new
  slide 26.**
- **Slide 54, References:** [1]–[4] are no longer cited. **Edit:** remove [1]–[4] and add the
  paper's sources used on new slides (CGWB 2021 report, GSDA/CGWB 2023 assessment, CHIRPS,
  SoilGrids, Bhuvan).
- **Slide 55:** blank. **Delete.**

---

## Notes for us

**Where the brief, the repo and the paper disagree**
- **Paper version:** the brief names `rwh_journal_paper_v5.tex`. A newer final exists:
  `Documents/Research papers/RWH_PAPER_FINAL (2).pdf` (15 Nov), with the same text as
  `RWH_PAPER_FINAL (2).docx` (17 Nov). I used that one. The v5 `.tex` is in
  `Downloads/rwh_paper_v5_overleaf.zip` (20 Oct). I didn't copy either file, or the old
  deck, into `docs/ppt_update/`.
- **Item 21, "two of us blind-labelled":** the paper says "two labellers". I kept "two of
  us"; change it if the labellers weren't team members.
- **Item 14, "the top site is fairly stable across scenarios":** in the paper, four of five
  scenarios share a top site, and the baseline's top site is a different one about 3.5 km
  away.
- **Item 26, target-journal shortlist:** none exists. `CHANGELOG.md` says "The target
  journal is deferred", so slide 25 says it hasn't been chosen. Please add names if you
  have them.
- **Repo docs that still use old wording:** the repository's project-notes file still
  says the AUC test can't run, but `tools/validate_mgnrega.py` has run and the paper
  reports it. The app's "17–50%" wording matches the paper.

**Figures I wanted but couldn't find**
- Slide 4: a before/after soil legend panel. `outputs/figures/fig08.png` shows step vs ramp
  on both legends, but not the legend swap itself.
- Slide 7: a distribution of weights from the 1,013 accepted random matrices
  (`tools/ahp_audit.py` produces the numbers, but I found no figure file).
- Slide 12: percentile vs fixed-band rainfall maps.
- Slide 18: example audit photos. These must not show people; the paper says they aren't
  shared for that reason.
- Slide 20: the six recharge-infeasible blocks over our High zone, with CGWB's points.

**Guesses**
- **Figure numbering:** the paper's numbers map to repository files as follows. I matched
  them using `paper_pack_v5/FIGURE_INDEX.md` and the captions:

  | Paper | File | Paper | File |
  |---|---|---|---|
  | Fig. 1 | `fig01` | Fig. A2 | `fig05` |
  | Fig. 2 | `fig04` | Fig. A3 | `fig08` |
  | Fig. 3 | `fig06` | Fig. A4 | `fig02` |
  | Fig. 4 | `fig07` | Fig. A5 | `fig09` (least certain) |
  | Fig. 5 | `fig10` | Fig. A6 | `fig13` |
  | Fig. 6 | `fig11` | Fig. A7 | `fig14` |
  | Fig. 7 | `fig12` | Fig. A8 | `fig21` |
  | Fig. 8 | `fig15` | Fig. A9 | `fig22` |
  | Fig. 9 | `fig16` | Fig. A10 | `fig19` |
  | Fig. 10 | `fig17` | Fig. A11 | `fig20` |
  | Fig. 11 | `fig18` | Fig. A12 | `fig_val_scores` |
  | Fig. 12 | `fig_val_roc` + `fig_val_gain` | Fig. A13 | `fig_hydrology` |
  | Fig. 13 | `fig_val_map` | Fig. A14 | `fig04_boxes` |
  | Fig. A1 | `fig03` | | |

- **Slide 25, phase completion:** "all five phases complete" assumes the final demo
  counts as done once you present. Change it to "in progress" if not.
- **Slide 23, UI screenshots:** these were taken before the final merge but show the
  current UI.
- **Slide 13:** I read "four of the five scenarios" as baseline excluded (Table 14).
