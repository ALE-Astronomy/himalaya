# Packing unequal circles in a square

Himalaya seed `circle-packing` (format 1)

A seed is a proposal. Numbers in it are estimates unless `room.measured` is true; whoever builds the task may change the verifier's details and the reward scale wherever the data or the scoring does not work as written.

## The problem

**Task.** Given a list of circle radii, return centre coordinates that place all circles without overlap inside the smallest possible square.

## The verifier

**Design.** The verifier receives one centre per circle. It checks that no two circles overlap (centre distance at least the sum of radii, tolerance 1e-9) and computes the side of the smallest axis-aligned square that contains every circle. An overlap makes the result invalid. The check is exact and repeatable.

## The reward

**Design.** The side of the enclosing square divided by a fixed lower bound for the instance (the side of a square whose area equals the circles' total area); lower is better. An invalid result gets no reward.

## The hill

**Why there is room to climb.** No efficient exact method is known; published packings for instances of this kind keep being improved, and a greedy placement is far from the best known ones.
